"""Offline checks for the Day 4 workflow. No API credentials needed."""
import unittest
from unittest.mock import patch

from langchain_core.messages import AIMessage

from studybuddy.chains import LEVELS, RevisionFormatError, _three_points, explain_chain, study_chain


class ChainTests(unittest.TestCase):
    def setUp(self):
        model = patch("studybuddy.chains._model")
        self.chat = model.start().return_value
        self.addCleanup(model.stop)

    def test_explain_uses_level_and_topic(self):
        self.chat.invoke.return_value = AIMessage(content="A short explanation.")
        for level in LEVELS:
            with self.subTest(level=level):
                reply = explain_chain.invoke({"topic": "regression", "level": level})
                self.assertEqual(reply, "A short explanation.")
                system, human = self.chat.invoke.call_args.args[0].to_messages()
                self.assertIn(level, system.content)
                self.assertIn("regression", human.content)

    def test_three_topics_stay_paired_across_both_steps(self):
        def respond(prompt):
            system, human = prompt.to_messages()
            if "revision bullets" in system.content:
                topic, explanation = human.content.splitlines()[:2]
                return AIMessage(content=f"- {topic}\n- {explanation}\n- Example")
            return AIMessage(content="Explanation of " + human.content)

        self.chat.invoke.side_effect = respond
        topics = ["classification", "regression", "clustering"]
        outputs = study_chain.batch([{"topic": t, "level": "college"} for t in topics])
        self.assertEqual(self.chat.invoke.call_count, 6)
        for topic, result in zip(topics, outputs, strict=True):
            self.assertEqual(result.splitlines(), [
                f"- Topic: {topic}", f"- Explanation: Explanation of Explain {topic}.", "- Example",
            ])

    def test_invalid_input_never_reaches_model(self):
        for topic, level in [("  ", "college"), ("clustering", "unknown")]:
            with self.assertRaises(ValueError):
                study_chain.invoke({"topic": topic, "level": level})
        self.chat.invoke.assert_not_called()

    def test_incomplete_revision_is_rejected(self):
        self.chat.invoke.side_effect = [
            AIMessage(content="An explanation."), AIMessage(content="- Only one bullet."),
            AIMessage(content="- Still one bullet."),
        ]
        with self.assertRaisesRegex(ValueError, "three revision bullets"):
            study_chain.invoke({"topic": "regression", "level": "college"})

    def test_numbered_list_is_normalized(self):
        self.chat.invoke.side_effect = [
            AIMessage(content="An explanation."),
            AIMessage(content="1. A definition\n2. A mechanism\n3. An example"),
        ]
        result = study_chain.invoke({"topic": "classification", "level": "school"})
        self.assertEqual(result, "- A definition\n- A mechanism\n- An example")

    def test_wrapped_regression_output(self):
        raw = "**Regression**\n- Predict a number.\n- Reduce error on\n  examples.\n- Estimate runs."
        self.assertEqual(_three_points(raw), "- Predict a number.\n- Reduce error on examples.\n- Estimate runs.")

    def test_json_order_and_wrapping(self):
        raw = '{"example":"Estimate runs.","mechanism":"Fit a model.","definition":"Predict a\\nnumber."}'
        self.assertEqual(_three_points(raw), "- Predict a number.\n- Fit a model.\n- Estimate runs.")

    def test_incomplete_json_is_rejected(self):
        for raw in ('{"example":"Estimate runs."}', '{"definition":"a","mechanism":"b","example":""}',
                    '{"definition":', '- One\n- Two\n- Three\n- Four'):
            with self.subTest(raw=raw), self.assertRaises(RevisionFormatError):
                _three_points(raw)

    def test_retry_reuses_the_explanation(self):
        self.chat.invoke.side_effect = [
            AIMessage(content="First explanation."),
            AIMessage(content="- Too short"),
            AIMessage(content="Revision:\n- Definition\n- Mechanism\n- Example"),
        ]
        result = study_chain.invoke({"topic": "clustering", "level": "college"})
        self.assertEqual(result, "- Definition\n- Mechanism\n- Example")
        for call in self.chat.invoke.call_args_list[1:]:
            self.assertIn("Explanation: First explanation.", call.args[0].to_messages()[1].content)


if __name__ == "__main__":
    unittest.main()
