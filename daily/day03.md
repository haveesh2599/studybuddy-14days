# Day 03 | Which model should teach StudyBuddy?

**23 December 2026**

How much speed and clarity do we gain by sending a question to the cloud?
Can a small model running on a laptop still give a useful explanation?

## Experiment

Each model received the same three questions in independent conversations at
temperature 0.3. The system prompt asked for an accurate beginner explanation
in at most 100 words.

1. Explain Generative AI in three simple lines.
2. Explain the difference between Machine Learning and Deep Learning with real-world examples.
3. Explain Retrieval-Augmented Generation (RAG) using a cricket analogy.

## Comparison

Each cell shows the time to receive the full reply and its quality score.
These are measured times and suggested AI-assisted ratings of the saved replies.
Scores reflect accuracy, clarity and how well the answer followed the question.
A 1 means misleading, 3 means useful with gaps, and 5 means clear and accurate.

<!-- results -->

| Model | Q1 | Q2 | Q3 | Avg. time | Avg. score |
| :--- | ---: | ---: | ---: | ---: | ---: |
| gpt-oss-120b (groq) | 7.28s · 4/5 | 0.99s · 4/5 | 1.04s · 3/5 | 3.10s | 3.67/5 |
| gpt-oss-20b (groq) | 3.07s · 5/5 | 1.04s · 3/5 | 0.80s · 5/5 | 1.64s | 4.33/5 |
| llama3.2 (ollama) | 9.40s · 3/5 | 15.05s · 4/5 | 13.78s · 3/5 | 12.74s | 3.33/5 |

<!-- /results -->

Each combination has one observation. Cloud timings include network latency.
Local timings can include loading the model into memory. The mean describes
these three prompts on this setup, so it may differ on another laptop or network.

## Model selection

**GPT-OSS 20B on Groq** is the default for StudyBuddy. It averaged 1.64 seconds
and explained RAG using a commentator who checks a scorecard before describing
the match. That separates looking up evidence from writing the answer. Llama 3.2
is an offline option for material that needs to stay on the laptop.

### Why the scores differ

| Question | GPT-OSS 120B | GPT-OSS 20B | Llama 3.2 |
| --- | --- | --- | --- |
| Generative AI | Three lines, with extra jargon and an overly broad description of diffusion. | Three short lines with familiar examples of text and image generation. | Correct basic idea, but returned an introduction and a paragraph. |
| ML vs DL | Clear examples, but overstates the need to engineer features manually. | Good examples, but implies all ML uses labelled data. Unsupervised learning is a counterexample. | Correctly places DL within ML. The two examples do less to explain how the methods differ. |
| RAG and cricket | The coach fetching a playbook fits. Retrieval alone cannot guarantee a fact-checked answer. | A commentator checking the scorecard and narrating the match maps cleanly to the two steps. | Switches from finding a batter to consulting a library, making retrieval hard to follow. |

The first call to each cloud model took longer than the next two. On the second
question the larger model was slightly faster. More runs in a different order
would help separate startup and network effects from the difficulty of each question.

## How provider switching works

Open weights describe access to a model's learned parameters. Local and cloud
describe where the model runs. The same open-weight model can be deployed either way.

StudyBuddy reads `LLM_PROVIDER` from the local `.env` file. With `groq`, the
app sends the prompt to Groq. With `ollama`, it uses the local Llama model.
Both integrations expose the same LangChain `invoke()` method. The comparison
script overrides the default provider explicitly for each test.

[Comparison script](../day03.py) · [Provider configuration](../studybuddy/llm.py)
