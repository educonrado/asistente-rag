import argparse
import os
import yaml
from typing import Dict, Any
from utils.logger import setup_logger
from embedding.embedding_model import load_embedding_model
from embedding.vector_store import VectorStore
from indexer import index_pdfs
from llm.search_handler import SearchHandler, search_and_display

logger = setup_logger(__name__)


def load_config(config_path: str = None) -> Dict[str, Any]:
    """Load configuration from YAML file."""
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded successfully from {config_path}")
        return config
    except FileNotFoundError:
        logger.error(f"Configuration file not found: {config_path}")
        raise
    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML configuration: {e}")
        raise


def initialize_components(config: Dict[str, Any]) -> tuple:
    """
    Initialize embedding model and vector store.
    
    Returns:
        Tuple of (embedding_model, vector_store)
    """
    logger.info("Loading embedding model...")
    embedding_model = load_embedding_model(config['indexacion']['embedding_model'])
    
    logger.info("Initializing vector store...")
    vector_store = VectorStore(
        config['rutas']['chroma_db'], 
        embedding_model, 
        config['indexacion']['embedding_model']
    )
    
    return embedding_model, vector_store


def main() -> None:
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description="RAG Assistant - Index and Search PDFs"
    )
    parser.add_argument("--index", help="Path to folder containing PDFs to index")
    parser.add_argument("--query", help="Search query in indexed documents")
    parser.add_argument("--interactive", action="store_true", help="Start interactive search mode")
    args = parser.parse_args()

    try:
        config = load_config()
        _, vector_store = initialize_components(config)

        if args.index:
            if not os.path.isdir(args.index):
                logger.error(f"Index path does not exist: {args.index}")
                return
            
            logger.info(f"Indexing folder: {args.index}")
            total = index_pdfs(args.index, vector_store, config)
            logger.info(f"Indexing completed. Total chunks: {total}")
        
        elif args.query:
            search_handler = SearchHandler(vector_store, config)
            logger.info(f"Processing query: '{args.query}'")
            search_and_display(args.query, search_handler, verbose=True)
        
        elif args.interactive:
            search_handler = SearchHandler(vector_store, config)
            logger.info("Starting interactive search mode")
            interactive_search(search_handler)
        
        else:
            parser.print_help()
    
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        raise


def interactive_search(search_handler: SearchHandler) -> None:
    """
    Start interactive search mode for continuous queries.
    
    Args:
        search_handler: SearchHandler instance for performing searches
    """
    print("\n" + "="*60)
    print("INTERACTIVE SEARCH MODE")
    print("="*60)
    print("Type your queries below. Press 'exit' or 'quit' to exit.\n")
    
    while True:
        try:
            query = input("Query: ").strip()
            
            if query.lower() in ('exit', 'quit', 'q'):
                logger.info("Exiting interactive mode")
                print("\nGoodbye!")
                break
            
            if not query:
                print("Please enter a query.\n")
                continue
            
            result = search_and_display(query, search_handler, verbose=True)
            
            if not result['success']:
                print(f"Error: {result['error']}\n")
        
        except KeyboardInterrupt:
            logger.info("Interactive mode interrupted by user")
            print("\n\nExiting...")
            break
        except Exception as e:
            logger.error(f"Error in interactive mode: {e}")
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()