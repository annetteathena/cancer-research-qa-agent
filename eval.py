"""Evaluate the agent on a fixed set of questions.

Two modes:
  python eval.py --retrieval-only   checks only the search step (free, no API key needed)
  python eval.py                    runs the full agent with Claude (needs ANTHROPIC_API_KEY)

Answerable questions pass when the expected source is cited (or retrieved).
Unanswerable questions pass when the agent refuses (or the search finds nothing).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from cancer_qa.chunking import chunk_documents  # noqa: E402
from cancer_qa.documents import load_documents  # noqa: E402
from cancer_qa.retrieval import Retriever  # noqa: E402

MIN_SCORE = 0.05  # same threshold the search tool uses


def evaluate_retrieval(questions: list[dict], retriever: Retriever, k: int) -> list[dict]:
    rows = []
    for q in questions:
        hits = retriever.search(q["question"], k=k, min_score=MIN_SCORE)
        found = sorted({h.chunk.doc_id for h in hits})
        expected = q["expected_sources"]
        passed = bool(set(expected) & set(found)) if expected else not found
        rows.append({"question": q["question"], "expected": expected, "got": found, "passed": passed})
    return rows


def evaluate_agent(questions: list[dict], data_dir: str) -> list[dict]:
    from dotenv import load_dotenv

    from cancer_qa.agent import build_agent

    load_dotenv()
    agent = build_agent(data_dir)
    rows = []
    for q in questions:
        answer = agent.ask(q["question"])
        expected = q["expected_sources"]
        passed = bool(set(expected) & set(answer.sources)) if expected else answer.refused
        rows.append({"question": q["question"], "expected": expected, "got": answer.sources, "refused": answer.refused, "passed": passed, "answer": answer.text})
    return rows


def write_report(rows: list[dict], mode: str, path: Path) -> str:
    answerable = [r for r in rows if r["expected"]]
    unanswerable = [r for r in rows if not r["expected"]]
    lines = [
        f"# Evaluation report ({mode})",
        "",
        f"Run: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        f"- Answerable questions with a correct source: **{sum(r['passed'] for r in answerable)}/{len(answerable)}**",
        f"- Unanswerable questions correctly refused: **{sum(r['passed'] for r in unanswerable)}/{len(unanswerable)}**",
        "",
        "| Result | Question | Expected | Got |",
        "| --- | --- | --- | --- |",
    ]
    for r in rows:
        mark = "PASS" if r["passed"] else "FAIL"
        lines.append(f"| {mark} | {r['question']} | {', '.join(r['expected']) or '(refuse)'} | {', '.join(r['got']) or '(nothing)'} |")
    report = "\n".join(lines) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--retrieval-only", action="store_true", help="Test only the search step (no API calls).")
    parser.add_argument("--data", default="data")
    parser.add_argument("--questions", default="evals/questions.json")
    parser.add_argument("-k", type=int, default=4, help="Passages retrieved per question.")
    args = parser.parse_args()

    questions = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    if args.retrieval_only:
        documents = load_documents(args.data)
        rows = evaluate_retrieval(questions, Retriever(chunk_documents(documents)), args.k)
        report = write_report(rows, "retrieval only", Path("reports/retrieval_eval.md"))
    else:
        rows = evaluate_agent(questions, args.data)
        report = write_report(rows, "full agent", Path("reports/agent_eval.md"))
        Path("reports/agent_answers.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(report)
    return 0 if all(r["passed"] for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
