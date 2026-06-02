# Search Implementation Guide

## Overview

The improved search functionality provides semantic search with intelligent result formatting and ranking. It uses the existing `VectorStore` (ChromaDB) for semantic similarity matching.

## Architecture

```
SearchHandler
├── search(query, top_k)                 # Perform semantic search
├── _format_results(raw_results)         # Convert to SearchResult objects
├── format_context(results)              # Format for display
└── get_summary(results)                 # Get statistics

SearchResult
├── rank                                 # Result position
├── source                               # Document source file
├── content                              # Chunk content
├── relevance_score                      # 0.0-1.0 similarity score
└── page                                 # Page number (if available)
```

## How It Works

### 1. **Semantic Search**
```python
# ChromaDB calculates embeddings for query
# Compares with stored document embeddings
# Returns top_k most similar chunks
# Scores range from 0 (no similarity) to 1 (perfect match)
```

### 2. **Result Formatting**
```python
# Raw ChromaDB results → SearchResult objects
# Converts distances to relevance scores (1 - distance)
# Extracts and organizes metadata
# Ranks by relevance automatically
```

### 3. **Context Creation**
```python
# Combines results into cohesive context
# Includes source attribution and relevance scores
# Can exclude metadata for LLM input
```

## Usage Examples

### Example 1: Simple Query (Command Line)

```bash
# Index first
python src/main.py --index data/pdf_prueba

# Then search
python src/main.py --query "¿Qué es la ciberseguridad?"
```

**Output:**
```
============================================================
SEARCH RESULTS FOR: '¿Qué es la ciberseguridad?'
============================================================
Found 3 results
Average relevance: 87.50%

============================================================
[Result 1] Source: documento.pdf
Relevance: 95.32%
============================================================
Ciberseguridad es la práctica de proteger sistemas de 
computadoras e información digital contra ataques maliciosos...

---

[Result 2] Source: documento.pdf
Relevance: 82.15%
============================================================
Las amenazas cibernéticas incluyen malware, phishing, 
ransomware y otros tipos de ataques...

============================================================
```

### Example 2: Interactive Mode

```bash
python src/main.py --interactive
```

**Interactive Session:**
```
============================================================
INTERACTIVE SEARCH MODE
============================================================
Type your queries below. Press 'exit' or 'quit' to exit.

Query: definición de ciberseguridad
[Results displayed...]

Query: tipos de ataques
[Results displayed...]

Query: exit
Goodbye!
```

### Example 3: Programmatic Usage (Python)

```python
from embedding.embedding_model import load_embedding_model
from embedding.vector_store import VectorStore
from llm.search_handler import SearchHandler, search_and_display
import yaml

# Load configuration
with open('config.yaml') as f:
    config = yaml.safe_load(f)

# Initialize components
model = load_embedding_model(config['indexacion']['embedding_model'])
vector_store = VectorStore(
    config['rutas']['chroma_db'],
    model,
    config['indexacion']['embedding_model']
)

# Create search handler
search_handler = SearchHandler(vector_store, config)

# Perform search
results = search_handler.search("mi pregunta aquí", top_k=5)

# Display results
for result in results:
    print(result)

# Get summary
summary = search_handler.get_summary(results)
print(f"Best match: {summary['best_match']} ({summary['best_match_score']:.2%})")

# Format for LLM input
context = search_handler.format_context(results, include_metadata=False)
print(context)
```

### Example 4: Advanced Usage

```python
# Search with custom top_k
results = search_handler.search("query", top_k=10)

# Get context for LLM (without metadata)
context = search_handler.format_context(results, include_metadata=False)

# Build a complete response
response = {
    'query': 'mi pregunta',
    'context': context,
    'sources': [r.source for r in results],
    'confidence': search_handler.get_summary(results)['average_relevance']
}
```

## Key Components Explained

### SearchResult Class
```python
@dataclass
class SearchResult:
    rank: int                       # Position 1, 2, 3...
    source: str                     # e.g., "documento.pdf"
    content: str                    # Chunk text
    relevance_score: float          # 0.0 to 1.0
    page: Optional[int]             # Page number if tracked
```

### SearchHandler.search()
```python
def search(query: str, top_k: Optional[int] = None) -> List[SearchResult]:
    """
    Args:
        query: Search query string
        top_k: Number of results (default from config)
    
    Returns:
        List of SearchResult objects sorted by relevance
    
    Raises:
        ValueError: If query is empty
        Exception: If search fails
    """
```

### SearchHandler.get_summary()
```python
{
    'total_results': 3,                          # Total results found
    'average_relevance': 0.875,                 # Average score
    'sources': ['doc1.pdf', 'doc2.pdf'],        # Unique sources
    'best_match': 'doc1.pdf',                   # Top result source
    'best_match_score': 0.9532                  # Top result score
}
```

## Configuration

Edit `config.yaml`:

```yaml
busqueda:
  top_k: 3                          # Default number of results
```

## Search Quality Tips

### 1. **Query Clarity**
```
❌ Bad:  "cosa sobre seguridad"
✅ Good: "¿Qué es la ciberseguridad y sus tipos?"
```

### 2. **Relevance Threshold**
- Score > 80%: Highly relevant
- Score 60-80%: Moderately relevant
- Score < 60%: Low relevance (consider increasing top_k)

### 3. **Tuning**
```python
# Get more results if quality is low
results = search_handler.search(query, top_k=10)

# Filter by relevance
good_results = [r for r in results if r.relevance_score > 0.7]
```

## Error Handling

```python
try:
    results = search_and_display(query, search_handler)
    if not results['success']:
        print(f"Error: {results['error']}")
    else:
        print(results['context'])
except Exception as e:
    logger.error(f"Search failed: {e}")
```

## Performance Considerations

- **Search Speed**: ~100-500ms per query (depends on index size)
- **Memory**: Embeddings cached in memory for fast access
- **Scalability**: Works with indexes up to millions of chunks

## Next Steps

Once search works well:
1. Implement LLM module (Phase 2)
2. Use search context for response generation
3. Add re-ranking or filtering
4. Implement caching for frequent queries

## Testing Your Implementation

```bash
# 1. Index documents
python src/main.py --index data/pdf_prueba

# 2. Check logs
type logs/app_*.log

# 3. Test single query
python src/main.py --query "test query"

# 4. Test interactive mode
python src/main.py --interactive

# 5. Check search logs
grep "SearchHandler" logs/app_*.log
```

## Troubleshooting

**Q: "No results found"**
- A: Documents may not be indexed. Run `--index` first.

**Q: Low relevance scores (< 50%)**
- A: Query may be too specific or documents don't match well. Try different queries.

**Q: Slow search**
- A: Normal. Semantic search requires embedding calculations. Typical: 100-500ms.

**Q: UnicodeError in interactive mode**
- A: Already fixed in logger. If persists, ensure UTF-8 encoding in terminal.
