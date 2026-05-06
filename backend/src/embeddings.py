import os
import logging
from typing import List, Dict, Tuple
import torch
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from config import EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP, DEVICE

logger = logging.getLogger(__name__)


class EmbeddingManager:
    """Manage text embeddings using sentence-transformers"""

    def __init__(self):
        self.device = DEVICE if torch.cuda.is_available() else "cpu"
        logger.info(f"Loading embedding model on {self.device}: {EMBEDDING_MODEL}")
        
        # Convert to absolute path if it's a local path
        model_path = EMBEDDING_MODEL
        if os.path.exists(model_path):
            model_path = os.path.abspath(model_path)
            logger.info(f"Using local model path: {model_path}")
        
        self.model = SentenceTransformer(model_path, device=self.device)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len,
        )

    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Split text into chunks
        Returns list of {text, metadata}
        """
        try:
            chunks = self.text_splitter.split_text(text)
            chunked_data = []

            for i, chunk in enumerate(chunks):
                chunk_meta = metadata.copy() if metadata else {}
                chunk_meta["chunk_id"] = i
                chunk_meta["chunk_size"] = len(chunk)

                chunked_data.append({
                    "text": chunk,
                    "metadata": chunk_meta
                })

            logger.info(f"Text split into {len(chunks)} chunks")
            return chunked_data

        except Exception as e:
            logger.error(f"Error chunking text: {e}")
            raise

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for texts
        Returns list of embedding vectors
        """
        try:
            logger.info(f"Generating embeddings for {len(texts)} texts")
            embeddings = self.model.encode(
                texts,
                batch_size=32,
                show_progress_bar=True,
                convert_to_tensor=False
            )
            return embeddings.tolist()

        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise

    def embed_query(self, query: str) -> List[float]:
        """Generate embedding for a single query"""
        try:
            embedding = self.model.encode(query, convert_to_tensor=False)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error embedding query: {e}")
            raise

    def embed_batch(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """Generate embeddings for batch of texts"""
        try:
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=False,
                convert_to_tensor=False
            )
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Error embedding batch: {e}")
            raise

    def get_model_info(self) -> Dict:
        """Get information about the embedding model"""
        return {
            "model_name": EMBEDDING_MODEL,
            "device": self.device,
            "embedding_dimension": self.model.get_sentence_embedding_dimension(),
            "max_seq_length": self.model.get_max_seq_length()
        }
