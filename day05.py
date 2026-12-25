"""Play a reviewed quiz offline or generate new material with StudyBuddy."""
import argparse
import json
from pathlib import Path

from studybuddy.schemas import FlashcardSet, Quiz

EXAMPLE = Path(__file__).parent / "examples" / "cricket.json"
LETTERS = "ABCD"


def load_example():
    data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    cards = FlashcardSet(topic=data["topic"], cards=data["cards"])
    return cards, Quiz(questions=data["questions"])


def show_cards(deck):
    print(f"StudyBuddy AI  |  Day 05  |  {deck.topic}")
    for number, card in enumerate(deck.cards, 1):
        print(f"\n{number}. {card.question}\n   {card.answer}")


def choose():
    while True:
        value = input("Your answer [A-D] > ").strip().upper()
        if len(value) == 1 and value in LETTERS:
            return LETTERS.index(value)
        print("Enter A, B, C or D. Your score is unchanged.")


def play(topic, quiz):
    print(f"StudyBuddy AI  |  Day 05  |  {topic}")
    score = 0
    for number, item in enumerate(quiz.questions, 1):
        print(f"\n{number}. {item.question}")
        options = [f"{letter}) {option}" for letter, option in zip(LETTERS, item.options, strict=True)]
        if max(map(len, options)) <= 34:
            print(f"   {options[0]:<36}{options[1]}\n   {options[2]:<36}{options[3]}")
        else:
            for option in options:
                print(f"   {option}")
        answer = choose()
        if answer == item.correct_index:
            score += 1
            print("Correct!")
        else:
            print(f"Correct answer: {options[item.correct_index]}")
    print(f"\nFinal score: {score}/{len(quiz.questions)}  |  StudyBuddy AI")
    return score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cards", action="store_true", help="Show the five flashcards.")
    parser.add_argument("--topic", help="Generate a new set using the configured model.")
    args = parser.parse_args()
    if args.topic is None:
        deck, quiz = load_example()
        if args.cards:
            show_cards(deck)
        else:
            play(deck.topic, quiz)
        return

    topic = args.topic.strip()
    if not topic:
        parser.error("Give a non-empty topic.")
    from studybuddy.chains import make_flashcards, make_quiz

    print("Generating practice material. Check AI-generated answers before relying on them.")
    try:
        result = make_flashcards(topic) if args.cards else make_quiz(topic)
    except Exception as exc:
        # Provider errors can include private request details.
        raise SystemExit(f"Generation failed ({type(exc).__name__}). Check your provider "
                         "or omit --topic for the offline example.") from None
    if args.cards:
        show_cards(result)
    else:
        play(topic, result)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        raise SystemExit("\nQuiz stopped. No score saved.") from None
