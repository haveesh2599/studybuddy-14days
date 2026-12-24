# Day 04 | Prompt templates and the first chain

**24 December 2026 · StudyBuddy AI · LangChain**

Which question are we asking about a cricket match? A prediction about who wins,
an estimate of the final score and a search for similar batters require three
different kinds of machine learning.

![StudyBuddy's two-step workflow and nine revision points](../assests/Day04-Workflow.png)

## Workflow and agent

A workflow follows steps chosen in advance by the developer, while an agent can
choose its next action based on the goal and what it observes.

## How StudyBuddy builds a study sheet

1. `explain_chain` fills the topic and level in a chat prompt. The model explains
   the concept, and `StrOutputParser` extracts its text.
2. `study_chain` passes that text to a second prompt. It asks for a definition,
   a mechanism and a concrete example. The revision prompt carries both the
   topic and its explanation and asks for three JSON fields. StudyBuddy
   converts them into bullets, so a wrapped
   sentence stays together. If validation fails, it retries only the revision
   step once using the same explanation.

The pipe operator connects each step to the next. A single `.batch()` call sends
three independent inputs through the same chain. Each explanation stays paired
with its own revision points.

## Results from a college-level run

The following points came from GPT-OSS 20B on Groq. The graphic lightly edits
the wording for readability. Different runs may produce different phrasing.

### Classification

- Classification assigns inputs to fixed categories.
- It learns rules from labeled data, mapping features to class probabilities.
- Logistic regression predicts cricket win based on batting, bowling, home advantage.

### Regression

- A regression model predicts continuous outcomes from input features.
- It learns a function that maps features to targets by minimizing error.
- It estimates final score from current run rate.

### Clustering

- Clustering groups similar items together without labels.
- It measures distances between items and groups them iteratively.
- Example: batters split into groups by strike rate and average.

## What needed a closer look

- Logistic regression is a **classifier** here. It estimates a win probability
  that can be converted into a win or loss prediction. Some classifiers return
  labels directly.
- The regression task predicts a number. A final run total is an integer, so
  round a continuous estimate when presenting it as a possible match score.
- The clustering explanation describes a common approach such as k-means.
  Some algorithms group points by density instead.

## Try it

```python
from studybuddy.chains import explain_chain, study_chain

print(explain_chain.invoke({"topic": "classification", "level": "school"}))
print(study_chain.invoke({"topic": "regression", "level": "professional"}))
```

[Chain templates](../studybuddy/chains.py) · [Batch example](../day04.py) · [Offline tests](../tests/test_chains.py)
