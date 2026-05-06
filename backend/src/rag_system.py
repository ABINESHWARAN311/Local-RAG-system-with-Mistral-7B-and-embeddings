import logging
from typing import List, Dict, Optional
from .pdf_processor import PDFProcessor
from .embeddings import EmbeddingManager
from .vector_store import VectorStore
from .llm_interface import LLMInterface

logger = logging.getLogger(__name__)


class RAGSystem:
    """Main RAG system orchestrating PDF processing, embeddings, and LLM"""

    def __init__(self):
        logger.info("Initializing RAG System...")
        self.pdf_processor = PDFProcessor()
        self.embedding_manager = EmbeddingManager()
        self.vector_store = VectorStore()
        self.llm = LLMInterface()

        # Try to load existing index
        if not self.vector_store.load_index():
            logger.info("Starting with empty vector store")

    def ingest_document(self, pdf_path: str, document_name: str = None) -> Dict:
        """
        Ingest a PDF document into the RAG system
        """
        try:
            if document_name is None:
                document_name = pdf_path.split("/")[-1]

            logger.info(f"Ingesting document: {document_name}")

            # Process PDF
            pdf_data = self.pdf_processor.extract_text_and_images(pdf_path)
            text = pdf_data["text"]

            if not text:
                logger.warning(f"No text extracted from {pdf_path}")
                return {"success": False, "error": "No text extracted"}

            # Chunk text
            chunks = self.embedding_manager.chunk_text(
                text,
                metadata={
                    "document_name": document_name,
                    "document_path": pdf_path,
                    "total_pages": pdf_data["metadata"].get("page_count", 0),
                    "images_found": len(pdf_data["images"])
                }
            )

            # Generate embeddings
            chunk_texts = [c["text"] for c in chunks]
            embeddings = self.embedding_manager.embed_texts(chunk_texts)

            # Prepare metadata for vector store
            metadata_list = []
            for i, chunk in enumerate(chunks):
                meta = chunk["metadata"].copy()
                meta["text"] = chunk["text"]
                metadata_list.append(meta)

            # Add to vector store
            vectors_added = self.vector_store.add_embeddings(embeddings, metadata_list)

            # Save updated index
            self.vector_store.save_index()

            logger.info(f"Document ingested: {vectors_added} vectors added")

            return {
                "success": True,
                "document_name": document_name,
                "chunks_created": len(chunks),
                "vectors_added": vectors_added,
                "images_extracted": len(pdf_data["images"]),
                "pages": pdf_data["metadata"].get("page_count", 0)
            }

        except Exception as e:
            logger.error(f"Error ingesting document: {e}")
            return {"success": False, "error": str(e)}

    def query(self, question: str, k: int = 5) -> Dict:
        """
        Query the RAG system with a question
        Returns: {answer, sources, metadata}
        """
        retrieval_count = 0
        try:
            logger.info(f"Processing query: {question}")

            # Check if vector store has content
            stats = self.vector_store.get_stats()
            if stats.get("total_vectors", 0) == 0:
                return {
                    "answer": "The vector store is empty. Please ingest some documents first.",
                    "sources": [],
                    "context_used": 0,
                    "retrieval_count": 0,
                    "error": "Empty vector store"
                }

            # Generate query embedding
            query_embedding = self.embedding_manager.embed_query(question)

            # Search vector store
            retrieved_docs = self.vector_store.search(query_embedding, k=k)
            retrieval_count = len(retrieved_docs)

            if not retrieved_docs:
                return {
                    "answer": "No relevant documents found for your query.",
                    "sources": [],
                    "context_used": 0,
                    "retrieval_count": 0
                }

            # Generate response with LLM
            result = self.llm.chat_with_context(question, retrieved_docs)

            result["retrieval_count"] = retrieval_count
            result["vector_store_size"] = stats

            return result

        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "answer": f"Error: {str(e)}",
                "sources": [],
                "context_used": 0,
                "retrieval_count": retrieval_count,
                "error": str(e)
            }

    def get_system_info(self) -> Dict:
        """Get information about the RAG system"""
        return {
            "embedding_model": self.embedding_manager.get_model_info(),
            "llm_model": self.llm.get_model_info(),
            "vector_store": self.vector_store.get_stats()
        }

    def clear_vector_store(self):
        """Clear all data from vector store"""
        try:
            self.vector_store.delete_index()
            logger.info("Vector store cleared")
            return {"success": True, "message": "Vector store cleared"}
        except Exception as e:
            logger.error(f"Error clearing vector store: {e}")
            return {"success": False, "error": str(e)}

    def clear_documents(self, document_names: List[str]):
        """Clear vectors for selected documents only"""
        try:
            removed_count = self.vector_store.delete_documents(document_names)
            return {
                "success": True,
                "message": f"Cleared vectors for {len(document_names)} documents.",
                "remaining_vectors": self.vector_store.get_stats().get("total_vectors", 0),
                "remaining_documents": self.vector_store.get_stats().get("metadata_entries", 0),
                "removed_count": removed_count
            }
        except Exception as e:
            logger.error(f"Error clearing selected documents: {e}")
            return {"success": False, "error": str(e)}
