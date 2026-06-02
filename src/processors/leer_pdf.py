from typing import List, Dict, Any
import pymupdf
from utils.logger import setup_logger

logger = setup_logger(__name__)


def extract_text_from_pdf(pdf_path: str) -> List[Dict[str, Any]]:
    """
    Extract text from a PDF file page by page.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        List of dictionaries with page number and extracted text
        
    Raises:
        FileNotFoundError: If PDF file doesn't exist
        Exception: If text extraction fails
    """
    results = []
    try:
        logger.debug(f"Extracting text from PDF: {pdf_path}")
        document = pymupdf.open(pdf_path)
        
        for page_num, page in enumerate(document, start=1):
            text = page.get_text()
            if text.strip():
                results.append({"page": page_num, "text": text})
        
        document.close()
        logger.debug(f"Extracted {len(results)} pages from {pdf_path}")
        
    except FileNotFoundError:
        logger.error(f"PDF file not found: {pdf_path}")
        raise
    except Exception as e:
        logger.error(f"Error extracting text from {pdf_path}: {e}", exc_info=True)
        raise
    
    return results