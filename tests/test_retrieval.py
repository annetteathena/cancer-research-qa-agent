import json

import pytest


@pytest.mark.parametrize(
    "question, expected_doc",
    [
        ("What do PARP inhibitors do?", "05_brca1_brca2"),
        ("Why is p53 called the guardian of the genome?", "02_tp53"),
        ("What is a variant of uncertain significance?", "10_variant_interpretation"),
        ("EGFR mutations in lung cancer", "04_egfr_lung_cancer"),
    ],
)
def test_top_result_is_the_right_document(retriever, question, expected_doc):
    results = retriever.search(question, k=3)
    assert results, "search returned nothing"
    assert results[0].chunk.doc_id == expected_doc


def test_unrelated_question_finds_nothing(retriever):
    assert retriever.search("Who won the football World Cup in 2022?", min_score=0.05) == []


def test_empty_query_returns_nothing(retriever):
    assert retriever.search("   ") == []


def test_search_tool_returns_json(executor):
    payload = json.loads(executor.run("search_documents", {"query": "KRAS G12C"}))
    assert payload["results"][0]["doc_id"] == "03_kras"


def test_get_document_handles_unknown_id(executor):
    payload = json.loads(executor.run("get_document", {"doc_id": "nope"}))
    assert "error" in payload and "available_ids" in payload
