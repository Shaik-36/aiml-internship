"""
The retrieval pipeline, built with LangChain.

Five steps, and it is worth being able to name all five, because every ticket
that touches retrieval touches one of them:

  1. load     read the markdown files in docs/
  2. split    cut them into chunks small enough to be useful
  3. embed    turn each chunk into a vector
  4. retrieve find the chunks closest to the question
  5. answer   hand those chunks to a model and ask it to answer from them only

Step 5 is the one people mean when they say "AI". Steps 1 to 4 are where the
quality actually comes from, and where most of the tickets are.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.embeddings import LocalTfidfEmbeddings
from app.models import build_model

DOCS_DIR = Path(os.environ.get("DOCS_DIR", Path(__file__).resolve().parents[2] / "docs"))
CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "700"))
CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "100"))
TOP_K = int(os.environ.get("TOP_K", "4"))

# A chunk scoring zero shares no words with the question. It is padding, not
# a result. This is not a tuned threshold: see the note in Index.search.
MIN_SCORE = float(os.environ.get("MIN_SCORE", "0.0"))

SYSTEM = (
    "You answer questions about this project using only the documentation "
    "given to you. If the documentation does not cover the question, say so "
    "plainly. Never invent a command, a file path or a setting. Keep the "
    "answer short, and mention which document it came from."
)

PROMPT = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "<context>\n{context}\n</context>\n\nQuestion: {question}"),
])


def load_documents(folder: Path = DOCS_DIR) -> List[Document]:
    """Step 1. Every markdown file under docs/ becomes a Document."""
    if not folder.exists():
        return []
    documents = []
    for path in sorted(folder.rglob("*.md")):
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        documents.append(Document(
            page_content=text,
            metadata={"source": path.name, "path": str(path.relative_to(folder))},
        ))
    return documents


def split_documents(documents: List[Document]) -> List[Document]:
    """
    Step 2. Chunk size is a real trade-off, not a detail.

    Too large and a chunk covers several topics, so the one you wanted is
    diluted by the rest. Too small and it loses the context that made it
    make sense. The overlap stops an answer being cut in half at a boundary.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n## ", "\n### ", "\n\n", "\n", " "],
    )
    return splitter.split_documents(documents)


class Index:
    """Holds the searchable documents. Rebuilt when the docs change."""

    def __init__(self) -> None:
        self.documents: List[Document] = []
        self.chunks: List[Document] = []
        self.embeddings = LocalTfidfEmbeddings()
        self.store: InMemoryVectorStore | None = None

    def build(self) -> "Index":
        self.documents = load_documents()
        self.chunks = split_documents(self.documents)
        if self.chunks:
            self.embeddings = LocalTfidfEmbeddings()
            self.store = InMemoryVectorStore.from_documents(
                self.chunks, self.embeddings
            )
        else:
            self.store = None
        return self

    @property
    def ready(self) -> bool:
        return self.store is not None

    def search(self, question: str, k: int = TOP_K) -> List[Document]:
        """
        Step 4. The chunks closest to the question.

        Two guards, and both of them exist because of real failures:

        A question that shares no words at all with the documentation gives a
        vector of nothing but zeros. Cosine similarity divides by the length
        of that vector, so it is undefined, and the maths produces NaN rather
        than an error you can read. Asking "what is the capital of France?"
        used to crash the whole request. Now it returns nothing, which is the
        correct answer to a question the documentation cannot answer.

        A score of zero means the chunk shares no terms with the question, so
        it is noise padding out the list. Those are dropped too.

        Neither guard is a cleverness threshold tuned to look good. Measured
        on this corpus, genuine questions score between 0.12 and 0.30 and
        unrelated ones reach 0.19, so the two ranges overlap and no score
        cutoff can separate them reliably. That is a known limit of matching words
        instead of meaning. The grounding instruction in the prompt is the
        second line of defence, and switching to real embeddings is the
        third.
        """
        if not self.store:
            return []

        vector = self.embeddings.embed_query(question)
        if not any(vector):
            return []

        scored = self.store.similarity_search_with_score_by_vector(vector, k=k)
        return [doc for doc, score in scored if score > MIN_SCORE]


def format_context(documents: List[Document]) -> str:
    """How the retrieved chunks are laid out for the model."""
    return "\n\n---\n\n".join(
        f"[{d.metadata.get('source', 'unknown')}]\n{d.page_content}" for d in documents
    )


def build_chain(index: Index):
    """
    Steps 4 and 5 wired together as a LangChain chain.

    Read the pipe operators left to right: take the question, fetch context
    for it, fill in the prompt, send it to the model, pull the text out of the
    reply. Each stage is replaceable without touching the others.
    """
    retrieve = RunnableLambda(lambda question: format_context(index.search(question)))
    return (
        {"context": retrieve, "question": RunnablePassthrough()}
        | PROMPT
        | build_model()
        | StrOutputParser()
    )
