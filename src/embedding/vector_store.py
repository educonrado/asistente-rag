from typing import List, Dict, Any, Optional
import chromadb
from chromadb.utils import embedding_functions
from utils.logger import setup_logger

logger = setup_logger(__name__)


class VectorStore:
    """Manages vector storage and similarity search using ChromaDB."""
    
    def __init__(self, persistence_path: str, embedding_function: 'SentenceTransformer', model_name: str) -> None:
        """
        Initialize VectorStore with persistent ChromaDB client.
        
        Args:
            persistence_path: Path to ChromaDB persistence directory
            embedding_function: Pre-loaded SentenceTransformer model instance
            model_name: Name of the embedding model for ChromaDB
            
        Raises:
            Exception: If ChromaDB initialization fails
        """
        try:
            logger.debug(f"Initializing ChromaDB client at {persistence_path}")
            self.client = chromadb.PersistentClient(path=persistence_path)
            
            self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name=model_name
            )
            
            self.collection = self.client.get_or_create_collection(
                name="documents",
                embedding_function=self.embedding_fn
            )
            logger.info(f"VectorStore initialized successfully. Collection: {self.collection.name}")
        except Exception as e:
            logger.error(f"Failed to initialize VectorStore: {e}", exc_info=True)
            raise
    
    def add_documents(self, ids: List[str], documents: List[str], metadatas: List[Dict[str, Any]]) -> None:
        """
        Add documents to the vector store.
        
        Args:
            ids: List of unique document identifiers
            documents: List of document texts
            metadatas: List of metadata dictionaries for each document
            
        Raises:
            ValueError: If inputs have mismatched lengths
            Exception: If addition fails
        """
        if len(ids) != len(documents) or len(ids) != len(metadatas):
            raise ValueError("ids, documents, and metadatas must have the same length")
        
        try:
            logger.debug(f"Adding {len(documents)} documents to collection")
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )
            logger.debug(f"Successfully added {len(documents)} documents")
        except Exception as e:
            logger.error(f"Failed to add documents to vector store: {e}", exc_info=True)
            raise

    def search(self, query: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Search for similar documents using semantic similarity.
        
        Args:
            query: Search query text
            top_k: Number of top results to return
            
        Returns:
            Dictionary containing search results
            
        Raises:
            Exception: If search fails
        """
        try:
            logger.debug(f"Searching for: '{query}' (top_k={top_k})")
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k
            )
            logger.debug(f"Found {len(results.get('ids', [[]])[0])} results")
            return results
        except Exception as e:
            logger.error(f"Search failed: {e}", exc_info=True)
            raise
