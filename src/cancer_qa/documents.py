"""Loading the document library from disk."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Document:
    """One source document in the library."""

    doc_id: str  # file name without extension, e.g. "04_egfr_lung_cancer"
    title: str  # first Markdown heading
    text: str  # full text of the file


def _extract_title(text: str, fallback: str) -> str:
    """Return the first '# ' heading in the text, or the fallback."""
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def load_documents(data_dir: str | Path) -> list[Document]:
    """Load every Markdown file in data_dir, sorted by file name."""
    path = Path(data_dir)
    if not path.is_dir():
        raise FileNotFoundError(f"Data folder not found: {path}")
    documents = []
    for file in sorted(path.glob("*.md")):
        text = file.read_text(encoding="utf-8")
        documents.append(Document(doc_id=file.stem, title=_extract_title(text, file.stem), text=text))
    if not documents:
        raise ValueError(f"No .md documents found in {path}")
    return documents
