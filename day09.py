"""Day 9 experiment on the Day 8 notes and six original sentences."""
from itertools import combinations
from pathlib import Path

import numpy as np

from studybuddy.kb import get_embeddings, split_docs
from studybuddy.loaders import load_all

SENTENCES = {
    "C1": "The cricket team needs 55 runs to win.",
    "C2": "The batting side must score 55 more runs for victory.",
    "C3": "The bowler changes his pace on a slow pitch.",
    "M1": "The singer changes her pitch as the music slows.",
    "M2": "The drummer keeps a steady beat.",
    "M3": "The percussionist maintains the rhythm of the song.",
}


def similarities(vectors):
    values = np.asarray(vectors, dtype=float)
    lengths = np.linalg.norm(values, axis=1, keepdims=True)
    if not np.isfinite(lengths).all() or (lengths == 0).any():
        raise ValueError("Cosine similarity needs finite, non-zero vectors.")
    unit = values / lengths
    return unit @ unit.T


def main():
    docs = load_all(Path(__file__).parent / "data")
    print(f"StudyBuddy | Day 09 | {len(docs)} documents | 200-character overlap")
    for size in (300, 1000, 2000):
        chunks = split_docs(docs, size)
        print(f"{size:4} characters | {len(chunks):2} chunks")
    print("\nLoading MiniLM locally. The first download is about 90 MB.", flush=True)
    vectors = get_embeddings().embed_documents(list(SENTENCES.values()))
    scores = similarities(vectors)
    labels = list(SENTENCES)
    for key, sentence in SENTENCES.items():
        print(f"{key}  {sentence}")
    print(f"\nCosine similarity | {len(vectors[0])} dimensions | 15 unique pairs")
    print("    " + "".join(f"{label:>8}" for label in labels))
    for label, row in zip(labels, scores):
        print(f"{label:4}" + "".join(f"{score:8.3f}" for score in row))
    for same, title in [(True, "Same topic"), (False, "Different topics")]:
        pairs = [scores[i, j] for i, j in combinations(range(len(labels)), 2)
                 if (labels[i][0] == labels[j][0]) == same]
        print(f"{title} | {len(pairs)} pairs | mean {np.mean(pairs):.3f}")


if __name__ == "__main__":
    main()
