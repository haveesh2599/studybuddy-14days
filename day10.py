"""Compare local retrieval settings on five questions with known sources."""
import argparse
from textwrap import fill

from studybuddy.kb import build_index, get_retriever

QUESTIONS = [
    "What total is projected at the halfway mark with 80 on the board?",
    "What scoring pace is needed to chase 55 off 30 deliveries?",
    "How can we group similar batters without assigned roles?",
    "How expensive was a bowler who gave away 24 in four overs?",
    "What proportion of chances did the fielder hold on to?",
]
EXPECTED = ["cricket.pdf p.1", "cricket.pdf p.2", "cricket.pdf p.3",
            "economy.txt", "fielding.txt"]


def source(doc):
    meta = doc.metadata
    return meta["source"] + (f" p.{meta['page']}" if "page" in meta else "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", help="Show the two closest passages for one question.")
    args = parser.parse_args()
    store = build_index()
    print("StudyBuddy | Day 10 | Local Chroma search")
    if args.query:
        print(args.query)
        for rank, doc in enumerate(get_retriever(2, store=store).invoke(args.query), 1):
            print(f"\n{rank}. {source(doc)}")
            print(fill(" ".join(doc.page_content.split()), width=82))
        return
    print("Text files have no page numbers. * marks the expected source.")
    for method in ("similarity", "mmr"):
        for k in (2, 6):
            retriever = get_retriever(k, method, store=store)
            hits = 0
            print(f"\n{method.upper()} | k={k}")
            for i, (question, target) in enumerate(zip(QUESTIONS, EXPECTED), 1):
                results = retriever.invoke(question)
                labels = [source(doc) for doc in results]
                hits += target in labels
                print(f"{i}. {question}")
                print("   " + " | ".join(s + ("*" if s == target else "") for s in labels))
                if method == "similarity" and k == 2:
                    excerpt = " ".join(results[0].page_content.split())
                    print(fill("First match: " + excerpt[:300], width=82,
                               initial_indent="   ", subsequent_indent="   "))
            print(f"Expected source returned for {hits}/{len(QUESTIONS)} questions.")


if __name__ == "__main__":
    main()
