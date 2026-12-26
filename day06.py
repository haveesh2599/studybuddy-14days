"""Chat with StudyBuddy or compare full and trimmed history using the same model."""
import argparse

from studybuddy.chat import chat


def _demo_turn(history, text):
    print(f"\nYou: {text}")
    reply, updated = chat(history, text, full=True)
    print(f"StudyBuddy: {reply}")
    return updated


def demo():
    print("StudyBuddy AI  |  Day 06  |  Chat memory  |  Fictional example")
    question = "What's my name and when is my exam?"
    history = _demo_turn([], "I'm Mira. My exam is on 18 July. Just say 'Got it.'")
    history = _demo_turn(history, "What is a hat-trick in cricket?")
    # Discard the probe's history so its answer can't refresh the original facts.
    early, _ = chat(history, question)
    history = _demo_turn(history, "What is a maiden over in cricket?")

    print(f"\nMemory check: {question}")
    print(f"After 1 question  | Last 4: {early}")
    complete, _ = chat(history, question, full=True)
    print(f"After 2 questions | Full:   {complete}")
    recent, _ = chat(history, question)
    print(f"After 2 questions | Last 4: {recent}")


def interactive(full=False):
    mode = "Full history" if full else "Last 4 messages"
    print(f"StudyBuddy AI  |  Day 06  |  {mode}")
    print("Type /reset to clear the chat or exit to stop.")
    print("Messages go to your configured model. Use fictional personal details.")
    history = []
    while True:
        text = input("\nYou: ").strip()
        if not text:
            continue
        if text.lower() in {"exit", "quit"}:
            return
        if text.lower() == "/reset":
            history = []
            print("Chat cleared.")
            continue
        reply, history = chat(history, text, full=full)
        print(f"StudyBuddy: {reply}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="Run the live cricket memory test.")
    mode.add_argument("--full", action="store_true", help="Keep all messages in this session.")
    args = parser.parse_args()
    try:
        if args.demo:
            demo()
        else:
            interactive(args.full)
    except (EOFError, KeyboardInterrupt):
        print("\nChat closed.")
    except Exception as exc:
        # Provider error messages can include private request details.
        raise SystemExit(f"Chat stopped ({type(exc).__name__}). Check your Groq key and "
                         "connection or start your configured Ollama model.") from None


if __name__ == "__main__":
    main()
