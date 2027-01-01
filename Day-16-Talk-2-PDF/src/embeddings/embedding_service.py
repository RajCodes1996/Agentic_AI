import os
from functools import lru_cache
from pathlib import Path

import numpy as np


class _OnnxModel:
    """The same MiniLM model through ONNX: no PyTorch, so it fits serverless."""

    def __init__(self):
        from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2

        if os.getenv("VERCEL"):  # only /tmp is writable there
            ONNXMiniLM_L6_V2.DOWNLOAD_PATH = Path("/tmp/onnx_models/all-MiniLM-L6-v2")
        self.embed = ONNXMiniLM_L6_V2()

    def encode(self, texts, **kwargs):
        if isinstance(texts, str):
            return np.asarray(self.embed([texts])[0])
        return np.asarray(self.embed(texts))


@lru_cache(maxsize=2)
def _load_model(model_name: str):
    """Load each embedding model once per process (loading takes seconds)."""
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        return _OnnxModel()
    return SentenceTransformer(model_name)


class EmbeddingService:

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        model=None
    ):

        """
        Initialize the embedding model.

        An optional model argument allows us to inject
        a mock model during automated testing.
        """

        self.model = model if model is not None else _load_model(model_name)

    def generate_embeddings(
        self,
        texts: list[str]
    ) -> np.ndarray:

        """
        Convert multiple text passages into embeddings.
        """

        if not texts:
            return np.empty((0, 384), dtype=np.float32)

        if any(
            not isinstance(text, str) or not text.strip()
            for text in texts
        ):
            raise ValueError(
                "All input texts must be non-empty strings."
            )

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return np.asarray(embeddings, dtype=np.float32)

    def generate_query_embedding(
        self,
        query: str
    ) -> np.ndarray:

        """
        Convert a user question into an embedding.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError(
                "Query cannot be empty."
            )

        embedding = self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return np.asarray(embedding, dtype=np.float32)