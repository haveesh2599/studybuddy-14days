# Day 02 | First LLM call with LangChain and Groq

**22 December 2026 · Five successful calls · Groq · `openai/gpt-oss-20b`**

How much does an explanation change when the same model takes on a different role?

**Question** — Explain what an LLM is in 3 short lines.

The system message sets the role. The human message stays the same in every run.
The first three runs compare roles at a fixed temperature. The last two keep the
cricket prompt identical and vary the temperature to compare word choice and examples.

| Run | Role | Temperature | Observation |
| --- | --- | --- | --- |
| 1 | Patient teacher | 0.3 | Compared the model to advanced autocomplete that can answer questions or write stories. |
| 2 | Strict examiner | 0.3 | Defined a deep neural network, explained statistical patterns and listed applications. |
| 3 | Cricket friend | 0.3 | Compared prediction to a captain choosing a shot after watching thousands of matches. |
| 4 | Cricket friend | 0 | Used a bowler studying footwork and a commentator anticipating the next ball. |
| 5 | Cricket friend | 1 | Moved from a captain reading playbooks to a batter swinging for an answer. |

## What changed?

The teacher's autocomplete example made next-token prediction easiest to picture.
The examiner gave the technical vocabulary behind that idea. The cricket role
changed the explanation even when the temperature stayed at 0.3.

With the same cricket prompt, the answer at temperature 0 explained how observing
past patterns helps predict the next play. At temperature 1 the model used
number emojis and ended with the funniest line of the experiment.

> When asked a question, it swings its bat to fetch the best answer from its memory‑banked commentary.

That line makes it sound as if the model looks up a finished answer. A closer
analogy is a commentator predicting the next ball using the match so far. An LLM
uses the current context to predict a token, adds it to the context and repeats.
One sample at each temperature shows what happened in these runs. It does not
establish that the higher setting will always produce a funnier answer.

## How this changes StudyBuddy

Start with a familiar example, then give the precise definition. When using a
sports analogy, explain where it stops working so the student can use the idea
in an exam as well as remember it.

[Experiment code](../day02.py) · [Model configuration](../studybuddy/llm.py)
