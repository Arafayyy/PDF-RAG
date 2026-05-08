# PDF + CSV RAG

Ask questions about PDF documents and CSV data using semantic search + Claude.

## How it works

```
PDF → extract text → chunk → embed (local MiniLM) → ChromaDB
CSV → one row per document → embed (local MiniLM) → ChromaDB

Question → embed → similarity search → top 5 results → Claude → answer
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install chromadb pypdf python-dotenv anthropic langchain langchain-community
```

Copy `.env.example` to `.env` and add your Anthropic API key:

```bash
cp .env.example .env
# edit .env: ANTHROPIC_API_KEY=sk-ant-...
```

## Usage

**1. Ingest PDFs and/or CSVs**

```bash
python ingest.py data/Understanding_Climate_Change.pdf
python ingest.py data/customers-100.csv
# or mix both:
python ingest.py data/customers-100.csv data/Understanding_Climate_Change.pdf
```

**2. Query**

```bash
python query.py "What causes climate change?"
python query.py "Find customer Sheryl Baxter"
python query.py "What companies are in Dominican Republic?"
```

## Project structure

```
pdf-rag/
├── rag.py        # core: extract, chunk, embed, retrieve
├── ingest.py     # CLI: ingest PDFs and CSVs into ChromaDB
├── query.py      # CLI: query with Claude
├── chroma_db/    # persisted vector store (auto-created)
├── data/
│   ├── Understanding_Climate_Change.pdf
│   └── customers-100.csv
└── .env          # ANTHROPIC_API_KEY
```

## How CSV vs PDF are stored

| Source | Storage | Chunking |
|--------|---------|----------|
| PDF | One chunk per ~1000 chars | Yes — text is one big blob |
| CSV | One document per row | No — each row is self-contained |

CSV rows are loaded via LangChain `CSVLoader` — each row becomes a key:value text document:

```
Index: 1
Customer Id: DD37Cf93aecA6Dc
First Name: Sheryl
Last Name: Baxter
...
```

## Configuration

All constants in [rag.py](rag.py):

| Variable | Default | Description |
|----------|---------|-------------|
| `CHUNK_SIZE` | `1000` | Characters per PDF chunk |
| `CHUNK_OVERLAP` | `200` | Overlap between PDF chunks |
| `TOP_K` | `5` | Results retrieved per query |
| `DB_PATH` | `./chroma_db` | Vector store location |

## Inspect the database

```bash
python - <<'EOF'
from rag import _get_collection
col = _get_collection()
print("Total documents:", col.count())
print(col.peek(3))
EOF
```

## Notes

- Embeddings use `all-MiniLM-L6-v2` locally — no extra API key needed
- Re-ingesting same file is safe (uses upsert)
- PDF and CSV data share one ChromaDB collection — queries search across both
- Claude answers only from retrieved context — no hallucination outside docs
- System prompt uses prompt caching to reduce token costs on repeated queries
