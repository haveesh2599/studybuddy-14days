"""Batch three cricket examples or revise a topic of your choice."""
import argparse
import sys

from studybuddy.chains import LEVELS, RevisionFormatError, explain_chain, study_chain

TOPICS = {
    "Classification": "classification in machine learning using a cricket win or loss prediction before a match",
    "Regression": "regression in machine learning using the task of estimating a cricket team's final score from its current run rate",
    "Clustering": "clustering in machine learning using cricket batters grouped by similar strike rates and batting averages",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", help="Use a single topic instead of the cricket examples.")
    parser.add_argument("--level", choices=LEVELS, default="college")
    parser.add_argument("--explain", action="store_true", help="Stop after the explanation.")
    args = parser.parse_args()
    topics = TOPICS
    if args.topic:
        name = args.topic.strip().capitalize()
        topics = {name: TOPICS[name]} if name in TOPICS else {args.topic: args.topic}
    inputs = [{"topic": topic, "level": args.level} for topic in topics.values()]
    workflow = explain_chain if args.explain else study_chain
    print(f"StudyBuddy | Day 04 | {args.level} level", flush=True)
    replies = workflow.batch(inputs, config={"max_concurrency": 2}, return_exceptions=True)
    failed = False
    for name, answer in zip(topics, replies, strict=True):
        print(f"\n{name}")
        if isinstance(answer, Exception):
            # Avoid displaying API request headers or key fragments in a terminal screenshot.
            failed = True
            if isinstance(answer, RevisionFormatError):
                print("Expected three revision points. Please retry this topic.")
                if name in TOPICS:
                    print(f'.\\Run-Day04.cmd --topic {name} --level {args.level}')
            else:
                print(f"Failed ({type(answer).__name__}). Check the provider and retry this topic.")
        else:
            print(answer)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
