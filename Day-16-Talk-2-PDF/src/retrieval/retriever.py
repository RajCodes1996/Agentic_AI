import logging
import math
import os
import re
from collections import Counter, defaultdict
from functools import lru_cache

import numpy as np

logger = logging.getLogger(__name__)

DEFAULT_RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_STOP = {
    "the", "a", "an", "is", "are", "was", "were", "be", "to", "of", "in",
    "on", "at", "for", "and", "or", "but", "with", "by", "from", "as", "it",
    "this", "that", "these", "those", "do", "does", "did", "what", "which",
    "who", "how", "why", "when", "where", "about", "me", "my", "i", "you",
}


def _tokens(text: str) -> list[str]:
    tokens = []
    for word in _TOKEN_RE.findall(text.lower()):
        if word in _STOP:
            continue
        if len(word) > 3 and word.endswith("s"):
            word = word[:-1]
        tokens.append(word)
    return tokens


class _BM25:
    """Small BM25 (lexical) index. Catches exact terms, names and numbers
    that embeddings often miss (e.g. 'SGPA', roll numbers, marks)."""

    def __init__(self, docs_tokens: list[list[str]], k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tf = [Counter(tokens) for tokens in docs_tokens]
        self.lengths = [len(tokens) for tokens in docs_tokens]
        self.avg_len = (
            sum(self.lengths) / len(self.lengths) if self.lengths else 1.0
        ) or 1.0

        df = Counter()
        for counts in self.tf:
            df.update(counts.keys())

        n = len(docs_tokens)
        self.idf = {
            word: math.log(1 + (n - d + 0.5) / (d + 0.5))
            for word, d in df.items()
        }

    def scores(self, query_tokens: list[str]) -> np.ndarray:
        out = np.zeros(len(self.tf), dtype=np.float32)
        terms = set(query_tokens)

        for i, (counts, length) in enumerate(zip(self.tf, self.lengths)):
            score = 0.0
            for term in terms:
                freq = counts.get(term)
                if not freq:
                    continue
                denom = freq + self.k1 * (
                    1 - self.b + self.b * length / self.avg_len
                )
                score += self.idf[term] * freq * (self.k1 + 1) / denom
            out[i] = score

        return out


@lru_cache(maxsize=1)
def _load_reranker(model_name: str):
    from sentence_transformers import CrossEncoder
    return CrossEncoder(model_name)


class Retriever:
    """
    Hybrid retriever:
      1. Dense semantic search (embeddings)
      2. BM25 lexical search
      3. Reciprocal Rank Fusion of both rankings
      4. Cross-encoder reranking of the best candidates (optional)
    """

    RERANK_POOL = 8
    RRF_K = 60

    def __init__(
        self,
        embedding_service,
        vector_store,
        reranker=None,
        use_reranker: bool | None = None,
    ):
        self.embedding_service = embedding_service
        self.vector_store = vector_store

        if use_reranker is None:
            use_reranker = os.getenv("RERANK_ENABLED", "1") != "0"

        self.use_reranker = bool(use_reranker or reranker is not None)
        self._reranker = reranker
        self._reranker_failed = False

        self._index_key = None
        self._index = None

    # ------------------------------------------------------------------
    def _generate_query_embedding(self, query: str):
        """Support both current and alternative embedding interfaces."""

        if hasattr(self.embedding_service, "generate_query_embedding"):
            return self.embedding_service.generate_query_embedding(query)

        if hasattr(self.embedding_service, "embed"):
            return self.embedding_service.embed([query])[0]

        raise AttributeError(
            "Embedding service must implement "
            "'generate_query_embedding' or 'embed'."
        )

    def _load_index(self):
        """Load all chunks once and cache dense + BM25 indexes.
        Rebuilt automatically when the stored document changes."""

        collection = self.vector_store.collection

        if collection.count() == 0:
            return None

        data = collection.get(
            include=["documents", "metadatas", "embeddings"]
        )

        ids = list(data["ids"])
        docs = list(data["documents"])
        key = hash((tuple(ids), tuple(docs)))

        if key == self._index_key and self._index is not None:
            return self._index

        emb = np.asarray(data["embeddings"], dtype=np.float32)
        emb = emb / np.maximum(
            np.linalg.norm(emb, axis=1, keepdims=True), 1e-9
        )

        self._index = {
            "ids": ids,
            "docs": docs,
            "metas": list(data["metadatas"]),
            "emb": emb,
            "bm25": _BM25([_tokens(doc) for doc in docs]),
        }
        self._index_key = key

        return self._index

    def _rerank(self, query: str, texts: list[str]):
        if not self.use_reranker or self._reranker_failed or not texts:
            return None

        try:
            if self._reranker is None:
                self._reranker = _load_reranker(
                    os.getenv("RERANK_MODEL", DEFAULT_RERANK_MODEL)
                )

            scores = self._reranker.predict(
                [(query, text) for text in texts]
            )
            return [float(score) for score in scores]

        except Exception as exc:
            logger.warning("Reranker disabled (%s).", exc)
            self._reranker_failed = True
            return None

    @staticmethod
    def _as_chunk(index, i, distance, bm25=0.0, rerank=None) -> dict:
        meta = index["metas"][i]
        return {
            "id": index["ids"][i],
            "text": index["docs"][i],
            "page_number": meta["page_number"],
            "chunk_id": meta["chunk_id"],
            "distance": float(distance),
            "bm25": float(bm25),
            "rerank_score": rerank,
        }

    # ------------------------------------------------------------------
    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """Retrieve the most relevant document chunks for a query."""

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        if (
            not isinstance(top_k, int)
            or isinstance(top_k, bool)
            or top_k <= 0
        ):
            raise ValueError("top_k must be a positive integer.")

        index = self._load_index()

        if index is None:
            return []

        query = query.strip()

        q = np.asarray(
            self._generate_query_embedding(query), dtype=np.float32
        )
        q = q / max(float(np.linalg.norm(q)), 1e-9)

        dense = index["emb"] @ q                      # cosine similarity
        lexical = index["bm25"].scores(_tokens(query))

        total = len(dense)
        pool = min(total, max(top_k * 3, 12))

        fused = defaultdict(float)

        for rank, i in enumerate(np.argsort(-dense)[:pool]):
            fused[int(i)] += 1.0 / (self.RRF_K + rank + 1)

        for rank, i in enumerate(np.argsort(-lexical)[:pool]):
            if lexical[i] > 0:
                fused[int(i)] += 1.0 / (self.RRF_K + rank + 1)

        candidates = sorted(fused, key=fused.get, reverse=True)[
            : max(top_k, self.RERANK_POOL)
        ]

        scores = self._rerank(
            query, [index["docs"][i] for i in candidates]
        )

        if scores is not None:
            ranked = sorted(
                zip(candidates, scores), key=lambda pair: -pair[1]
            )
        else:
            ranked = [(i, None) for i in candidates]

        return [
            self._as_chunk(
                index, i, 1.0 - dense[i], lexical[i], score
            )
            for i, score in ranked[:top_k]
        ]

    # ------------------------------------------------------------------
    def representative_chunks(
        self,
        max_chars: int = 4000,
        diversity: float = 0.4,
    ) -> list[dict]:
        """
        Pick the chunks that best represent the whole document, using
        embeddings: closest to the document centroid, with Maximal
        Marginal Relevance so the picks cover different topics.
        Returned in original document order.
        """

        index = self._load_index()

        if index is None:
            return []

        emb = index["emb"]
        docs = index["docs"]

        centroid = emb.mean(axis=0)
        centroid = centroid / max(float(np.linalg.norm(centroid)), 1e-9)
        relevance = emb @ centroid

        max_sim = np.zeros(len(emb), dtype=np.float32)
        chosen = []
        used_chars = 0

        while len(chosen) < len(emb):
            score = (1 - diversity) * relevance - diversity * max_sim
            score[chosen] = -np.inf

            best = int(np.argmax(score))
            length = len(docs[best])

            if chosen and used_chars + length > max_chars:
                break

            chosen.append(best)
            used_chars += length
            max_sim = np.maximum(max_sim, emb @ emb[best])

        chunks = [
            self._as_chunk(index, i, 1.0 - relevance[i]) for i in chosen
        ]

        return sorted(chunks, key=lambda chunk: chunk["chunk_id"])