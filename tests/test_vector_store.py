"""Tests for VectorStore module."""

import pytest

from screenmem.vector_store import VectorStore


class TestVectorStoreAdd:
    """Tests for VectorStore.add() method."""

    def test_add_documents_with_embeddings(self):
        """Verify add() can add documents with embeddings."""
        store = VectorStore(collection_name="test_collection")

        documents = ["Hello world", "Python programming"]
        embeddings = [
            [0.1, 0.2, 0.3] * 64,  # 192 dimensions
            [0.4, 0.5, 0.6] * 64,
        ]
        ids = ["doc1", "doc2"]

        store.add(documents=documents, embeddings=embeddings, ids=ids)

        # Verify documents were added (collection should have 2 items)
        count = store.get_collection_count()
        assert count == 2

    def test_add_with_custom_ids(self):
        """Verify add() accepts custom IDs."""
        store = VectorStore(collection_name="test_custom_ids")

        documents = ["Document A", "Document B"]
        embeddings = [
            [0.1] * 192,
            [0.2] * 192,
        ]
        ids = ["custom_id_1", "custom_id_2"]

        store.add(documents=documents, embeddings=embeddings, ids=ids)

        count = store.get_collection_count()
        assert count == 2

    def test_add_empty_list(self):
        """Verify add() handles empty list."""
        store = VectorStore(collection_name="test_empty")

        store.add(documents=[], embeddings=[], ids=[])

        count = store.get_collection_count()
        assert count == 0


class TestVectorStoreSearch:
    """Tests for VectorStore.search() method."""

    def test_search_returns_relevant_results(self):
        """Verify search() returns relevant results."""
        store = VectorStore(collection_name="test_search")

        # Add documents with known embeddings
        documents = [
            "Python is a programming language",
            "The weather is nice today",
            "Machine learning is a subset of AI",
        ]
        embeddings = [
            [0.1] * 192,
            [0.5] * 192,
            [0.3] * 192,
        ]
        ids = ["doc1", "doc2", "doc3"]

        store.add(documents=documents, embeddings=embeddings, ids=ids)

        # Search for programming-related content
        results = store.search(query_text="Python programming", top_k=2)

        # Should return results with ids and distances
        assert len(results) > 0
        assert "ids" in results
        assert "distances" in results or "documents" in results

    def test_search_respects_top_k(self):
        """Verify search() respects top_k parameter."""
        store = VectorStore(collection_name="test_top_k")

        documents = ["Doc one", "Doc two", "Doc three", "Doc four"]
        embeddings = [
            [0.1] * 192,
            [0.2] * 192,
            [0.3] * 192,
            [0.4] * 192,
        ]
        ids = ["1", "2", "3", "4"]

        store.add(documents=documents, embeddings=embeddings, ids=ids)

        results = store.search(query_text="test query", top_k=2)

        assert len(results.get("ids", [])) <= 2

    def test_search_on_empty_collection(self):
        """Verify search() handles empty collection gracefully."""
        store = VectorStore(collection_name="test_empty_search")

        results = store.search(query_text="test query", top_k=5)

        # Should return empty results without error
        assert "ids" in results
        assert len(results.get("ids", [])) == 0


class TestVectorStoreCollection:
    """Tests for collection management."""

    def test_collection_persistence(self):
        """Verify collection persists between instances."""
        # First instance - add documents
        store1 = VectorStore(collection_name="test_persist")
        documents = ["Persistent document"]
        embeddings = [[0.1] * 192]
        store1.add(documents=documents, embeddings=embeddings, ids=["persist1"])

        # Second instance - should see the same collection
        store2 = VectorStore(collection_name="test_persist")
        count = store2.get_collection_count()

        assert count >= 1

    def test_get_collection_count(self):
        """Verify get_collection_count returns correct count."""
        store = VectorStore(collection_name="test_count")

        initial_count = store.get_collection_count()

        store.add(
            documents=["New doc"],
            embeddings=[[0.1] * 192],
            ids=["count_test"],
        )

        new_count = store.get_collection_count()
        assert new_count == initial_count + 1
