from cancer_qa.chunking import chunk_document, chunk_documents
from cancer_qa.documents import Document


def test_library_loads_ten_documents(documents):
    assert len(documents) == 10
    assert all(doc.title for doc in documents)


def test_chunks_respect_size_and_keep_paragraphs():
    text = "# Title\n\n" + "\n\n".join(f"Paragraph {i} " + "x" * 90 for i in range(6))
    doc = Document(doc_id="demo", title="Title", text=text)
    chunks = chunk_document(doc, max_chars=250)
    assert len(chunks) == 3
    assert all(len(c.text.replace("\n\n", "")) <= 250 for c in chunks)
    assert chunks[0].chunk_id == "demo#0"


def test_headings_and_source_note_are_not_chunked(documents):
    for chunk in chunk_documents(documents):
        assert not chunk.text.startswith("# ")
        assert "Source note:" not in chunk.text
