"""Day 5 checks use the reviewed deck and never make a network call."""
from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from langchain_core.exceptions import OutputParserException
from langchain_core.runnables import RunnableLambda
from pydantic import ValidationError

from day05 import load_example, play, show_cards
from studybuddy.chains import make_flashcards, make_quiz
from studybuddy.schemas import FlashcardSet, Quiz, QuizQuestion


class QuizTests(unittest.TestCase):
    def setUp(self):
        self.deck, self.quiz = load_example()
        self.question = self.quiz.questions[0].model_dump()

    def test_cards_and_questions_have_fixed_counts(self):
        for count in (4, 6):
            with self.assertRaises(ValidationError):
                FlashcardSet(topic="ML", cards=(self.deck.cards * 2)[:count])
        for count in (2, 4):
            with self.assertRaises(ValidationError):
                Quiz(questions=(self.quiz.questions * 2)[:count])
        self.assertEqual(len(self.deck.cards), 5)
        self.assertEqual(len(self.quiz.questions), 3)

    def test_only_integer_indexes_in_range(self):
        for index in (0, 1, 2, 3):
            QuizQuestion(**{**self.question, "correct_index": index})
        for index in (-1, 4, "1", 2.0, True):
            with self.subTest(index=index), self.assertRaises(ValidationError):
                QuizQuestion(**{**self.question, "correct_index": index})

    def test_four_distinct_nonempty_options(self):
        for choices in (["a", "b", "c"], ["a", "b", "c", "d", "e"],
                        ["a", "b", "c", "  "], ["a", "b", "c", " B "]):
            with self.assertRaises(ValidationError):
                QuizQuestion(**{**self.question, "options": choices})

    def test_repeated_question_is_rejected(self):
        with self.assertRaises(ValidationError):
            Quiz(questions=self.quiz.questions[:2] + [self.quiz.questions[0]])

    def test_quiz_scoring(self):
        for answers, expected in [(["b", "D", " a "], 3), (["a","b","a"], 1),
                                  (["D","A","C"], 0), (["","Z","AB","B","D","A"], 3)]:
            out = StringIO()
            with patch("builtins.input", side_effect=answers), redirect_stdout(out):
                self.assertEqual(play(self.deck.topic, self.quiz), expected)
            self.assertIn(f"Final score: {expected}/3", out.getvalue())

    def test_card_display(self):
        out = StringIO()
        with redirect_stdout(out):
            show_cards(self.deck)
        for card in self.deck.cards:
            self.assertIn(card.question, out.getvalue())
            self.assertIn(card.answer, out.getvalue())

    @patch("studybuddy.chains._model")
    def test_output_schemas_and_retry(self, model):
        calls = []

        def respond(prompt):
            calls.append(prompt.to_messages()[-1].content)
            if len(calls) == 1:
                raise OutputParserException("Invalid output")
            return self.quiz

        factory = model.return_value.with_structured_output
        factory.return_value = RunnableLambda(respond)
        self.assertEqual(make_quiz("Cricket"), self.quiz)
        factory.assert_called_with(Quiz, method="json_schema")
        self.assertEqual(len(calls), 2)
        self.assertIn("Cricket", calls[0])
        factory.return_value = RunnableLambda(lambda _: self.deck)
        self.assertEqual(make_flashcards("Cricket"), self.deck)
        factory.assert_called_with(FlashcardSet, method="json_schema")

    @patch("studybuddy.chains._model")
    def test_no_call_for_blank_topic(self, model):
        for generate in (make_flashcards, make_quiz):
            with self.assertRaises(ValueError):
                generate("  ")
        model.assert_not_called()


if __name__ == "__main__":
    unittest.main()
