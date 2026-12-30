# Day 10/14 | Vector stores and retrievers

## What I searched

StudyBuddy stores the Day 9 MiniLM vectors and text in a local Chroma collection.
I kept the three pages of [cricket.pdf](../data/cricket.pdf) and the
[revision sheet](../data/revision.txt). I added two short examples about
[bowling](../examples/day10/economy.txt) and [fielding](../examples/day10/fielding.txt)
so I could actually request six passages. The new files live separately to
keep the Day 9 experiment reproducible.

## Five questions

I checked the results against these passages. Each source contains one
chunk per page or text file. Numbers give the position of the expected passage in the returned list. A dash means the expected passage was missing
from the returned set. Text files have no page number.

| Question | Checked evidence | Similarity k=2 | MMR k=2 | Both k=6 |
| --- | --- | ---: | ---: | ---: |
| What total is projected at the halfway mark with 80 on the board? | cricket.pdf p.1, baseline of 160 runs | 1 | 1 | 1 |
| What scoring pace is needed to chase 55 off 30 deliveries? | cricket.pdf p.2, 11 runs per over | — | 2 | 3 |
| How can we group similar batters without assigned roles? | cricket.pdf p.3, clustering by statistics | 1 | 1 | 1 |
| How expensive was a bowler who gave away 24 in four overs? | economy.txt, six runs per over | 1 | 1 | 1 |
| What proportion of chances did the fielder hold on to? | fielding.txt, eight of ten (80%) | 1 | 1 | 1 |

## What changed?

Both methods put the expected passage first for **4 of 5** questions.
With two results, similarity search found **4/5** and maximal marginal
relevance (MMR) found **5/5**. For the chase, similarity search returned
fielding and bowling. MMR balances relevance with variety and selected
the chase passage in place of the bowling example. It still put fielding first.

At six results both methods included **5/5**, because six returns the
entire collection. That tells us little about ranking quality. I would
start with MMR and two results for this set. It also included some
irrelevant passages, such as fielding for a question about batting styles.
Five questions are too few to claim it will always perform better.

For example, “How can we group similar batters without assigned roles?”
retrieved page 3 of the cricket PDF. The page says “Clustering groups players
using similarities in their statistics.” Searching for the exact phrase
“assigned roles” misses this passage because the author used “predefined
role labels”. The embedding search found it without that phrase.

## Run it locally

```powershell
.\Run-Day10.cmd
.\Run-Day10.cmd --query "How can we group similar batters without assigned roles?"
```

With dependencies installed, `python day10.py` also runs the comparison.
An asterisk marks the expected source. The output shows retrieved text
from the documents. There is no answer generation step.

`build_index()` populates the collection only when empty. The ignored
`chroma_db/` directory contains document text and vectors. If you change
the notes, close the program and move that directory aside before running
again to create a fresh index. Keep private documents and local indexes
out of version control.
