import os
from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from processors.leer_pdf import extract_text_from_pdf
from utils.file_utils import calculate_file_hash
from utils.logger import setup_logger

logger = setup_logger(__name__)


def index_pdfs(folder_path: str, vector_store: 'VectorStore', config: Dict[str, Any]) -> int:
    """
    Process all PDFs in a folder and index them in the vector store.
    
    Args:
        folder_path: Path to folder containing PDFs
        vector_store: VectorStore instance for storing embeddings
        config: Configuration dictionary
        
    Returns:
        Total number of chunks created
        
    Raises:
        ValueError: If folder path is invalid
    """
    if not os.path.isdir(folder_path):
        raise ValueError(f"Invalid folder path: {folder_path}")
    
    chunk_size = config['indexacion']['chunk_size']
    chunk_overlap = config['indexacion']['chunk_overlap']
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "## ",      # Large section headers
            "# ",       # Section headers
            "\n\n",     # Paragraphs
            "•",        # Bullet points
            "-",        # Dashes
            "\n",       # Single line breaks
            " ",        # Spaces
            ""          # Last resort
        ]
    )

    pdf_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.pdf')]
    
    if not pdf_files:
        logger.warning(f"No PDF files found in {folder_path}")
        return 0
    
    logger.info(f"Found {len(pdf_files)} PDF files to process")
    total_chunks = 0

    for filename in pdf_files:
        file_path = os.path.join(folder_path, filename)
        logger.debug(f"Processing: {filename}")
        
        try:
            pages = extract_text_from_pdf(file_path)
            
            if not pages:
                logger.warning(f"No text extracted from {filename}")
                continue
            
            full_text = "\n".join([page['text'] for page in pages])
            
            if not full_text.strip():
                logger.warning(f"Empty content after extraction from {filename}")
                continue
            
            chunks = text_splitter.split_text(full_text)
            
            chunk_ids = [f"{filename}_chunk_{i}" for i in range(len(chunks))]
            metadatas = [
                {
                    "source": filename,
                    "type": "pdf",
                    "pages": len(pages),
                    "file_hash": calculate_file_hash(file_path)
                } 
                for _ in chunks
            ]
            
            vector_store.add_documents(chunk_ids, chunks, metadatas)
            total_chunks += len(chunks)
            logger.info(f"[OK] {filename}: {len(chunks)} chunks indexed")
            
        except Exception as e:
            logger.error(f"Error processing {filename}: {e}", exc_info=True)
            continue
    
    return total_chunks