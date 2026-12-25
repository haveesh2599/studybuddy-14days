# Day 05 – Structured output, flashcards and quizzes

How do you turn an AI explanation into a quiz that Python can score?
StudyBuddy asks the model for structured data, checks the fields and then
compares the student's choice with the answer key.

## Try it with cricket

From the project folder on Windows, run the first command to review the
five flashcards. Run the second to take the quiz.

```powershell
.\Run-Day05.cmd --cards
.\Run-Day05.cmd
```

The [cricket example](../examples/cricket.json) contains edited material from
live GPT-OSS 20B runs on Groq. It works offline after setup. To generate a
new set using the configured model, try these commands.

```powershell
.\Run-Day05.cmd --cards --topic "Database joins"
.\Run-Day05.cmd --topic "Database joins"
```

## How the quiz works

1. In [chains.py](../studybuddy/chains.py), `make_flashcards(topic)` and
   `make_quiz(topic)` pass a Pydantic schema to LangChain's
   `with_structured_output()`. Each chain retries once on a parsing or
   validation error.
2. [schemas.py](../studybuddy/schemas.py) checks for exactly five cards or
   three quiz questions. Each question needs four distinct choices and
   an integer `correct_index` from 0 to 3.
3. [day05.py](../day05.py) maps A, B, C and D to 0, 1, 2 and 3. For example,
   choosing C earns one point if `correct_index` is 2. Invalid input lets
   you try again without losing a point. The score stays in memory.

## A mistake the schema missed

The first live quiz asked, “Which ML technique predicts cricket match outcomes?”
The model marked neural networks as the only correct choice. Decision trees
were also an option, and they can predict match outcomes too. A student could
give a valid answer and still lose a point.

The revised question asks which learning task predicts a win or loss from
labelled matches. Specifying the target makes the question more precise.
The prompt now asks the model to check every alternative for ambiguity.

Pydantic can check that the answer key points to an existing choice. Deciding
whether that choice is the only correct one still takes subject knowledge.

## Test it offline

With the virtual environment active, run `python -m unittest discover -s tests -v`.
The [Day 5 tests](../tests/test_day05.py) cover scoring, invalid input,
duplicate choices, output sizes and the retry path.
