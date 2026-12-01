# Cancer Research Q&A Agent

A small Python agent that answers questions about cancer genomics **only from a trusted document library**, cites the documents it used, and says so when the library does not contain the answer.

It is a compact example of the pattern behind research and clinical AI assistants: retrieve trusted evidence first, let the model use tools to read it, ground every answer in that evidence, and refuse rather than guess.

> Educational project. The documents are short summaries written in our own words and are not medical advice.

## What it does

```text
$ python -m cancer_qa "How do PARP inhibitors work in BRCA-deficient tumors?"
<answer written from the BRCA document>
Sources: 05_brca1_brca2

$ python -m cancer_qa "Who won the football World Cup in 2022?"
I could not find this in the documents. The library covers cancer genomics topics.
Sources: none
```

## How it works

```mermaid
flowchart LR
    Q[Question] --> A[Claude agent]
    A -- search_documents --> R[TF-IDF retriever]
    R --> C[(20 passages from 10 documents)]
    A -- get_document --> D[(Full documents)]
    R -- best passages --> A
    D -- full text --> A
    A --> F{Answer found in passages?}
    F -- yes --> Y[Short answer + Sources line]
    F -- no --> N[Refusal + Sources: none]
```

1. **Library** (`data/`): 10 short Markdown documents on cancer genomics (driver mutations, TP53, KRAS, EGFR, BRCA1/2, BRAF V600E, colorectal cancer and MSI, tumor sequencing, precision oncology, variant interpretation).
2. **Chunking** (`chunking.py`): each document is split into passages of whole paragraphs, so every passage stays readable.
3. **Retrieval** (`retrieval.py`): TF-IDF keyword search ranks passages by relevance. Weak matches below a score threshold are dropped. No vector database or external service is needed.
4. **Tools** (`tools.py`): the agent can call `search_documents` and `get_document`.
5. **Agent loop** (`agent.py`): Claude decides which tools to call, reads the results, and writes the answer. The loop has a step limit so it can never run forever.
6. **Citations**: every answer ends with a `Sources:` line. The code keeps only document IDs that really exist, so an invented source can never slip through.

## Design choices

- **Grounded answers only.** The system prompt forbids outside knowledge. In a medical setting a confident wrong answer is worse than "I don't know".
- **Refusal is the agent's job, not the search's.** The evaluation shows why: a question like "What chemotherapy dose for a 70 kg patient?" still retrieves loosely related passages, because it shares words like "patient". The search cannot tell relevant from answerable, so the agent must check whether the passages actually answer the question.
- **Testable without an API key.** The Claude client is passed into the agent, so tests use a fake client with scripted responses. All tests run offline and cost nothing.
- **Simple, swappable retrieval.** TF-IDF is easy to inspect and explain. It can be replaced by embeddings without changing the agent.

## Evaluation

`evals/questions.json` holds 10 questions: 8 answerable (with their expected source documents) and 2 that the library cannot answer.

| Mode | Command | Needs API key | Result |
| --- | --- | --- | --- |
| Retrieval only | `python eval.py --retrieval-only` | No | 8/8 answerable questions retrieved the right document; 1/2 unanswerable questions retrieved nothing |
| Full agent | `python eval.py` | Yes | Pending: run once API credits are added |

Full reports are written to `reports/`. See [reports/retrieval_eval.md](reports/retrieval_eval.md).

## Setup

```bash
git clone https://github.com/annetteathena/cancer-research-qa-agent.git
cd cancer-research-qa-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your Anthropic API key
```

Run:

```bash
PYTHONPATH=src python -m cancer_qa "Which gene changes are common drivers in lung adenocarcinoma?"
PYTHONPATH=src python -m cancer_qa --show-tools "What is a variant of uncertain significance?"
PYTHONPATH=src python -m cancer_qa          # interactive mode
```

Test and evaluate:

```bash
python -m pytest -q                  # 15 tests, no API key needed
python eval.py --retrieval-only      # free retrieval evaluation
python eval.py                       # full agent evaluation (uses the API)
```

## Project structure

```text
data/                  10 source documents (Markdown)
src/cancer_qa/
  documents.py         load the library
  chunking.py          split documents into passages
  retrieval.py         TF-IDF search
  tools.py             tool definitions and execution
  agent.py             Claude agent loop, citations and refusals
  cli.py               command-line interface
evals/questions.json   evaluation questions
eval.py                evaluation script and report
tests/                 pytest tests (offline, fake Claude client)
```

## What I'd improve next

- Swap TF-IDF for embedding-based search, and compare both on the same evaluation set.
- Grow the evaluation set and check answer correctness, not only citations.
- Load a larger, curated source such as open-access papers or variant knowledge bases, with the source link and license kept on every passage.
- Ask the model to quote the exact sentence behind each claim, so a reviewer can verify answers quickly.

## Author

Annette Athena Madrazo · [LinkedIn](https://www.linkedin.com/in/athenaindigital/)
