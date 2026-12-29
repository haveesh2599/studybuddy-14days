"""Splitting and similarity checks that do not need a model download."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from langchain_core.documents import Document

from day09 import SENTENCES, similarities
from studybuddy.kb import _asset, split_docs
from studybuddy.loaders import load_notes


class KnowledgeBaseTests(unittest.TestCase):
    def test_preserve_page_and_location(self):
        text = " ".join(f"Word{i}" for i in range(90))
        doc = Document(page_content=text, metadata={"source": "notes.pdf", "page": 2})
        chunks = split_docs([doc], 100, 20)
        self.assertGreater(len(chunks), 1)
        for chunk in chunks:
            self.assertEqual(chunk.metadata["page"], 2)
            self.assertEqual(chunk.metadata["source"], "notes.pdf")
            self.assertLessEqual(len(chunk.page_content), 100)
            self.assertTrue(text.startswith(chunk.page_content, chunk.metadata["start_index"]))
        self.assertNotIn("start_index", doc.metadata)

    def test_overlap_limits(self):
        for overlap in (-1, 100, 101):
            with self.assertRaises(ValueError):
                split_docs([], 100, overlap)
        self.assertEqual(split_docs([]), [])

    def test_default_preserves_day8_examples(self):
        folder = Path(__file__).resolve().parents[1] / "data"
        docs = [d for name in ("cricket.pdf", "revision.txt")
                for d in load_notes(folder / name)]
        self.assertEqual(len(docs), 4)
        self.assertEqual([d.page_content for d in split_docs(docs)],
                         [d.page_content for d in docs])

    def test_cosine(self):
        result = similarities([[1, 0], [4, 0], [0, 7], [-2, 0]])
        np.testing.assert_allclose(result[0], [1, 1, 0, -1])
        np.testing.assert_allclose(result, result.T)
        for invalid in (0, np.nan, np.inf):
            with self.assertRaises(ValueError):
                similarities([[0, invalid]])

    def test_fifteen_pairs(self):
        self.assertEqual(len(SENTENCES), 6)
        scores = similarities(np.eye(len(SENTENCES)))
        self.assertEqual(scores[np.triu_indices(6, 1)].size, 15)

    def test_corrupt_download_is_never_cached(self):
        with (TemporaryDirectory() as tmp, patch("studybuddy.kb.CACHE", Path(tmp)),
              patch("studybuddy.kb.httpx.stream") as stream):
            stream.return_value.__enter__.return_value.iter_bytes.return_value = [b"broken"]
            with self.assertRaises(ValueError):
                _asset("tokenizer.json")
            self.assertFalse(list(Path(tmp).iterdir()))
