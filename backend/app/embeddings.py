"""
Embeddings that work with no API key and no internet.

This is a real implementation of LangChain's Embeddings interface, not a
placeholder. It turns text into vectors using TF-IDF, which is a counting
method: it scores a word highly when it is common in one document and rare
across all the others.

Why this is here at all:

  The app has to run the moment you clone it, before you have signed up for
  anything. A new joiner should see a working system in their first ten
  minutes, not a stack trace about a missing key.

What it is NOT:

  TF-IDF matches words. It has no idea that "car" and "automobile" mean the
  same thing, and a real embedding model does. When you set an API key the
  app swaps this out for one that does, and the difference is visible. There
  is a ticket about measuring exactly that difference.
"""

from __future__ import annotations

import threading
from typing import List

from langchain_core.embeddings import Embeddings
from sklearn.feature_extraction.text import TfidfVectorizer


class LocalTfidfEmbeddings(Embeddings):
    """
    TF-IDF as a LangChain Embeddings component.

    One wrinkle worth understanding, because it is the thing that breaks if
    you move code around: TF-IDF has to see the whole collection before it can
    score anything, since "rare across all the others" needs the others. So
    embed_documents() fits the vectoriser, and embed_query() can only run
    afterwards. Call them the other way round and you get a clear error
    instead of silently wrong vectors.
    """

    def __init__(self, max_features: int = 4096) -> None:
        self._vectorizer = TfidfVectorizer(
            max_features=max_features,
            stop_words="english",
            ngram_range=(1, 2),      # single words and pairs, so "merge conflict" counts
            sublinear_tf=True,
        )
        self._fitted = False
        self._lock = threading.Lock()

    @property
    def is_fitted(self) -> bool:
        return self._fitted

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        with self._lock:
            matrix = self._vectorizer.fit_transform(texts)
            self._fitted = True
        return matrix.toarray().tolist()

    def embed_query(self, text: str) -> List[float]:
        if not self._fitted:
            raise RuntimeError(
                "The local embeddings have not seen the documents yet. "
                "Index the documents before asking a question."
            )
        return self._vectorizer.transform([text]).toarray()[0].tolist()
