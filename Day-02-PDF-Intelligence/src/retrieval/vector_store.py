from pathlib import Path

import chromadb
import numpy as np

_BATCH_SIZE = 500
_COLLECTION_META = {"hnsw:space": "cosine"}


class VectorStore:

    def __init__(
        self,
        persist_directory: str = "data/chroma_db",
        collection_name: str = "pdf_documents"
    ):

        """
        Initialize a persistent ChromaDB vector store.
        """

        self.persist_directory = Path(persist_directory)
        self.collection_name = collection_name

        self.persist_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata=_COLLECTION_META
        )

    def reset(self) -> None:

        """
        Delete all stored chunks. Chunk IDs restart at 0 for every PDF,
        so without a reset, chunks from a previous PDF would remain
        and pollute retrieval for the new one.
        """

        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata=_COLLECTION_META
        )

    def add_chunks(
        self,
        chunks: list[dict],
        embeddings
    ) -> int:

        """
        Store document chunks, embeddings and metadata.
        """

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks must match number of embeddings."
            )

        if not chunks:
            return 0

        ids = []
        documents = []
        metadatas = []
        vectors = []

        for chunk, embedding in zip(chunks, embeddings):

            text = chunk["text"]

            if not isinstance(text, str) or not text.strip():
                raise ValueError("Chunk text cannot be empty.")

            page_number = chunk["page_number"]
            chunk_id = chunk["chunk_id"]

            if (
                not isinstance(page_number, int)
                or isinstance(page_number, bool)
                or page_number < 1
            ):
                raise ValueError("Invalid page number.")

            if (
                not isinstance(chunk_id, int)
                or isinstance(chunk_id, bool)
                or chunk_id < 0
            ):
                raise ValueError("Invalid chunk ID.")

            # Vectorised validation (much faster than per-value loops).
            try:
                vector = np.asarray(embedding, dtype=np.float64)
            except (TypeError, ValueError):
                raise ValueError("Invalid embedding vector.")

            if vector.ndim != 1 or vector.size == 0:
                raise ValueError("Invalid embedding vector.")

            if not np.isfinite(vector).all():
                raise ValueError("Embedding contains non-finite values.")

            ids.append(f"chunk_{chunk_id}")
            documents.append(text)
            metadatas.append({
                "page_number": page_number,
                "chunk_id": chunk_id
            })
            vectors.append(vector.tolist())

        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate chunk IDs found in input.")

        # Batch upserts: Chroma limits the size of a single call.
        for start in range(0, len(ids), _BATCH_SIZE):
            end = start + _BATCH_SIZE
            self.collection.upsert(
                ids=ids[start:end],
                embeddings=vectors[start:end],
                documents=documents[start:end],
                metadatas=metadatas[start:end],
            )

        return len(chunks)

    def get_collection_count(self) -> int:

        """
        Return the number of stored chunks.
        """

        return self.collection.count()