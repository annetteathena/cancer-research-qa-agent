"""Finding the chunks most relevant to a question (the 'R' in RAG)."""

from __future__ import annotations

from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .chunking import Chunk


@dataclass(frozen=True)
class SearchResult:
    """A chunk and how well it matches the query (0 to 1)."""

    chunk: Chunk
    score: float


class Retriever:
    """TF-IDF keyword search over chunks.

    TF-IDF gives high weight to words that are frequent in a chunk but rare
    across the library, so a query about "EGFR" ranks the EGFR chunks first.
    It needs no external service, which keeps the project simple and testable.
    """

    def __init__(self, chunks: list[Chunk]) -> None:
        if not chunks:
            raise ValueError("Retriever needs at least one chunk")
        self.chunks = chunks
        self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        # The title is included so a chunk can match on its document's topic.
        self._matrix = self._vectorizer.fit_transform([f"{c.title}\n{c.text}" for c in chunks])

    def search(self, query: str, k: int = 4, min_score: float = 0.0) -> list[SearchResult]:
        """Return up to k chunks ranked by similarity, skipping weak matches."""
        if not query.strip():
            return []
        query_vector = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self._matrix)[0]
        ranked = sorted(range(len(self.chunks)), key=lambda i: scores[i], reverse=True)
        return [
            SearchResult(chunk=self.chunks[i], score=float(scores[i]))
            for i in ranked[:k]
            if scores[i] > min_score
        ]
