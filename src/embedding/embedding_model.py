from sentence_transformers import SentenceTransformer
from utils.logger import setup_logger

logger = setup_logger(__name__)


def load_embedding_model(model_name: str) -> SentenceTransformer:
    """
    Load a pre-trained embedding model from Hugging Face.
    
    Args:
        model_name: Name of the model (e.g., 'sentence-transformers/all-MiniLM-L6-v2')
        
    Returns:
        SentenceTransformer instance
        
    Raises:
        Exception: If model fails to load
    """
    try:
        logger.info(f"Loading embedding model: {model_name}")
        model = SentenceTransformer(model_name)
        logger.info(f"Model loaded successfully. Dimensions: {model.get_sentence_embedding_dimension()}")
        return model
    except Exception as e:
        logger.error(f"Failed to load embedding model {model_name}: {e}", exc_info=True)
        raise