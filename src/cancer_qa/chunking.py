"""Splitting documents into small chunks that can be searched."""

from __future__ import annotations

from dataclasses import dataclass

from .documents import Document

SOURCE_NOTE_MARKER = "Source note:"


@dataclass(frozen=True)
class Chunk:
    """A searchable piece of a document."""

    chunk_id: str  # e.g. "04_egfr_lung_cancer#2"
    doc_id: str
    title: str
    text: str


def _paragraphs(text: str) -> list[str]:
    """Split text on blank lines, dropping headings, rules and the source note."""
    paragraphs = []
    for block in text.split("\n\n"):
        block = block.strip()
        if not block or block.startswith("# ") or block.startswith("---") or SOURCE_NOTE_MARKER in block:
            continue
        paragraphs.append(block)
    return paragraphs


def chunk_document(document: Document, max_chars: int = 700) -> list[Chunk]:
    """Group a document's paragraphs into chunks of at most max_chars characters.

    Paragraphs are never split, so a single paragraph longer than max_chars
    becomes its own chunk. Keeping paragraphs whole keeps each chunk readable.
    """
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    chunks: list[Chunk] = []
    current: list[str] = []
    current_len = 0

    def flush() -> None:
        nonlocal current, current_len
        if current:
            chunks.append(
                Chunk(
                    chunk_id=f"{document.doc_id}#{len(chunks)}",
                    doc_id=document.doc_id,
                    title=document.title,
                    text="\n\n".join(current),
                )
            )
            current, current_len = [], 0

    for paragraph in _paragraphs(document.text):
        if current and current_len + len(paragraph) > max_chars:
            flush()
        current.append(paragraph)
        current_len += len(paragraph)
    flush()
    return chunks


def chunk_documents(documents: list[Document], max_chars: int = 700) -> list[Chunk]:
    """Chunk every document in the library."""
    return [chunk for doc in documents for chunk in chunk_document(doc, max_chars)]
