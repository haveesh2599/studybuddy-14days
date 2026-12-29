"""Split study documents and encode text locally with Hugging Face MiniLM."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

import httpx
import numpy as np
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
CACHE = Path(__file__).resolve().parents[1] / ".models" / REVISION
CHECKSUMS = {
    "tokenizer.json": "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
    "onnx/model.onnx": "6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452",
}


def split_docs(docs, chunk_size=1000, chunk_overlap=200):
    """Keep each source separate, preserving filenames, pages and start offsets."""
    if not 0 <= chunk_overlap < chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap, add_start_index=True
    )
    return splitter.split_documents(docs)


def _verified(path, expected):
    digest = sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest() == expected


def _asset(name):
    expected = CHECKSUMS[name]
    path = CACHE / Path(name).name
    if path.is_file() and _verified(path, expected):
        return path
    CACHE.mkdir(parents=True, exist_ok=True)
    url = f"https://huggingface.co/{MODEL_ID}/resolve/{REVISION}/{name}"
    print(f"Downloading {name} from Hugging Face. Please wait...", flush=True)
    with NamedTemporaryFile(dir=CACHE, delete=False) as output:
        temp = Path(output.name)
    try:
        with httpx.stream("GET", url, follow_redirects=True, timeout=90) as response:
            response.raise_for_status()
            with temp.open("wb") as output:
                for block in response.iter_bytes():
                    output.write(block)
        if not _verified(temp, expected):
            raise ValueError("Model file verification failed. Retry the download.")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    return path


class MiniLM(Embeddings):
    """Mean-pool non-padding tokens, then normalise each sentence vector."""

    def __init__(self):
        from onnxruntime import InferenceSession
        from tokenizers import Tokenizer

        self.tokenizer = Tokenizer.from_file(str(_asset("tokenizer.json")))
        self.tokenizer.enable_truncation(max_length=256)
        self.tokenizer.enable_padding()
        self.session = InferenceSession(str(_asset("onnx/model.onnx")),
                                        providers=["CPUExecutionProvider"])

    def embed_documents(self, texts):
        vectors = []
        for start in range(0, len(texts), 16):
            tokens = self.tokenizer.encode_batch(texts[start:start + 16])
            mask = np.array([x.attention_mask for x in tokens], dtype=np.int64)
            inputs = {
                "input_ids": np.array([x.ids for x in tokens], dtype=np.int64),
                "attention_mask": mask,
                "token_type_ids": np.zeros_like(mask),
            }
            hidden = self.session.run(None, inputs)[0]
            pooled = (hidden * mask[:, :, None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
            vectors.extend((pooled / np.linalg.norm(pooled, axis=1, keepdims=True)).tolist())
        return vectors

    def embed_query(self, text):
        return self.embed_documents([text])[0]


@lru_cache(maxsize=1)
def get_embeddings():
    return MiniLM()
