from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from pypdf import PdfReader

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K = 5
DB_PATH = "./chroma_db"
COLLECTION_NAME = "pdf_docs"

_embedding_fn = DefaultEmbeddingFunction()


def _get_collection() -> chromadb.Collection:
    client = chromadb.PersistentClient(path=DB_PATH)
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=_embedding_fn,
    )


def extract_text(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def chunk_text(text: str) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        chunk = text[start : start + CHUNK_SIZE].strip()
        if chunk:
            chunks.append(chunk)
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


def ingest_pdf(pdf_path: str) -> int:
    text = extract_text(pdf_path)
    chunks = chunk_text(text)
    if not chunks:
        return 0

    collection = _get_collection()
    doc_id = Path(pdf_path).stem
    ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
    metadatas = [{"source": str(pdf_path), "chunk": i} for i in range(len(chunks))]

    collection.upsert(documents=chunks, ids=ids, metadatas=metadatas)
    return len(chunks)


def ingest_csv(csv_path: str) -> int:
    from langchain_community.document_loaders import CSVLoader

    loader = CSVLoader(file_path=csv_path)
    docs = loader.load()
    if not docs:
        return 0

    collection = _get_collection()
    doc_id = Path(csv_path).stem
    texts = [doc.page_content for doc in docs]
    ids = [f"{doc_id}_row{i}" for i in range(len(docs))]
    metadatas = [{"source": str(csv_path), "row": i} for i in range(len(docs))]

    collection.upsert(documents=texts, ids=ids, metadatas=metadatas)
    return len(docs)


def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    collection = _get_collection()
    results = collection.query(query_texts=[query], n_results=top_k)
    return [
        {"text": doc, "source": meta["source"]}
        for doc, meta in zip(results["documents"][0], results["metadatas"][0])
    ]
