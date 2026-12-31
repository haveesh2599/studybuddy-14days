"""Check evidence, refusals and the notes panel without a live model."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from langchain_core.documents import Document
from streamlit.testing.v1 import AppTest

from studybuddy.rag import UNKNOWN, Reply, rag_chain


class EvidenceTests(TestCase):
    @patch("studybuddy.rag.get_llm")
    @patch("studybuddy.rag.get_retriever")
    def test_real_page_and_unverified_answers(self, retrieve, llm):
        retrieve.return_value.invoke.return_value = [
            Document(page_content="A different example.", metadata={"source": "a.txt"}),
            Document(page_content="A strike rate\nof 150.", metadata={"source": "b.pdf", "page": 3}),
        ]
        model = llm.return_value.invoke.return_value
        model.content = '{"quote":"A strike rate of 150."}'
        reply = rag_chain.invoke("What was the strike rate?")
        self.assertEqual(reply.source, "b.pdf · page 3")
        self.assertEqual(reply.answer, "A strike rate of 150.")
        for raw in ['{"quote":""}', '{"quote":"A strike rate of 180."}']:
            model.content = raw
            self.assertEqual(rag_chain.invoke("Strike rate?"), Reply(UNKNOWN))

    @patch("studybuddy.rag.get_llm")
    @patch("studybuddy.rag.get_retriever")
    def test_no_passages(self, retrieve, llm):
        retrieve.return_value.invoke.return_value = []
        self.assertEqual(rag_chain.invoke("Who won?"), Reply(UNKNOWN))
        llm.assert_not_called()

    @patch("studybuddy.rag.rag_chain")
    def test_notes_panel(self, chain):
        chain.invoke.side_effect = [Reply("11 runs.", "cricket.pdf · page 2", "11 runs."),
                                    Reply(UNKNOWN)]
        path = Path(__file__).resolve().parents[1] / "app.py"
        app = AppTest.from_file(str(path), default_timeout=30).run()

        def click(label):
            next(b for b in app.button if b.label == label).click().run()

        click("Ask my notes")
        app.chat_input[0].set_value("How many runs?").run()
        self.assertEqual(app.expander[0].label, "Sources")
        self.assertIn("cricket.pdf · page 2", [t.value for t in app.text])
        app.chat_input[0].set_value("Who won?").run()
        self.assertIn(UNKNOWN, [t.value for t in app.text])
        self.assertEqual(len(app.expander), 1)
        click("Clear chat")
        self.assertFalse(app.expander)
        self.assertFalse(app.exception)
        self.assertEqual(chain.invoke.call_count, 2)
