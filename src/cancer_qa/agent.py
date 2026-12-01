"""The agent loop: Claude decides which tools to call, then answers with citations."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any

from .tools import TOOL_DEFINITIONS, ToolExecutor

DEFAULT_MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-4-5")
REFUSAL_PREFIX = "I could not find this in the documents."

SYSTEM_PROMPT = f"""You answer questions about cancer genomics for researchers and clinicians.

Rules:
1. Always call search_documents before answering. Use get_document if you need more context.
2. Answer ONLY from the passages the tools return. Never use outside knowledge, even if you know the answer.
3. Keep answers short and plain: 2 to 5 sentences.
4. End every answer with a line in exactly this format:
   Sources: doc_id_1, doc_id_2
   listing only the document IDs you actually used.
5. If the passages do not answer the question, reply with exactly:
   "{REFUSAL_PREFIX}" followed by one short sentence on what the library does cover, and the line "Sources: none".
6. You are not a doctor. Do not give personal medical advice."""


@dataclass
class AgentAnswer:
    """The final answer plus what happened along the way."""

    text: str
    sources: list[str]
    refused: bool
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    steps: int = 0


def parse_sources(text: str, known_ids: set[str]) -> list[str]:
    """Read the 'Sources:' line and keep only IDs that really exist in the library."""
    match = re.search(r"^Sources:\s*(.+)$", text, flags=re.MULTILINE | re.IGNORECASE)
    if not match:
        return []
    candidates = [part.strip().strip("[]`'\"") for part in match.group(1).split(",")]
    return [c for c in candidates if c in known_ids]


class Agent:
    """A small tool-using agent on the Claude API.

    The client is passed in, so tests can use a fake client and never call the API.
    """

    def __init__(self, client: Any, executor: ToolExecutor, model: str = DEFAULT_MODEL, max_steps: int = 5, max_tokens: int = 600) -> None:
        self.client = client
        self.executor = executor
        self.model = model
        self.max_steps = max_steps
        self.max_tokens = max_tokens

    def ask(self, question: str) -> AgentAnswer:
        messages: list[dict[str, Any]] = [{"role": "user", "content": question}]
        tool_calls: list[dict[str, Any]] = []

        for step in range(1, self.max_steps + 1):
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=SYSTEM_PROMPT,
                tools=TOOL_DEFINITIONS,
                messages=messages,
            )
            if response.stop_reason != "tool_use":
                return self._finish(response, tool_calls, step)

            # Claude asked for one or more tools: run them and send the results back.
            messages.append({"role": "assistant", "content": response.content})
            results = []
            for block in response.content:
                if block.type == "tool_use":
                    output = self.executor.run(block.name, block.input)
                    tool_calls.append({"tool": block.name, "input": block.input})
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
            messages.append({"role": "user", "content": results})

        # Safety stop: never loop forever.
        text = f"{REFUSAL_PREFIX} The agent stopped after {self.max_steps} steps without a final answer.\nSources: none"
        return AgentAnswer(text=text, sources=[], refused=True, tool_calls=tool_calls, steps=self.max_steps)

    def _finish(self, response: Any, tool_calls: list[dict[str, Any]], step: int) -> AgentAnswer:
        text = "\n".join(b.text for b in response.content if b.type == "text").strip()
        sources = parse_sources(text, set(self.executor.documents))
        refused = text.startswith(REFUSAL_PREFIX)
        return AgentAnswer(text=text, sources=[] if refused else sources, refused=refused, tool_calls=tool_calls, steps=step)


def build_agent(data_dir: str = "data", client: Any | None = None, model: str = DEFAULT_MODEL) -> Agent:
    """Load the library and create a ready-to-use agent."""
    from .chunking import chunk_documents
    from .documents import load_documents
    from .retrieval import Retriever

    documents = load_documents(data_dir)
    executor = ToolExecutor(documents, Retriever(chunk_documents(documents)))
    if client is None:
        import anthropic  # imported here so the rest of the project works without it

        client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    return Agent(client, executor, model=model)


def answer_to_json(answer: AgentAnswer) -> str:
    return json.dumps(answer.__dict__, indent=2, default=str)
