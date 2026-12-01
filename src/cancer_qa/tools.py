"""Tools the agent can call, and the code that runs them."""

from __future__ import annotations

import json
from typing import Any

from .documents import Document
from .retrieval import Retriever

# Tool definitions in the format the Claude API expects.
TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "search_documents",
        "description": (
            "Search the cancer genomics document library for passages relevant to a query. "
            "Returns the best matching passages with their document IDs and a relevance score. "
            "Call this before answering any question."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "What to search for, in plain words."}
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_document",
        "description": "Get the full text of one document by its document ID, for more context.",
        "input_schema": {
            "type": "object",
            "properties": {
                "doc_id": {"type": "string", "description": "A document ID returned by search_documents."}
            },
            "required": ["doc_id"],
        },
    },
]


class ToolExecutor:
    """Runs the agent's tool calls against the local library."""

    def __init__(self, documents: list[Document], retriever: Retriever, top_k: int = 4, min_score: float = 0.05) -> None:
        self.documents = {doc.doc_id: doc for doc in documents}
        self.retriever = retriever
        self.top_k = top_k
        self.min_score = min_score

    def run(self, name: str, tool_input: dict[str, Any]) -> str:
        """Run a tool by name and return its result as a JSON string."""
        if name == "search_documents":
            return self.search_documents(str(tool_input.get("query", "")))
        if name == "get_document":
            return self.get_document(str(tool_input.get("doc_id", "")))
        return json.dumps({"error": f"Unknown tool: {name}"})

    def search_documents(self, query: str) -> str:
        results = self.retriever.search(query, k=self.top_k, min_score=self.min_score)
        return json.dumps(
            {
                "query": query,
                "results": [
                    {"doc_id": r.chunk.doc_id, "title": r.chunk.title, "score": round(r.score, 3), "text": r.chunk.text}
                    for r in results
                ],
                "note": "No relevant passages found." if not results else "",
            }
        )

    def get_document(self, doc_id: str) -> str:
        doc = self.documents.get(doc_id)
        if doc is None:
            return json.dumps({"error": f"No document with ID '{doc_id}'", "available_ids": sorted(self.documents)})
        return json.dumps({"doc_id": doc.doc_id, "title": doc.title, "text": doc.text})
