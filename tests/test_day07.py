"""Exercise Streamlit reruns with the real app and offline model substitutes."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from day05 import load_example


def button(app, label):
    return next(b for b in app.button if b.label == label)


class AppTests(TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "app.py"
        self.app = AppTest.from_file(str(path), default_timeout=20).run()
        self.assertFalse(self.app.exception)

    def test_blank_topic(self):
        app = self.app.text_input[0].set_value("  ").run()
        for label in ("Explain", "Flashcards"):
            self.assertTrue(button(app, label).disabled)
        self.assertEqual(len(app.chat_input), 1)

    @patch("studybuddy.chains.study_chain")
    @patch("studybuddy.chains.make_flashcards")
    @patch("studybuddy.chat.chat")
    def test_switching_tools_and_reset(self, chat, cards, chain):
        deck, _ = load_example()
        cards.return_value = deck
        chain.invoke.return_value = "- First\n- Second\n- Third"
        chat.return_value = ("Hello!", ["history"])
        app = self.app.chat_input[0].set_value("Hi").run()
        chat.assert_called_once_with([], "Hi")
        button(app, "Explain").click().run()
        chain.invoke.assert_called_once_with({"topic": deck.topic, "level": "college"})
        button(app, "Flashcards").click().run()
        self.assertEqual(len(app.expander), 5)
        button(app, "Chat").click().run()
        self.assertEqual(len(app.chat_message), 2)
        self.assertEqual(app.session_state["history"], ["history"])
        button(app, "Clear chat").click().run()
        self.assertFalse(app.session_state["history"])
        self.assertFalse(app.chat_message)
        button(app, "Flashcards").click().run()
        cards.assert_called_once_with(deck.topic)
        self.assertEqual(len(app.expander), 5)
        self.assertFalse(app.exception)

    @patch("studybuddy.chains.make_flashcards")
    def test_new_topic_and_provider_error(self, cards):
        cards.return_value = load_example()[0]
        app = button(self.app, "Flashcards").click().run()
        app.text_input[0].set_value("Databases").run()
        self.assertFalse(app.expander)
        cards.side_effect = RuntimeError("private request details")
        button(app, "Flashcards").click().run()
        self.assertTrue(app.error)
        self.assertNotIn("private request details", app.error[0].value)
        self.assertFalse(app.exception)
