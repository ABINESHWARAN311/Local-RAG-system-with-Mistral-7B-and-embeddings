import os
import json
import logging
from typing import List, Dict, Tuple, Optional
import numpy as np
import faiss
from pathlib import Path
from config import VECTOR_STORE_PATH

logger = logging.getLogger(__name__)


class VectorStore:
    """FAISS-based vector store for efficient similarity search"""

    def __init__(self):
        self.index = None
        self.embeddings = None
        self.metadata_store = {}  # Store metadata for each vector
        self.vector_store_path = Path(VECTOR_STORE_PATH)
        self.vector_store_path.parent.mkdir(parents=True, exist_ok=True)

    def create_index(self, embedding_dim: int):
        """Create FAISS index"""
        try:
            # Using IndexFlatL2 for L2 distance (good for semantic search)
            self.index = faiss.IndexFlatL2(embedding_dim)
            logger.info(f"Created FAISS index with dimension {embedding_dim}")
        except Exception as e:
            logger.error(f"Error creating FAISS index: {e}")
            raise

    def add_embeddings(
        self,
        embeddings: List[List[float]],
        metadata_list: List[Dict]
    ) -> int:
        """
        Add embeddings to the index
        Returns: number of vectors added
        """
        try:
            if self.index is None:
                self.create_index(len(embeddings[0]))

            embeddings_array = np.array(embeddings, dtype=np.float32)

            # Normalize vectors for better results
            faiss.normalize_L2(embeddings_array)

            self.index.add(embeddings_array)

            # Store embeddings for later selective deletion
            if self.embeddings is None:
                self.embeddings = embeddings_array
            else:
                self.embeddings = np.vstack([self.embeddings, embeddings_array])

            # Store metadata
            start_idx = len(self.metadata_store)
            for i, metadata in enumerate(metadata_list):
                self.metadata_store[start_idx + i] = metadata

            logger.info(f"Added {len(embeddings)} embeddings to index")
            return len(embeddings)

        except Exception as e:
            logger.error(f"Error adding embeddings: {e}")
            raise

    def search(self, query_embedding: List[float], k: int = 5) -> List[Dict]:
        """
        Search for similar embeddings
        Returns: list of {text, metadata, distance, score}
        """
        try:
            if self.index is None or self.index.ntotal == 0:
                logger.warning("Vector store is empty")
                return []

            query_array = np.array([query_embedding], dtype=np.float32)
            faiss.normalize_L2(query_array)

            distances, indices = self.index.search(query_array, min(k, self.index.ntotal))

            results = []
            for distance, idx in zip(distances[0], indices[0]):
                if idx >= 0 and idx in self.metadata_store:
                    metadata = self.metadata_store[idx]
                    # Convert L2 distance to similarity score (0-1)
                    similarity = 1 / (1 + distance)
                    results.append({
                        "text": metadata.get("text", ""),
                        "metadata": {k: v for k, v in metadata.items() if k != "text"},
                        "distance": float(distance),
                        "similarity_score": float(similarity)
                    })

            return results

        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            raise

    def save_index(self, path: str = None):
        """Save index and metadata to disk"""
        try:
            path = path or str(self.vector_store_path)
            Path(path).parent.mkdir(parents=True, exist_ok=True)

            if self.index is None:
                logger.warning("No index to save")
                return

            # Save FAISS index
            faiss.write_index(self.index, f"{path}.faiss")

            # Save metadata
            with open(f"{path}.json", "w") as f:
                # Convert numpy types to Python types for JSON serialization
                metadata_serializable = {
                    str(k): v for k, v in self.metadata_store.items()
                }
                json.dump(metadata_serializable, f, indent=2)

            logger.info(f"Vector store saved to {path}")

        except Exception as e:
            logger.error(f"Error saving index: {e}")
            raise

    def load_index(self, path: str = None):
        """Load index and metadata from disk"""
        try:
            path = path or str(self.vector_store_path)

            if not os.path.exists(f"{path}.faiss"):
                logger.warning(f"No saved index found at {path}")
                return False

            # Load FAISS index
            self.index = faiss.read_index(f"{path}.faiss")

            # Load metadata
            with open(f"{path}.json", "r") as f:
                metadata_dict = json.load(f)
                self.metadata_store = {int(k): v for k, v in metadata_dict.items()}

            # Reconstruct embeddings from the index for later selective deletion
            if self.index is not None and self.index.ntotal > 0 and hasattr(self.index, 'reconstruct'):
                self.embeddings = np.vstack([
                    self.index.reconstruct(i) for i in range(self.index.ntotal)
                ]).astype(np.float32)
            else:
                self.embeddings = None

            logger.info(f"Vector store loaded from {path}")
            return True

        except Exception as e:
            logger.error(f"Error loading index: {e}")
            return False

    def delete_index(self, path: str = None):
        """Delete saved index and metadata"""
        try:
            path = path or str(self.vector_store_path)
            if os.path.exists(f"{path}.faiss"):
                os.remove(f"{path}.faiss")
            if os.path.exists(f"{path}.json"):
                os.remove(f"{path}.json")
            self.index = None
            self.embeddings = None
            self.metadata_store = {}
            logger.info(f"Vector store deleted from {path}")
        except Exception as e:
            logger.error(f"Error deleting index: {e}")
            raise

    def delete_documents(self, document_names: List[str]) -> int:
        """Remove vectors for selected documents and rebuild the index"""
        try:
            if self.index is None or self.index.ntotal == 0:
                return 0

            if not document_names:
                return 0

            keep_indices = [
                idx for idx, metadata in self.metadata_store.items()
                if metadata.get("document_name") not in document_names
            ]

            if not keep_indices:
                self.delete_index()
                return 0

            embedding_dim = self.index.d
            if self.embeddings is not None and len(self.embeddings) == self.index.ntotal:
                keep_embeddings = self.embeddings[keep_indices]
            elif hasattr(self.index, 'reconstruct'):
                keep_embeddings = np.vstack([
                    self.index.reconstruct(idx) for idx in keep_indices
                ]).astype(np.float32)
            else:
                raise ValueError("Unable to reconstruct embeddings for selective deletion")

            faiss.normalize_L2(keep_embeddings)
            self.index = faiss.IndexFlatL2(embedding_dim)
            self.index.add(keep_embeddings)
            self.embeddings = keep_embeddings

            new_metadata = {
                new_idx: self.metadata_store[old_idx]
                for new_idx, old_idx in enumerate(keep_indices)
            }
            self.metadata_store = new_metadata

            logger.info(f"Removed vectors for documents: {document_names}")
            return len(keep_indices)
        except Exception as e:
            logger.error(f"Error deleting document vectors: {e}")
            raise

    def get_stats(self) -> Dict:
        """Get statistics about the vector store"""
        if self.index is None:
            return {"total_vectors": 0}

        return {
            "total_vectors": self.index.ntotal,
            "embedding_dimension": self.index.d,
            "metadata_entries": len(self.metadata_store)
        }
