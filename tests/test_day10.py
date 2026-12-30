"""Exercise real Chroma persistence with small deterministic vectors."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from day10 import source
from studybuddy.kb import build_index, get_retriever


class RetrievalTests(unittest.TestCase):
    def test_saved_index_and_retrievers(self):
        model = Mock(spec=Embeddings)
        model.embed_documents.return_value = [[1., 0.], [0., 1.]]
        model.embed_query.return_value = [1., 0.]
        docs = [Document(page_content="runs", metadata={"source": "a.pdf", "page": 2}),
                Document(page_content="catches", metadata={"source": "b.txt"})]
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            folder = Path(tmp) / "index"
            build_index(folder, docs=docs, embeddings=model)
            saved = build_index(folder, docs=[], embeddings=model)
            model.embed_documents.assert_called_once()
            self.assertEqual(len(saved.get()["ids"]), 2)
            self.assertTrue((folder / "chroma.sqlite3").is_file())
            for method in ("similarity", "mmr"):
                result = get_retriever(1, method, store=saved).invoke("score")
                self.assertEqual([source(d) for d in result], ["a.pdf p.2"])
            self.assertEqual(source(docs[1]), "b.txt")

    def test_invalid_settings(self):
        for k, method in [(0, "similarity"), (-1, "mmr"), (2, "bad")]:
            with self.assertRaises(ValueError):
                get_retriever(k, method)
