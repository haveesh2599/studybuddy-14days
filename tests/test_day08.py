"""Day 8 checks use the public fixtures and make no model requests."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from langchain_core.documents import Document
from streamlit.testing.v1 import AppTest

from studybuddy.chains import MAX_CHARS, summarise
from studybuddy.loaders import load_all, load_notes, load_web

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


class LoaderTests(TestCase):
    def test_matching_sources(self):
        web = load_web(DATA / "cricket.html")
        pdf = load_notes(DATA / "cricket.pdf")
        self.assertEqual(len(web), 1)
        self.assertEqual([d.metadata["page"] for d in pdf], [1, 2, 3])
        for doc, word in zip(pdf, ["REGRESSION", "CLASSIFICATION", "CLUSTERING"]):
            self.assertIn(word, doc.page_content)
            self.assertIn(word, web[0].page_content)
            self.assertEqual(doc.metadata["source"], "cricket.pdf")

    def test_folder_filters_and_encodings(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "a.TXT").write_text("notes", encoding="utf-8-sig")
            (path / "b.pdf").write_bytes((DATA / "cricket.pdf").read_bytes())
            (path / "skip.csv").touch()
            docs = load_all(folder)
            self.assertEqual(len(docs), 4)
            self.assertEqual(docs[0].page_content, "notes")


@patch("studybuddy.chains.summarise_chain")
class SummaryTests(TestCase):
    def test_stuff(self, chain):
        chain.invoke.return_value = "summary"
        docs = [Document(page_content=v) for v in ["one", "two"]]
        self.assertEqual(summarise(docs, "stuff"), "summary")
        chain.invoke.assert_called_once_with({"text": "one\n\ntwo"})

    def test_reduction_retries_only_one_step(self, chain):
        chain.invoke.side_effect = ["a", "", "b", "c", "combined"]
        self.assertEqual(summarise(load_notes(DATA / "cricket.pdf"), "map-reduce"), "combined")
        self.assertEqual(chain.invoke.call_args_list[1], chain.invoke.call_args_list[2])
        chain.invoke.assert_called_with({"text": "a\n\nb\n\nc"})

    def test_long_text_never_truncated(self, chain):
        chain.invoke.return_value = "ok"
        content = "x" * (MAX_CHARS + 1)
        docs = [Document(page_content=content)]
        with self.assertRaises(ValueError):
            summarise(docs, "stuff")
        summarise(docs, "map-reduce")
        chunks = [call.args[0]["text"] for call in chain.invoke.call_args_list[:-1]]
        self.assertEqual("".join(chunks), content)
        self.assertLessEqual(max(map(len, chunks)), MAX_CHARS)

    def test_unreadable_text(self, chain):
        with self.assertRaises(ValueError):
            summarise([Document(page_content=" ")], "stuff")
        chain.invoke.assert_not_called()

    def test_app_summary_and_cache(self, chain):
        chain.invoke.return_value = "- Cricket"
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        for _ in range(2):
            next(b for b in app.button if b.label == "Summarise my notes").click().run()
        self.assertEqual(chain.invoke.call_count, 4)
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        app.selectbox[1].select("revision.txt").run()
        self.assertTrue(app.info)
        next(b for b in app.button if b.label == "Summarise my notes").click().run()
        self.assertEqual(chain.invoke.call_count, 5)
