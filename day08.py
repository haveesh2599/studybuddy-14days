"""Compare two summary methods using only the public cricket examples."""
from pathlib import Path
from time import perf_counter

from studybuddy.chains import summarise
from studybuddy.loaders import load_notes, load_web
from studybuddy.llm import get_llm

DATA = Path(__file__).parent / "data"


def main():
    pdf = load_notes(DATA / "cricket.pdf")
    web = load_web(DATA / "cricket.html")
    notes = load_notes(DATA / "revision.txt")
    for label, docs in (("PDF", pdf), ("Web", web), ("Text", notes)):
        print(f"{label} | {len(docs)} document(s)")
        for doc in docs:
            print(" ", doc.metadata)

    print("\nStudyBuddy | Day 08 | Machine learning in cricket")
    print("Provider:", type(get_llm()).__name__)
    for label, method, docs in [("Web", "stuff", web), ("PDF", "map-reduce", pdf)]:
        print(f"\n{label} | {method}")
        started = perf_counter()
        result = summarise(docs, method)
        print(result)
        print(f"Elapsed: {perf_counter() - started:.2f} s")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Comparison stopped.")
    except Exception as exc:
        raise SystemExit(f"Comparison failed ({type(exc).__name__}). Check the example files "
                         "and your configured model connection.") from None
