# Day 06 – A chatbot that remembers

StudyBuddy remembered a learner's exam date after one cricket question.
After a second question, the answer depended on how much conversation
history the app sent to the model.

## The experiment

I used a fictional learner and ran the same test twice with GPT-OSS 20B
on Groq at temperature 0. The opening exchange was short on purpose.

> **Learner** — I'm Mira. My exam is on 18 July. Just say 'Got it.'
>
> **StudyBuddy** — Got it.

The next two questions were about a hat-trick and a maiden over. At each
checkpoint, the demo asked “What's my name and when is my exam?”

| Checkpoint | Previous messages sent, plus the tutor instructions | Model reply |
| --- | --- | --- |
| After one cricket question | Last four | Your name is Mira and your exam is on 18 July. |
| After two cricket questions | All six | Your name is Mira and your exam is on 18 July. |
| After two cricket questions | Last four | I don’t have that information. |

The demo discards the history returned by each memory check. Otherwise,
the first successful answer would put the name and date back into the chat
and change the outcome of the next check.

## Why the answer changed

Each learner message and each tutor reply count separately. Four messages
cover two exchanges. Once both cricket questions had replies, those four
messages filled the window and the introduction dropped out.

Each model call only sees what StudyBuddy sends with that request. Full history
preserves more context but uses more tokens as the chat grows. A shorter window
keeps the number of past messages fixed, though their lengths can still vary.

## Try it

From the project folder with Groq or Ollama configured, run the six-call demo.

```powershell
.\Run-Day06.cmd --demo
```

For an interactive test, run `.\Run-Day06.cmd --full`, then repeat with
`.\Run-Day06.cmd`. Give the bot a fictional name and exam date. Ask two
unrelated questions before asking for both details. Use `/reset` to clear
the session or `exit` to quit.

In [chat.py](../studybuddy/chat.py), `reply, history = chat(history, user_text)`
returns a new history for the next call. The system message keeps StudyBuddy
friendly and asks it to end explanations with a short comprehension question.
The [terminal app](../day06.py) holds the conversation in memory.

The [offline tests](../tests/test_day06.py) check which messages actually
reach the model, including after a reset or a switch from full history.
