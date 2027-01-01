# StudyBuddy AI – 14 Days of AI Agents

![Challenge](https://img.shields.io/badge/Challenge-14%20Days%20of%20AI%20Agents-blue)
![Status](https://img.shields.io/badge/Status-In%20Progress-orange)
![Progress](https://img.shields.io/badge/Progress-12%2F14-green)
![Day](https://img.shields.io/badge/Current%20Day-12-blue)

## About the Project

StudyBuddy AI is an intelligent learning assistant being developed as part of the 14 Days of AI Agents challenge organized by Indian Data Club and Codebasics.

The project aims to simplify academic concepts, retrieve relevant information from educational resources and provide context-aware responses to students using AI agents.

## StudyBuddy v0.2

Use **Ask my notes** to find an answer in the saved index. Expand **Sources**
to check the original passage, filename and PDF page. Each question is independent.
The app sends the question and retrieved passages to your configured model.
Only index notes you are comfortable sharing with that provider.

Ask a follow-up question in **Chat**, turn a topic into three revision points
with **Explain**, or practise recall with five expandable **Flashcards**.

![StudyBuddy showing five flashcards about machine learning in cricket](assests/Day07-StudyBuddy.png)

### Run the web app

1. Install Python 3.10 or newer. Copy `.env.example` to `.env` if you haven't
   configured a provider yet. Use a Groq API key or choose `LLM_PROVIDER=ollama`
   with a running local instance of `llama3.2`.
2. On Windows, run `.\Run-Day11.cmd` from the project folder. Keep the terminal
   open and use the local URL it prints. Press Ctrl+C to stop the server.
3. On other systems, activate your virtual environment and run the following
   commands from the project folder.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The local app sends prompts to your configured provider. Avoid private study
material when using a cloud model. Refreshing the browser starts a new session.
See the [Day 7 walkthrough](daily/day07.md) for the cricket example.

## Challenge Progress

**Overall Status:** In Progress

**Days of project work completed:** 12/14

**Completion Percentage:** 85.71%

`████████████░░`

## Daily Learning Tracker

| Day | Topic | Documentation | Status |
|-----|-------|---------------|--------|
| Day 01 | Introduction to AI Agents, Generative AI and LLMs | [View Notes](daily/day01.md) | Completed |
| Day 02 | Set up and make the first LLM call | [View Notes](daily/day02.md) | Completed |
| Day 03 | Open and closed models, Groq, Ollama and LangChain | [View Notes](daily/day03.md) | Completed |
| Day 04 | Prompt templates and the first chain | [View Notes](daily/day04.md) | Completed |
| Day 05 | Structured output, flashcards and quizzes | [View Notes](daily/day05.md) | Completed |
| Day 06 | A chatbot that remembers | [View Notes](daily/day06.md) | Completed |
| Day 07 | StudyBuddy v0.1 web app with Streamlit | [View Notes](daily/day07.md) | Completed |
| Day 08 | Document loaders and summarisation | [View Notes](daily/day08.md) | Completed |
| Day 09 | Text Embeddings and Chunking | [View Notes](daily/day09.md) | Completed |
| Day 10 | Vector Databases and Similarity Search | [View Notes](daily/day10.md) | Completed |
| Day 11 | Retrieval-Augmented Generation (RAG) | [View Notes](daily/day11.md) | Completed |
| Day 12 | AI Workflow Automation with n8n | [View Notes](daily/day12.md) | Completed |
| Day 13 | Building Autonomous AI Agents | — | Pending |
| Day 14 | NVIDIA NIM and Final AI Agent Implementation | — | Pending |

## Run the Day 2 experiment

On Windows, double-click `Run-Day02.cmd` in the project folder. It creates a Python
virtual environment if needed and installs the dependencies on first use. Use
Python 3.10 or newer.

Get a [Groq API key](https://console.groq.com/keys) and enter it at the hidden
terminal prompt. To reuse the key locally, copy `.env.example` to `.env` and add
your key there. Keep the key out of Git and screenshots.

The script asks the same question five times using `openai/gpt-oss-20b`. Compare
the first three replies for tone and the last two for the effect of temperature.
A successful run saves the latest answers in the local file `day02-replies.txt`.

## Compare models on Day 3

GPT-OSS 20B on Groq averaged 1.64 seconds across three questions. It gave
the clearest cricket analogy for retrieval-augmented generation. See the
[comparison table](assests/Day03-Comparison.png) for the measured timings and
AI-assisted quality scores from this run.

1. Start [Ollama](https://ollama.com/download) and run `ollama pull llama3.2`.
2. Keep your Groq key in the local `.env` file. Set `LLM_PROVIDER=groq` or
   `LLM_PROVIDER=ollama` to choose the default for `get_llm()`.
3. On Windows, run `.\Run-Day03.cmd`. Other platforms can install
   `requirements.txt` in a virtual environment and run `python day03.py`.
4. Rate the answers from 1 to 5. The script updates the comparison table in
   [Day 3 notes](daily/day03.md). Record which model you prefer and why.

The experiment sends three fixed questions to each of two Groq models and local
Llama. Answers and timings stay in the ignored file `day03-results.json`.
Rerunning resumes saved work. Use `--review` to change scores without making new
calls. Move the JSON file aside before starting a fresh benchmark.

## Turn a topic into revision points on Day 4

StudyBuddy explains each topic at a chosen level, then turns that explanation
into three short revision points. [See the workflow and cricket examples](assests/Day04-Workflow.png).

After setting up your provider as described above, run these commands from the
project folder on Windows. The first runs all three topics. The second uses
your own topic. The third shows just the explanation.

```powershell
.\Run-Day04.cmd
.\Run-Day04.cmd --topic "Decision trees" --level school
.\Run-Day04.cmd --topic "Model evaluation" --level professional --explain
```

To repeat just one cricket example, run `.\Run-Day04.cmd --topic Regression`.
The other preset names are `Classification` and `Clustering`.

With the virtual environment active, `python day04.py` accepts the same options.
The default level is `college`. A full batch normally uses six model calls.
The revision step retries once if the model returns the wrong number of points. To check the
workflow offline, run `python -m unittest discover -s tests -v`.

## Study with flashcards and take a quiz on Day 5

Review five flashcards about machine learning in cricket, then take a three-question
quiz. Enter A, B, C or D for each question. StudyBuddy gives feedback after each
answer and prints your score out of three. It saves no attempts.

```powershell
.\Run-Day05.cmd --cards
.\Run-Day05.cmd
```

These commands use a [reviewed cricket example](examples/cricket.json) that
works offline once the dependencies are installed. To generate fresh material
with your configured model, add `--topic "Decision trees"` to either command.
With the virtual environment active, `python day05.py` accepts the same options.
See [Day 5 notes](daily/day05.md) for a question that passed validation but
had two defensible answers.

## Test chat memory on Day 6

How long can the tutor remember an exam date? Run the live demo using the model
configured on Day 3. It compares two versions of the same cricket conversation.

```powershell
.\Run-Day06.cmd --demo
```

To chat yourself, run `.\Run-Day06.cmd` for the last four messages or
`.\Run-Day06.cmd --full` for the entire session. Both keep the tutor's
instructions. Type `/reset` to start over or `exit` to quit. With the virtual
environment active, `python day06.py` accepts the same options.

The app sends the selected messages to the configured model and keeps no chat
log on disk. Use fictional details. See [the memory test results](daily/day06.md).

## Summarise notes on Day 8

Run `.\Run-Day08.cmd` to print document counts, metadata, summaries and timings
for the three cricket examples. On other platforms run `python day08.py` in
the configured environment. The [comparison](daily/day08.md) explains why
the order of the requests can affect the result.

Run `.\Run-Day08.cmd --app` to open the web app. Pick a **Study document**
in the sidebar and click **Summarise my notes**. Short documents go into one
prompt. Multi-page PDFs and longer text use map-reduce.

To try a new document, add a text-based PDF or UTF-8 TXT file under `data/`
and refresh the app. Use a new filename. Git ignores additional files there.
The selected text goes to your configured model, so use public examples
with cloud providers. The app accepts up to 20 pages and 64,000 characters.
Scanned pages need OCR first.

## Day 9 experiment

Run `.\Run-Day09.cmd` on Windows or `python day09.py` in the configured environment.
MiniLM runs locally on CPU after a one-time model download of about 90 MB.
This experiment needs no API key.

The 1,000-character setting preserved all four sections of the cricket notes.
In a separate test of six sentences, the bowler scored slightly higher with the
singer than with the team chasing 55 runs. See the [similarity table](assests/Day09-Similarity.png)
and [experiment notes](daily/day09.md).

---

## Day 10 search

Run `.\Run-Day10.cmd` on Windows or `python day10.py` in the configured environment.
StudyBuddy searches six cricket passages on your computer. It shows the source
and PDF page for each match. An asterisk marks the expected passage.

The first run builds a local Chroma index in `chroma_db/`. Subsequent runs
reuse it. The [five-question comparison](daily/day10.md) covers similarity
search and maximal marginal relevance (MMR) with two and six results.

---

## Day 11 notes chatbot

Run `.\Run-Day11.cmd --demo` or `python day11.py` for the seven-question check.
The [results](daily/day11.md) include five answers from the cricket PDF and
two questions outside the notes. For the web app, run `.\Run-Day11.cmd`
and select **Ask my notes**. The sidebar document selector is for summaries.
Notes chat searches the full Day 10 index.

---

## Day 12 cricket revision in n8n

Import the [workflow](n8n/day12-intro-workflow.json) into n8n and select your
Groq credential in the model node. Click **Execute** to turn
Wikipedia's strike rate summary into three revision bullets.
The [walkthrough](daily/day12.md) explains the expressions and shows the completed run.

---

## Project Objectives

- Understand the fundamentals of AI agents and LLMs.
- Explore agent architectures and workflows.
- Understand Retrieval-Augmented Generation (RAG).
- Explore tool integration and intelligent decision-making.
- Build a practical AI-powered learning assistant.
- Document daily learnings and implementations.

## Problem Statement

Students often struggle to understand complex academic concepts and retrieve relevant information from multiple educational resources.

Traditional learning methods can be time-consuming and may not provide personalized explanations based on individual learning requirements.

## Proposed Solution

StudyBuddy AI aims to address these challenges through an intelligent learning assistant that combines AI agents, large language models and educational knowledge sources to provide simplified and context-aware responses.

## Planned Features

- AI-powered academic assistance
- Document-based question answering
- Simplified concept explanations
- Automated study notes generation
- Quiz and practice question generation
- Context-aware responses
- Source-based information retrieval
- Retrieval-Augmented Generation (RAG)

## Proposed Workflow

```text
        Student Query
              │
              ▼
      StudyBuddy AI Agent
              │
              ▼
      Knowledge Retrieval
              │
              ▼
     Large Language Model
              │
              ▼
     Context-Aware Response
```

## Knowledge Base

The following publicly available educational resources have been identified for the initial knowledge base:

| Resource | Source |
|----------|--------|
| Artificial Intelligence for Beginners | [Microsoft](https://github.com/microsoft/AI-For-Beginners) |
| Machine Learning for Beginners | [Microsoft](https://github.com/microsoft/ML-For-Beginners) |
| Generative AI for Beginners | [Microsoft](https://github.com/microsoft/generative-ai-for-beginners) |

## Development Roadmap

- [x] Initialize GitHub repository
- [x] Define project objectives
- [x] Identify educational knowledge sources
- [x] Complete Day 01 documentation
- [ ] Explore AI agent architecture
- [x] Integrate Large Language Models
- [x] Build a two-step revision workflow with LangChain
- [x] Generate flashcards and score a three-question quiz
- [x] Compare full chat history with the last four messages
- [x] Connect chat, revision and flashcards in a Streamlit app
- [x] Load PDF, web and text documents and compare summary methods
- [x] Compare chunk sizes and measure sentence similarity with local embeddings
- [x] Save the vector index and compare similarity search with MMR
- [x] Answer questions from notes and show the supporting passages
- [x] Build a four-step revision workflow in n8n
- [ ] Implement knowledge retrieval
- [ ] Develop agent workflows
- [ ] Implement planned features
- [ ] Test and evaluate the application
- [ ] Complete final project documentation
- [ ] Complete the 14 Days of AI Agents challenge

## Repository Structure

```text
studybuddy-14days/
│
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── app.py
├── Run-Day02.cmd
├── Run-Day03.cmd
├── Run-Day04.cmd
├── Run-Day05.cmd
├── Run-Day06.cmd
├── Run-Day07.cmd
├── Run-Day08.cmd
├── Run-Day09.cmd
├── Run-Day10.cmd
├── Run-Day11.cmd
├── day02.py
├── day03.py
├── day04.py
├── day05.py
├── day06.py
├── day08.py
├── day09.py
├── day10.py
├── day11.py
├── data/
│   ├── cricket.html
│   ├── cricket.pdf
│   └── revision.txt
├── examples/
│   ├── cricket.json
│   └── day10/
│       ├── economy.txt
│       └── fielding.txt
├── n8n/
│   └── day12-intro-workflow.json
├── studybuddy/
│   ├── __init__.py
│   ├── chains.py
│   ├── chat.py
│   ├── kb.py
│   ├── llm.py
│   ├── loaders.py
│   ├── rag.py
│   ├── schemas.py
│   └── style.css
├── tests/
│   ├── test_chains.py
│   ├── test_day05.py
│   ├── test_day06.py
│   ├── test_day07.py
│   ├── test_day08.py
│   ├── test_day09.py
│   ├── test_day10.py
│   └── test_day11.py
│
├── assests/
│   ├── Day01-Diagram.png
│   ├── Day03-Comparison.png
│   ├── Day04-Workflow.png
│   ├── Day07-StudyBuddy.png
│   ├── Day09-Similarity.png
│   ├── Day12-Workflow.png
│   └── books.svg
│
└── daily/
    ├── day01.md
    ├── day02.md
    ├── day03.md
    ├── day04.md
    ├── day05.md
    ├── day06.md
    ├── day07.md
    ├── day08.md
    ├── day09.md
    ├── day10.md
    ├── day11.md
    └── day12.md
```

The repository structure will evolve throughout the challenge as new concepts and features are implemented.

## Challenge Organizers

- Indian Data Club
- Codebasics

## Developer

**Haveesh B A**

B.Tech – Artificial Intelligence and Machine Learning

REVA University, Bengaluru

- [GitHub](https://github.com/haveesh2599)
- [LinkedIn](https://www.linkedin.com/in/haveeshba)

## Project Status

Currently under active development as part of the 14 Days of AI Agents challenge.

This repository will be updated daily with learning documentation, experiments and project implementations.

---

**Learn. Build. Experiment. Improve.**

14 Days of AI Agents | StudyBuddy AI
