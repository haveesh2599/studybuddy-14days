# Day 08 – How much survives a summary?

I compared two ways of summarising the same cricket lesson. Both found the
three machine learning tasks. One summary also changed the meaning of a score.

## What StudyBuddy loaded

The [web page](../data/cricket.html) is an original offline HTML lesson.
Printing it as a [PDF](../data/cricket.pdf) kept the wording and examples
the same. All match data is illustrative.

| Source | LangChain documents | Metadata |
| --- | ---: | --- |
| cricket.pdf | 3 | Filename, page number from 1 to 3 and total pages |
| cricket.html | 1 | Filename and page title, “Three ways to read a cricket match” |
| [revision.txt](../data/revision.txt) | 1 | Filename |

[load_all(folder)](../studybuddy/loaders.py) reads PDF and TXT files.
The HTML loader extracts the page's main text separately. The terminal demo
selects just the three examples, so adding files never sends them automatically.

## Which was faster?

The **stuff** method sent the entire HTML lesson in one request.
**Map-reduce** summarised each PDF page separately, then combined the three
summaries in a fourth request. The calls ran sequentially on GPT-OSS 20B
through Groq. Timings exclude file loading.

| Run | Web page, stuff | PDF, map-reduce |
| --- | ---: | ---: |
| Fresh process, web first | 9.70 s | 2.73 s |
| After a text-file warm-up, PDF first | 9.22 s | 20.04 s |

The web summary was faster in the warmed-up run. The PDF was faster in the
first run. Network conditions and request order varied, so two runs cannot
establish a general speed advantage. The single request is simpler for a short
lesson. Splitting allows longer documents to fit into smaller prompts.

## Which was more complete?

Both methods covered regression, classification and clustering. In the
warmed-up run, the PDF summary kept the worked 14-run baseline error, while
the web summary kept the warning about comparing players in similar match
phases and explicitly excluded the final score from the win predictor.

The PDF summary also mixed up runs scored and runs required. On page 2,
the target is 175 and the chasing team has scored 120. The calculation is
**(175 − 120) ÷ 5 = 11 runs per over**. The model kept 11 but gave the wrong
calculation. I preferred the web summary for revision and would check any
worked example against its source.

## Reproduce the experiment

Run `.\Run-Day08.cmd` for the web-first comparison or `python day08.py`
inside the project environment. For the second run, summarise the TXT file
first, then time the PDF followed by the HTML in the same Python process.
Times and model replies vary.

Run `.\Run-Day08.cmd --app`, select a study document and click
**Summarise my notes**. The app reuses the result during the current session
until the file changes. If a reply is empty or oversized, the chain retries
that step once. The [tests](../tests/test_day08.py) check the loaders,
request boundaries, retry behaviour and session cache.
