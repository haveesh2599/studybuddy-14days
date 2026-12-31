"""StudyBuddy — a Streamlit interface to the study tools and document summaries."""
from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="StudyBuddy", page_icon=":material/menu_book:",
                   layout="wide", initial_sidebar_state="auto")
ROOT = Path(__file__).parent
state = st.session_state
state.setdefault("mode", "Chat")
state.setdefault("history", [])
state.setdefault("messages", [])
state.setdefault("results", {})


def clear_chat():
    state.history = []
    state.messages = []
    state.pop("notes_chat", None)
    state.mode = "Chat"


def generate(mode, topic, level):
    from studybuddy.chains import make_flashcards, study_chain

    if mode == "Explain":
        return study_chain.invoke({"topic": topic, "level": level.lower()})
    return make_flashcards(topic).cards


def notes_panel(filename, run):
    from studybuddy.chains import MAX_CHARS, summarise
    from studybuddy.loaders import load_notes, load_web

    if not filename:
        st.info("Add a PDF or UTF-8 text file to data/ and refresh.")
        return
    path = ROOT / "data" / filename
    try:
        key = ("Notes", filename, path.stat().st_mtime_ns)
        if run and key not in state.results:
            docs = load_web(path) if path.suffix.lower() == ".html" else load_notes(path)
            size = sum(len(d.page_content) for d in docs)
            if len(docs) > 20 or size > 64000:
                st.warning("Select a shorter extract of up to 20 pages and 64,000 characters.")
                return
            if any(not d.page_content.strip() for d in docs):
                st.warning("A page has no readable text. Remove blank pages or apply OCR to scans.")
                return
            method = "map-reduce" if len(docs) > 1 or size > MAX_CHARS else "stuff"
            with st.spinner(f"Summarising {len(docs)} document(s) with {method}…"):
                state.results[key] = (method, len(docs), summarise(docs, method))
    except Exception:
        st.error("Couldn’t summarise this file. Check the model connection and use a "
                 "readable, unencrypted PDF or a UTF-8 text file.")
        return
    if key not in state.results:
        st.info("Click Summarise my notes to process the selected file.")
        return
    method, count, result = state.results[key]
    st.html(f'<div class="section-title">{escape(filename)} <small>{method}</small></div>')
    st.caption(f"{count} source document(s) · Check the details against the original.")
    for n, line in enumerate(filter(str.strip, result.splitlines()), 1):
        point = escape(line.strip().removeprefix("- ").replace("**", ""))
        st.html(f'<div class="point"><b>{n:02}</b><span>{point}</span></div>')


def ask_panel():
    st.caption("Searches the saved Day 10 index across all notes. Your question and "
               "matching passages go to your configured model. Each question stands alone.")
    history = state.setdefault("notes_chat", [])
    prompt = st.chat_input("Ask about your indexed notes", max_chars=1000,
                           key="notes_question")
    if prompt and prompt.strip():
        try:
            with st.spinner("Finding the passage and checking the answer..."):
                from studybuddy.rag import rag_chain
                reply = rag_chain.invoke(prompt.strip())
        except Exception:
            st.error("Couldn't check the notes. Check your index and model connection, then retry.")
        else:
            history.append((prompt.strip(), reply))
            st.rerun()
    if not history:
        st.info("Try asking how many runs per over are needed to chase 55 runs from 30 balls.")
    for question, reply in history:
        with st.chat_message("user"):
            st.text(question)
        with st.chat_message("assistant"):
            st.text(reply.answer)
            if reply.source:
                with st.expander("Sources", expanded=True):
                    st.text(reply.source)
                    st.text(reply.passage)


def show_error():
    st.error("StudyBuddy couldn’t get a reply. Try again or check your Groq key "
             "or Ollama connection. Your previous work is still available.")


