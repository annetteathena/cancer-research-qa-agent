"""Command-line entry point: python -m cancer_qa "your question"."""

from __future__ import annotations

import argparse
import os
import sys

from dotenv import load_dotenv

from .agent import build_agent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ask the Cancer Research Q&A Agent a question.")
    parser.add_argument("question", nargs="*", help="Your question. Leave empty for interactive mode.")
    parser.add_argument("--data", default="data", help="Folder with the document library.")
    parser.add_argument("--show-tools", action="store_true", help="Print the tool calls the agent made.")
    args = parser.parse_args(argv)

    load_dotenv()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.", file=sys.stderr)
        return 1
    agent = build_agent(args.data)

    def ask(question: str) -> None:
        answer = agent.ask(question)
        print(answer.text)
        if args.show_tools:
            for call in answer.tool_calls:
                print(f"  [tool] {call['tool']}({call['input']})")

    if args.question:
        ask(" ".join(args.question))
        return 0

    print("Ask a question about cancer genomics (empty line to quit).")
    for line in sys.stdin:
        if not line.strip():
            break
        ask(line.strip())
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
