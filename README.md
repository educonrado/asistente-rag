# RAG Assistant - PDF Indexing and Search

A production-ready Retrieval-Augmented Generation (RAG) system for indexing and searching PDF documents using semantic embeddings.

## Features

- 📄 **PDF Processing**: Extract text from PDF documents automatically
- 🔍 **Semantic Search**: Find similar documents using sentence transformers
- 💾 **Persistent Storage**: ChromaDB for vector storage and management
- 📊 **Embeddings**: Sentence-Transformers for generating document embeddings
- 📝 **Logging**: Comprehensive logging to file and console
- ⚙️ **Configuration**: YAML-based configuration management
- 🛡️ **Error Handling**: Robust error handling and validation

## Project Structure

```
asistente_rag/
├── src/
│   ├── __init__.py
│   ├── main.py                    # Entry point
│   ├── indexer.py                 # PDF indexing logic
│   ├── embedding/
│   │   ├── embedding_model.py      # Model loading
│   │   └── vector_store.py         # ChromaDB wrapper
│   ├── processors/
│   │   └── leer_pdf.py             # PDF text extraction
│   └── utils/
│       ├── logger.py               # Logging configuration
│       └── file_utils.py           # File utilities
├── data/
│   └── pdf_prueba/                 # Test PDF folder
├── chroma_db/                      # Vector store (created on first run)
├── logs/                           # Application logs
├── config.yaml                     # Configuration file
├── requirements.txt                # Python dependencies
└── IMPROVEMENTS.md                 # Code quality improvements log
```

## Installation

1. **Clone or download the project**

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   source venv/bin/activate  # On Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

Edit `config.yaml` to customize:

```yaml
indexacion:
  chunk_size: 500              # Characters per chunk
  chunk_overlap: 50            # Overlap between chunks
  embedding_model: "sentence-transformers/all-MiniLM-L6-v2"

busqueda:
  top_k: 3                     # Number of results to return

rutas:
  chroma_db: "./chroma_db"     # Vector store location
  models: "./models"
  logs: "./logs"
```

## Usage

### Index PDFs

```bash
python src/main.py --index data/pdf_prueba
```

**Output:**
- Documents are indexed and stored in ChromaDB
- Logs are saved to `logs/app_*.log`
- Each chunk receives a unique ID with source metadata

### Search Documents

**Single Query:**
```bash
python src/main.py --query "your search query"
```

**Interactive Mode (Recommended):**
```bash
python src/main.py --interactive
```

Allows multiple queries without reloading the model:
```
Query: first question
[results displayed]

Query: second question
[results displayed]

Query: exit
Goodbye!
```

**Features:**
- Semantic similarity search
- Ranked results with relevance scores
- Source attribution and metadata
- Fast response times (~100-500ms)

## Key Improvements (v2.0)

### Code Quality Enhancements
- ✅ **English Naming**: All variables, functions, and methods now use English names
- ✅ **Type Hints**: Complete type annotations throughout
- ✅ **Logging**: Structured logging with file and console handlers
- ✅ **Error Handling**: Comprehensive try-except blocks with proper error messages
- ✅ **Documentation**: Detailed docstrings for all functions
- ✅ **Configuration**: Proper path handling for configuration files
- ✅ **Design Patterns**: Improved dependency injection and separation of concerns

See [IMPROVEMENTS.md](IMPROVEMENTS.md) for detailed changes.

## Logging

Application logs are saved to `logs/` directory with timestamps:

```
logs/
├── app_20250601_235945.log
└── app_20250601_235950.log
```

View logs with:
```bash
cat logs/app_*.log
```

## API Reference

### Main Functions

#### `index_pdfs(folder_path, vector_store, config) -> int`
Process all PDFs in a folder and index them.

**Parameters:**
- `folder_path` (str): Path to folder containing PDFs
- `vector_store` (VectorStore): Vector store instance
- `config` (dict): Configuration dictionary

**Returns:**
- Total number of chunks created

---

#### `search(query, top_k=3) -> dict`
Search for similar documents.

**Parameters:**
- `query` (str): Search query
- `top_k` (int): Number of results

**Returns:**
- Dictionary with matching documents and metadata

---

## Dependencies

- **PyMuPDF** - PDF text extraction
- **Sentence-Transformers** - Embedding models
- **ChromaDB** - Vector database
- **LangChain** - Text splitting
- **PyYAML** - Configuration management

See `requirements.txt` for complete list.

## Troubleshooting

### "No module named 'langchain_text_splitters'"
```bash
pip install --upgrade langchain-text-splitters
```

### "ChromaDB initialization failed"
- Check that `chroma_db` directory path exists or is writable
- Ensure permissions are correct

### "No PDFs found in folder"
- Verify folder path is correct
- Check PDF files have `.pdf` extension (case-insensitive)
- Ensure files are readable

## Performance Tips

- **Chunk Size**: Smaller chunks (256-512) for better precision, larger chunks (1024+) for better context
- **Chunk Overlap**: 50-100 characters recommended to maintain context between chunks
- **Model**: Use `all-MiniLM-L6-v2` for speed, `all-mpnet-base-v2` for better accuracy
- **Top-K**: Start with 3-5 results, adjust based on use case

## Future Enhancements

- [ ] Query functionality with LLM response generation
- [ ] Web UI for document search
- [ ] Batch indexing API
- [ ] Multi-language support
- [ ] Query result ranking and filtering
- [ ] Document metadata extraction

## License

MIT

## Support

For issues or questions, check the logs in `logs/` directory for detailed error information.
