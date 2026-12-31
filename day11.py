"""Exercise the notes chatbot with five covered and two unsupported questions."""
from studybuddy.rag import UNKNOWN, rag_chain

CASES = [
    ("What is the projected score at eight runs per over after 20 overs?", 1, "160"),
    ("What type of task is predicting a numerical final score in cricket?", 1, "regression"),
    ("How many runs per over are needed to chase 55 runs from 30 balls?", 2, "11"),
    ("What is the strike rate for the batter who scored 48 off 32 balls?", 3, "150"),
    ("Why should we standardise features before using k-means?", 3, "scale"),
    ("Who won the 2019 Cricket World Cup?", None, ""),
    ("What is the seating capacity of Bengaluru's Chinnaswamy Stadium?", None, ""),
]


def main():
    print("StudyBuddy v0.2 | Ask my notes | Seven checks", flush=True)
    passed = 0
    for i, (question, page, term) in enumerate(CASES, 1):
        print(f"\n{i}. {question}", flush=True)
        reply = rag_chain.invoke(question)
        print(reply)
        if page is None:
            ok = reply.answer == UNKNOWN and not reply.source
        else:
            ok = (reply.source == f"cricket.pdf · page {page}"
                  and term in reply.answer.lower() and reply.answer in reply.passage)
        passed += ok
        if not ok:
            print("Review this result.")
    print(f"\n{passed}/{len(CASES)} checks passed.")
    return int(passed != len(CASES))


if __name__ == "__main__":
    raise SystemExit(main())
