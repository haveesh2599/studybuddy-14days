# Day 09/14 | Text embeddings and chunking

## How much of a cricket example fits in one chunk?

I used the three pages of [cricket.pdf](../data/cricket.pdf) and the short
[revision sheet](../data/revision.txt) from Day 8. The recursive splitter
works on each page or file separately with up to 200 characters of overlap.

| Character limit | PDF pages 1 / 2 / 3 | Revision sheet | Total | What happened |
| ---: | --- | ---: | ---: | --- |
| 300 | 8 / 7 / 8 | 3 | 26 | One chunk ended at “wickets in”, mid-phrase. |
| 1,000 | 1 / 1 / 1 | 1 | 4 | Each example stayed with its explanation. |
| 2,000 | 1 / 1 / 1 | 1 | 4 | The splitter kept page boundaries, so the count stayed the same. |

I chose **1,000 characters** for these notes. The smaller chunks sometimes
need their neighbours to make sense. The larger limit gave no gain here.
Each chunk retains its source, page where available, and starting position.
These four sections fit MiniLM's 256-token window. Character counts alone
cannot guarantee that for new documents.

## Can the model tell two meanings of pitch apart?

I embedded six original sentences with [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41)
using ONNX Runtime on CPU. Each sentence becomes a vector of 384 numbers.
Cosine similarity measures how closely two vectors point in the same direction.

![Cricket and music similarity scores](../assests/Day09-Similarity.png)

| ID | Sentence |
| --- | --- |
| C1 | The cricket team needs 55 runs to win. |
| C2 | The batting side must score 55 more runs for victory. |
| C3 | The bowler changes his pace on a slow pitch. |
| M1 | The singer changes her pitch as the music slows. |
| M2 | The drummer keeps a steady beat. |
| M3 | The percussionist maintains the rhythm of the song. |

Each pair appears once below. The full matrix mirrors these 15 scores.

| Pair | C2 | C3 | M1 | M2 | M3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| C1 | 0.829 | 0.447 | 0.070 | 0.077 | 0.019 |
| C2 | | 0.433 | 0.117 | 0.104 | 0.090 |
| C3 | | | **0.458** | 0.245 | 0.233 |
| M1 | | | | 0.312 | 0.420 |
| M2 | | | | | 0.696 |

The two ways of describing a chase for 55 runs scored highest (0.829).
The six same-topic pairs averaged **0.523** and the nine mixed pairs averaged
**0.157**.

The surprise was C3. The bowler scored slightly higher with the singer
(0.458) than with the cricket team (0.447). Both sentences use “pitch”,
“changes” and a form of “slow”. That wording may help explain the result.
To test it, I would rephrase the singer's sentence and compare again.

## Reproduce the experiment

Run `.\Run-Day09.cmd` from the project root on Windows. Alternatively,
install `requirements.txt` in a virtual environment and run `python day09.py`.
The first run downloads about 90 MB to the ignored `.models` folder.
Subsequent runs can use the cached model offline. No Groq key is required.
Adding more PDF or text files to `data` will change the chunk counts.
