"""
Example usage of the improved search functionality.

Run this script to see search in action.
"""

import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import yaml
from embedding.embedding_model import load_embedding_model
from embedding.vector_store import VectorStore
from llm.search_handler import SearchHandler, search_and_display
from utils.logger import setup_logger

logger = setup_logger(__name__)


def example_1_basic_search():
    """Example 1: Basic semantic search."""
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Semantic Search")
    print("="*70)
    
    with open('config.yaml') as f:
        config = yaml.safe_load(f)
    
    model = load_embedding_model(config['indexacion']['embedding_model'])
    vector_store = VectorStore(
        config['rutas']['chroma_db'],
        model,
        config['indexacion']['embedding_model']
    )
    
    search_handler = SearchHandler(vector_store, config)
    
    queries = [
        "conceptos fundamentales de seguridad",
        "tipos de ataques informáticos",
        "protección de datos",
    ]
    
    for query in queries:
        print(f"\nQuery: {query}")
        results = search_handler.search(query, top_k=3)
        
        if results:
            for result in results:
                print(f"  [{result.rank}] {result.source}")
                print(f"      Relevance: {result.relevance_score:.2%}")
                print(f"      {result.content[:100]}...")
        else:
            print("  No results found")


def example_2_summary():
    """Example 2: Search with summary statistics."""
    print("\n" + "="*70)
    print("EXAMPLE 2: Search with Summary")
    print("="*70)
    
    with open('config.yaml') as f:
        config = yaml.safe_load(f)
    
    model = load_embedding_model(config['indexacion']['embedding_model'])
    vector_store = VectorStore(
        config['rutas']['chroma_db'],
        model,
        config['indexacion']['embedding_model']
    )
    
    search_handler = SearchHandler(vector_store, config)
    query = "principales amenazas de seguridad"
    
    results = search_handler.search(query)
    summary = search_handler.get_summary(results)
    
    print(f"\nQuery: {query}")
    print(f"Total results: {summary['total_results']}")
    print(f"Average relevance: {summary['average_relevance']:.2%}")
    print(f"Best match: {summary['best_match']} ({summary['best_match_score']:.2%})")
    print(f"Sources: {', '.join(summary['sources'])}")


def example_3_formatted_context():
    """Example 3: Getting formatted context for LLM."""
    print("\n" + "="*70)
    print("EXAMPLE 3: Formatted Context")
    print("="*70)
    
    with open('config.yaml') as f:
        config = yaml.safe_load(f)
    
    model = load_embedding_model(config['indexacion']['embedding_model'])
    vector_store = VectorStore(
        config['rutas']['chroma_db'],
        model,
        config['indexacion']['embedding_model']
    )
    
    search_handler = SearchHandler(vector_store, config)
    query = "importancia de la ciberseguridad"
    
    results = search_handler.search(query)
    
    # With metadata
    print("\n--- Context WITH Metadata ---")
    context_with_meta = search_handler.format_context(results, include_metadata=True)
    print(context_with_meta[:500] + "...")
    
    # Without metadata (for LLM)
    print("\n--- Context WITHOUT Metadata (for LLM) ---")
    context_without_meta = search_handler.format_context(results, include_metadata=False)
    print(context_without_meta[:500] + "...")


def example_4_error_handling():
    """Example 4: Error handling in searches."""
    print("\n" + "="*70)
    print("EXAMPLE 4: Error Handling")
    print("="*70)
    
    with open('config.yaml') as f:
        config = yaml.safe_load(f)
    
    model = load_embedding_model(config['indexacion']['embedding_model'])
    vector_store = VectorStore(
        config['rutas']['chroma_db'],
        model,
        config['indexacion']['embedding_model']
    )
    
    search_handler = SearchHandler(vector_store, config)
    
    # Test 1: Empty query
    print("\n[Test 1] Empty query handling:")
    result = search_and_display("", search_handler, verbose=False)
    print(f"  Success: {result['success']}")
    print(f"  Error: {result['error']}")
    
    # Test 2: Valid query
    print("\n[Test 2] Valid query:")
    result = search_and_display("seguridad de redes", search_handler, verbose=False)
    print(f"  Success: {result['success']}")
    print(f"  Results: {result['summary']['total_results']}")


def main():
    """Run all examples."""
    print("\n" + "="*70)
    print("RAG ASSISTANT - SEARCH EXAMPLES")
    print("="*70)
    
    try:
        # Check if documents are indexed
        if not os.path.exists('chroma_db'):
            print("\nERROR: Documents not indexed yet!")
            print("Run: python src/main.py --index data/pdf_prueba")
            print("Then run this script again.")
            return
        
        example_1_basic_search()
        example_2_summary()
        example_3_formatted_context()
        example_4_error_handling()
        
        print("\n" + "="*70)
        print("All examples completed successfully!")
        print("="*70)
        
    except Exception as e:
        logger.error(f"Example failed: {e}", exc_info=True)
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()
