"""
Search handler module for improved document search and result formatting.

Provides semantic search with enhanced result presentation and ranking.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from utils.logger import setup_logger

logger = setup_logger(__name__)


@dataclass
class SearchResult:
    """Represents a single search result."""
    rank: int
    source: str
    content: str
    relevance_score: float
    page: Optional[int] = None
    
    def __str__(self) -> str:
        """Format result for display."""
        return f"[{self.rank}] {self.source} (Page {self.page})\nScore: {self.relevance_score:.2%}\n{self.content[:200]}...\n"


class SearchHandler:
    """Handles semantic search queries and result formatting."""
    
    def __init__(self, vector_store: 'VectorStore', config: Dict[str, Any]) -> None:
        """
        Initialize search handler with vector store and configuration.
        
        Args:
            vector_store: VectorStore instance for semantic search
            config: Configuration dictionary containing search parameters
        """
        self.vector_store = vector_store
        self.config = config
        self.top_k = config.get('busqueda', {}).get('top_k', 3)
        logger.info(f"SearchHandler initialized with top_k={self.top_k}")
    
    def search(self, query: str, top_k: Optional[int] = None) -> List[SearchResult]:
        """
        Perform semantic search on indexed documents.
        
        Args:
            query: Search query string
            top_k: Number of results to return (uses config default if None)
            
        Returns:
            List of SearchResult objects ranked by relevance
            
        Raises:
            ValueError: If query is empty or invalid
            Exception: If search operation fails
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
        
        top_k = top_k or self.top_k
        
        try:
            logger.info(f"Searching for: '{query}' (top_k={top_k})")
            results = self.vector_store.search(query, top_k)
            
            search_results = self._format_results(results)
            logger.info(f"Found {len(search_results)} results")
            
            return search_results
            
        except Exception as e:
            logger.error(f"Search failed: {e}", exc_info=True)
            raise
    
    def _format_results(self, raw_results: Dict[str, Any]) -> List[SearchResult]:
        """
        Convert raw ChromaDB results to SearchResult objects.
        
        Args:
            raw_results: Raw results from vector_store.search()
            
        Returns:
            Sorted list of SearchResult objects
        """
        formatted_results = []
        
        ids = raw_results.get('ids', [[]])[0]
        documents = raw_results.get('documents', [[]])[0]
        metadatas = raw_results.get('metadatas', [[]])[0]
        distances = raw_results.get('distances', [[]])[0]
        
        for rank, (doc_id, content, metadata, distance) in enumerate(
            zip(ids, documents, metadatas, distances), start=1
        ):
            relevance = 1 - distance if distance is not None else 0.5
            
            result = SearchResult(
                rank=rank,
                source=metadata.get('source', 'Unknown'),
                content=content,
                relevance_score=relevance,
                page=metadata.get('pages', None)
            )
            formatted_results.append(result)
            
            logger.debug(
                f"Result {rank}: {result.source} (relevance: {relevance:.2%})"
            )
        
        return formatted_results
    
    def format_context(self, results: List[SearchResult], include_metadata: bool = True) -> str:
        """
        Format search results as context for display or LLM input.
        
        Args:
            results: List of SearchResult objects
            include_metadata: Whether to include source metadata
            
        Returns:
            Formatted string combining all results
        """
        if not results:
            return "No results found."
        
        formatted_parts = []
        
        for result in results:
            if include_metadata:
                header = f"\n{'='*60}\n[Result {result.rank}] Source: {result.source}\nRelevance: {result.relevance_score:.2%}\n{'='*60}"
                formatted_parts.append(f"{header}\n{result.content}\n")
            else:
                formatted_parts.append(f"{result.content}\n")
        
        return "\n---\n".join(formatted_parts)
    
    def get_summary(self, results: List[SearchResult]) -> Dict[str, Any]:
        """
        Get summary statistics of search results.
        
        Args:
            results: List of SearchResult objects
            
        Returns:
            Dictionary with search statistics
        """
        if not results:
            return {
                'total_results': 0,
                'average_relevance': 0.0,
                'sources': []
            }
        
        average_relevance = sum(r.relevance_score for r in results) / len(results)
        unique_sources = set(r.source for r in results)
        
        summary = {
            'total_results': len(results),
            'average_relevance': average_relevance,
            'sources': list(unique_sources),
            'best_match': results[0].source if results else None,
            'best_match_score': results[0].relevance_score if results else None
        }
        
        logger.debug(f"Search summary: {summary}")
        return summary


def search_and_display(query: str, search_handler: SearchHandler, verbose: bool = True) -> Dict[str, Any]:
    """
    Convenience function for searching and displaying results.
    
    Args:
        query: Search query string
        search_handler: SearchHandler instance
        verbose: Whether to print results to console
        
    Returns:
        Dictionary with results and metadata
    """
    try:
        results = search_handler.search(query)
        summary = search_handler.get_summary(results)
        context = search_handler.format_context(results)
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"SEARCH RESULTS FOR: '{query}'")
            print(f"{'='*60}")
            print(f"Found {summary['total_results']} results")
            print(f"Average relevance: {summary['average_relevance']:.2%}\n")
            print(context)
            print(f"\n{'='*60}")
        
        return {
            'query': query,
            'results': results,
            'summary': summary,
            'context': context,
            'success': True
        }
        
    except ValueError as e:
        logger.warning(f"Invalid search query: {e}")
        return {
            'query': query,
            'results': [],
            'summary': None,
            'context': None,
            'success': False,
            'error': str(e)
        }
    except Exception as e:
        logger.error(f"Search operation failed: {e}", exc_info=True)
        return {
            'query': query,
            'results': [],
            'summary': None,
            'context': None,
            'success': False,
            'error': str(e)
        }