st.html(ROOT / "studybuddy" / "style.css")
with st.sidebar:
    st.html('<div class="brand"><span>✦</span> StudyBuddy <small>v0.2</small></div>')
    st.html('<p class="eyebrow">Study tools</p>')
    topic = st.text_input("Topic", "Machine learning in cricket", max_chars=120).strip()
    level = st.selectbox("Explanation level", ["School", "College", "Professional"], index=1)
    explain = st.button("Explain", icon=":material/lightbulb:", type="primary",
                        width="stretch", disabled=not topic)
    cards = st.button("Flashcards", icon=":material/style:", width="stretch",
                      disabled=not topic)
    if not topic:
        st.caption("Enter a topic to use the study tools.")
    choices = sorted(p.name for p in (ROOT / "data").glob("*")
                     if not p.is_symlink() and p.is_file()
                     and (p.suffix.lower() in {".pdf", ".txt"} or p.name == "cricket.html"))
    choices.sort(key=lambda name: name != "cricket.pdf")
    filename = st.selectbox("Study document", choices, help="Add PDF or TXT files to data/ and refresh.")
    st.caption("Summarising sends the selected text to your configured model. Use public notes.")
    notes = st.button("Summarise my notes", icon=":material/description:",
                      width="stretch", disabled=not filename)
    if notes:
        state.mode = "Notes"
    if st.button("Ask my notes", icon=":material/search:", width="stretch"):
        state.mode = "Ask my notes"
    st.divider()
    st.html('<p class="eyebrow">Conversation</p>')
    if st.button("Chat", icon=":material/chat_bubble_outline:", width="stretch"):
        state.mode = "Chat"
    st.button("Clear chat", icon=":material/restart_alt:", on_click=clear_chat,
              width="stretch", disabled=not (state.messages or state.get("notes_chat")))
    st.caption("Chat uses your last four messages, including replies. Clearing it keeps your study notes.")

action = "Explain" if explain else "Flashcards" if cards else None
if action and topic:
    state.mode = action

mode = state.mode
art = b64encode((ROOT / "assests" / "books.svg").read_bytes()).decode()
title, subtitle = {
    "Ask my notes": ("Ask my notes", "Find an answer and check it against the original passage."),
    "Chat": ("What are we learning?", "Ask a question, then follow up in your own words."),
    "Explain": ("Quick revision", "Three key points to help you understand the topic."),
    "Flashcards": ("Test your recall", "Try each question before revealing the answer."),
    "Notes": ("Your notes in brief", "Review the main ideas, then check the original examples."),
}[mode]
st.html(f"""<div class="hero">
    <div><div class="eyebrow">StudyBuddy &nbsp; / &nbsp; {mode}</div>
    <h1>{title}</h1><div class="subtitle">{subtitle}</div></div>
    <img alt="" src="data:image/svg+xml;base64,{art}"></div>""")

if mode == "Ask my notes":
    ask_panel()
elif mode == "Notes":
    notes_panel(filename, notes)
elif mode == "Chat":
    if not state.messages:
        st.subheader("Start a conversation")
        st.caption("Choose an example or write your own question below.")
        examples = ["How does a decision tree work?", "How can regression predict a cricket score?"]
        prompt = None
        for question, col in zip(examples, st.columns(2)):
            if col.button(question, width="stretch"):
                prompt = question
    else:
        prompt = None
    for role, text in state.messages:
        with st.chat_message(role):
            if role == "assistant":
                st.markdown(text.replace("![", r"\!["))
            else:
                st.html(f'<div class="message">{escape(text)}</div>')
    typed = st.chat_input("Ask StudyBuddy a question…", max_chars=2000)
    prompt = (typed or prompt or "").strip()
    if prompt:
        with st.chat_message("user"):
            st.text(prompt)
        try:
            with st.spinner("Thinking…"):
                from studybuddy.chat import chat
                reply, history = chat(state.history, prompt)
        except Exception:
            show_error()
        else:
            state.history = history
            state.messages.extend([("user", prompt), ("assistant", reply)])
            st.rerun()
else:
    key = (mode, topic, level if mode == "Explain" else None)
    if action and topic and key not in state.results:
        try:
            with st.spinner("Preparing revision notes…" if explain else "Writing five flashcards…"):
                state.results[key] = generate(mode, topic, level)
        except Exception:
            show_error()
    if key in state.results:
        result = state.results[key]
        detail = f"{level} level" if mode == "Explain" else "5 cards"
        st.html(f'<div class="section-title">{escape(topic)} <small>{detail}</small></div>')
        if mode == "Explain":
            for n, point in enumerate(result.splitlines(), 1):
                st.html(f'<div class="point"><b>0{n}</b><span>'
                        f'{escape(point.removeprefix("- "))}</span></div>')
        else:
            for n, card in enumerate(result, 1):
                with st.expander(f"{n:02}   {card.question}", expanded=n == 1):
                    st.text(card.answer)
    elif not action:
        st.info(f"Choose {mode} in the sidebar to study the new topic.")
