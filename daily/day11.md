# Day 11/14 | StudyBuddy v0.2

## Ask my notes

Yesterday, StudyBuddy returned the nearest passages. Today it uses those
passages to answer a question and shows the evidence under **Sources**.

1. Retrieve four passages from the local Day 10 Chroma index using MiniLM.
2. Give the question and passages to the configured language model. Ask it to
   quote an answer directly or return an empty quote when evidence is missing.
3. Check the quote against the retrieved text after normalising whitespace.
   Attach the filename and page from the matching document's metadata.

An empty or unmatched quote displays “I don't know from these notes.”
A provider or parsing error displays a separate error in the app.
Matching text verifies that the quotation exists. It cannot guarantee that
the model chose the most relevant sentence.

## Seven live checks

I compared the five answers with [cricket.pdf](../data/cricket.pdf). All five
matched the expected pages. Neither unsupported question produced a citation.

| Question | Evidence from the answer | Source |
| --- | --- | --- |
| What is the projected score at eight runs per over after 20 overs? | That gives a simple baseline of 160. | cricket.pdf, page 1 |
| What type of task is predicting a numerical final score in cricket? | Predicting a number like this is a regression task. | cricket.pdf, page 1 |
| How many runs per over are needed to chase 55 runs from 30 balls? | With 120 runs on the board and five overs left, the chasing team needs 11 runs per over to win. | cricket.pdf, page 2 |
| What is the strike rate for the batter who scored 48 off 32 balls? | This batter scored at a strike rate of 150. | cricket.pdf, page 3 |
| Why should we standardise features before using k-means? | Standardise these features before using a distance-based method such as k-means so a larger numerical scale does not dominate the groups. | cricket.pdf, page 3 |
| Who won the 2019 Cricket World Cup? | I don't know from these notes. | None |
| What is the seating capacity of Bengaluru's Chinnaswamy Stadium? | I don't know from these notes. | None |

The chase example mattered because that page ranked third on Day 10.
Retrieving four passages gave the model access to the correct example.
The World Cup question also mentions cricket, but none of the pages names
the winner. Topic similarity alone cannot supply that fact.

## Try it

Run `.\Run-Day11.cmd` and choose **Ask my notes**. Each question is independent.
The document selector only affects summaries. The saved index covers all
indexed notes. To change its contents, follow the [Day 10 instructions](day10.md).

For the seven checks, run `.\Run-Day11.cmd --demo` or `python day11.py`.
Use public sample material with Groq. The configured provider receives
the question and the retrieved text. The local Ollama option is described
in the [README](../README.md).
