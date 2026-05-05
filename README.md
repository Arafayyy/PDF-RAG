# PDF RAG

Ask questions about PDF documents using semantic search + Claude.

## How it works

```
PDF → extract text → chunk → embed (local MiniLM) → ChromaDB

Question → embed → similarity search → top 5 chunks → Claude → answer
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install chromadb pypdf python-dotenv anthropic
```

Copy `.env.example` to `.env` and add your Anthropic API key:

```bash
cp .env.example .env
# edit .env: ANTHROPIC_API_KEY=sk-ant-...
```

## Usage

**1. Ingest PDFs**

```bash
python ingest.py data/Understanding_Climate_Change.pdf
# or multiple:
python ingest.py doc1.pdf doc2.pdf doc3.pdf
```

**2. Query**

```bash
python query.py "What causes climate change?"
python query.py "What are the effects of global warming?"
```

## Project structure

```
pdf-rag/
├── rag.py        # core: extract, chunk, embed, retrieve
├── ingest.py     # CLI: ingest PDFs into ChromaDB
├── query.py      # CLI: query with Claude
├── chroma_db/    # persisted vector store (auto-created)
├── data/         # put PDFs here
└── .env          # ANTHROPIC_API_KEY
```

## Configuration

All constants in [rag.py](rag.py):

| Variable | Default | Description |
|----------|---------|-------------|
| `CHUNK_SIZE` | `1000` | Characters per chunk |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `TOP_K` | `5` | Chunks retrieved per query |
| `DB_PATH` | `./chroma_db` | Vector store location |

## Inspect the database

```bash
# quick peek via Python
python - <<'EOF'
from rag import _get_collection
col = _get_collection()
print("Total chunks:", col.count())
print(col.peek(3))
EOF

# or open chroma_db/chroma.sqlite3 with DB Browser for SQLite
```

## Notes

- Embeddings use `all-MiniLM-L6-v2` locally — no extra API key needed
- Re-ingesting same PDF is safe (uses upsert)
- Claude answers only from retrieved context — no hallucination outside docs
- System prompt uses prompt caching to reduce token costs on repeated queries
