# Day 07 – StudyBuddy v0.1

Predicting a cricket team's final score and predicting whether it wins sound
similar. The first predicts a number (regression). The second predicts a
category (classification). This distinction made a useful test for the first
browser version of StudyBuddy.

## Try the same session

Run `.\Run-Day07.cmd` on Windows or `python -m streamlit run app.py` from
your configured environment. Open the sidebar with the top-left arrow
on a narrow screen.

1. Ask “Is predicting a cricket team's final score regression?”
2. Follow up with “What if I predict a win instead?” The tutor uses the
   previous exchange to understand the change in target.
3. Leave the topic as **Machine learning in cricket** and click **Explain**
   for three revision points at the selected level.
4. Click **Flashcards** and open a question to check your answer.
5. Return to **Chat**. The conversation is still there.

![Flashcard view in the local app](../assests/Day07-StudyBuddy.png)

## How it works

Streamlit reruns [app.py](../app.py) when a widget changes. Session state
holds the visible transcript separately from the four messages the
[chat function](../studybuddy/chat.py) keeps for follow-ups. Clear chat resets
both lists without removing study material.

The sidebar calls [study_chain and make_flashcards](../studybuddy/chains.py).
Each session keeps successful results by tool and topic, plus the learner
level for explanations. Revisiting a result avoids a second model request.
New topics require a fresh click. Model answers still need a factual check.

## A bug from the first browser test

The tutor's bold text appeared with literal double asterisks. The first
version treated every message as plain text. Rendering assistant replies
with Streamlit Markdown fixed the formatting while learner input stays plain.

Run `python -m unittest discover -s tests -q` to check the project offline.
The [app tests](../tests/test_day07.py) cover switching modes, clearing chat,
reusing results, empty topics and provider errors.
