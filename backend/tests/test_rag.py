"""
Tests for the retrieval pipeline.

These run with no API key and no internet. If you change how chunking or
retrieval works, these are what tell you whether you broke something.
"""
import pytest
from langchain_core.documents import Document

from app.embeddings import LocalTfidfEmbeddings
from app.rag import Index, format_context, split_documents


def test_embeddings_need_documents_first():
    """Asking before indexing is a clear error, not a wrong answer."""
    embeddings = LocalTfidfEmbeddings()
    with pytest.raises(RuntimeError, match="have not seen the documents"):
        embeddings.embed_query("anything")


def test_embeddings_produce_equal_length_vectors():
    embeddings = LocalTfidfEmbeddings()
    vectors = embeddings.embed_documents(["merge conflict", "pull request", "uvicorn"])
    assert len(vectors) == 3
    assert len({len(v) for v in vectors}) == 1


def test_splitting_respects_chunk_size():
    doc = Document(page_content="word " * 2000, metadata={"source": "x.md"})
    chunks = split_documents([doc])
    assert len(chunks) > 1
    assert all(len(c.page_content) <= 900 for c in chunks)


def test_split_keeps_the_source_label():
    doc = Document(page_content="word " * 2000, metadata={"source": "x.md"})
    assert all(c.metadata["source"] == "x.md" for c in split_documents([doc]))


@pytest.fixture(scope="module")
def index():
    return Index().build()


def test_index_builds_from_the_docs_folder(index):
    assert index.ready
    assert len(index.documents) >= 3
    assert len(index.chunks) > len(index.documents)


@pytest.mark.parametrize("question,expected", [
    ("how do I start the backend?", "running-locally.md"),
    ("what do I do about a merge conflict?", "git-workflow.md"),
    ("how should I name my branch?", "git-workflow.md"),
    ("what does chunk overlap do?", "how-it-works.md"),
    ("uvicorn command not found", "troubleshooting.md"),
])
def test_retrieval_finds_the_right_document(index, question, expected):
    sources = [d.metadata["source"] for d in index.search(question)]
    assert expected in sources, f"{question!r} returned {sources}"


def test_a_question_sharing_no_words_returns_nothing(index):
    """
    This used to crash. A question with no shared vocabulary gives an all-zero
    vector, and cosine similarity of a zero vector is undefined, so the maths
    produced NaN. Returning nothing is the correct answer to a question the
    documentation cannot answer.
    """
    assert index.search("what is the capital of France?") == []


def test_retrieval_respects_k(index):
    assert len(index.search("pull request", k=2)) <= 2


def test_format_context_labels_each_passage():
    docs = [Document(page_content="hello", metadata={"source": "a.md"}),
            Document(page_content="world", metadata={"source": "b.md"})]
    out = format_context(docs)
    assert "[a.md]" in out and "[b.md]" in out
    assert "---" in out
