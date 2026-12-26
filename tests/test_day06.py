"""Check the exact chat requests and history boundaries without a live API."""
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from day06 import demo, interactive
from studybuddy.chat import PERSONA, chat, trim_history


class ChatTests(unittest.TestCase):
    def setUp(self):
        model = patch("studybuddy.chat._model")
        self.client = model.start().return_value
        self.addCleanup(model.stop)
        self.client.invoke.return_value = AIMessage(content="OK")

    def test_first_turn_adds_persona_once(self):
        original = []
        reply, history = chat(original, "  Hello  ")
        self.assertEqual(original, [])
        self.assertEqual(reply, "OK")
        self.assertEqual(history, [
            SystemMessage(content=PERSONA), HumanMessage(content="Hello"), AIMessage(content="OK")
        ])
        self.assertEqual(trim_history(history), history)
        self.assertEqual(trim_history([]), history[:1])

    def test_window_keeps_two_complete_exchanges_and_system_message(self):
        system = SystemMessage(content="A custom tutor")
        history = [system]
        for text in ("I'm Mira", "Hat-trick?", "Maiden over?"):
            _, history = chat(history, text)
        self.assertEqual(history[0], system)
        self.assertEqual([m.content for m in history[1:]], ["Hat-trick?", "OK", "Maiden over?", "OK"])
        _, updated = chat(history, "Name?")
        self.client.invoke.assert_called_with([*history, HumanMessage(content="Name?")])
        self.assertEqual(len(updated), 5)

    def test_full_and_trimmed_requests_share_an_unchanged_source(self):
        history = []
        for text in ("I'm Mira", "Cricket", "Bowling"):
            _, history = chat(history, text, full=True)
        _, full = chat(history, "Name?", full=True)
        _, trimmed = chat(history, "Name?")
        self.assertEqual(len(history), 7)
        self.assertEqual(len(full), 9)
        self.assertEqual(len(trimmed), 5)
        self.assertEqual(self.client.invoke.call_args.args[0], [history[0], *history[-4:],
                                                               HumanMessage(content="Name?")])

    def test_blank_message_and_empty_reply(self):
        with self.assertRaises(ValueError):
            chat([], "   ")
        self.client.invoke.assert_not_called()
        self.client.invoke.return_value = AIMessage(content=" ")
        with self.assertRaises(ValueError):
            chat([], "Hi")

    def test_failed_request_leaves_previous_messages_intact(self):
        _, original = chat([], "Hello")
        before = original.copy()
        self.client.invoke.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            chat(original, "New topic")
        self.assertEqual(original, before)

    def test_demo_never_leaks_recall_answers_into_followup(self):
        self.client.invoke.side_effect = [
            AIMessage(content=s) for s in ("OK", "Three wickets", "Mira", "No runs", "Mira", "Unknown")
        ]
        with redirect_stdout(StringIO()) as out:
            demo()
        requests = [call.args[0] for call in self.client.invoke.call_args_list]
        self.assertEqual([len(r) for r in requests], [2, 4, 6, 6, 8, 6])
        self.assertEqual(requests[2][-1], requests[4][-1])
        self.assertEqual(requests[4][-1], requests[5][-1])
        for idx in (2, 4):
            self.assertIn("18 July", requests[idx][1].content)
        self.assertFalse(any("Mira" in m.content or "18 July" in m.content for m in requests[5]))
        self.assertIn("Unknown", out.getvalue())

    def test_reset_and_exit_are_local(self):
        with patch("builtins.input", side_effect=["Hello", " ", "/reset", "Name?", "exit"]):
            with redirect_stdout(StringIO()):
                interactive(full=True)
        self.assertEqual(self.client.invoke.call_count, 2)
        self.assertEqual(self.client.invoke.call_args.args[0],
                         [SystemMessage(content=PERSONA), HumanMessage(content="Name?")])


if __name__ == "__main__":
    unittest.main()
