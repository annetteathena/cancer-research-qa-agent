import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cancer_qa.chunking import chunk_documents  # noqa: E402
from cancer_qa.documents import load_documents  # noqa: E402
from cancer_qa.retrieval import Retriever  # noqa: E402
from cancer_qa.tools import ToolExecutor  # noqa: E402


@pytest.fixture(scope="session")
def documents():
    return load_documents(ROOT / "data")


@pytest.fixture(scope="session")
def retriever(documents):
    return Retriever(chunk_documents(documents))


@pytest.fixture()
def executor(documents, retriever):
    return ToolExecutor(documents, retriever)
