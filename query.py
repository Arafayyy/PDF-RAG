import sys

import anthropic
from dotenv import load_dotenv

from rag import retrieve

load_dotenv()

MODEL = "claude-opus-4-7"
SYSTEM_PROMPT = """\
You are a helpful assistant that answers questions using the provided document context.
Answer only from the context. If the context lacks sufficient information, say so clearly.\
"""


def query(question: str) -> None:
    chunks = retrieve(question)
    if not chunks:
        print("No relevant documents found. Have you ingested any PDFs?")
        return

    context = "\n\n---\n\n".join(
        f"[Source: {c['source']}]\n{c['text']}" for c in chunks
    )

    client = anthropic.Anthropic()

    print(f"Q: {question}\n")
    with client.messages.stream(
        model=MODEL,
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion: {question}",
            }
        ],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
    print()


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python query.py <question>")
        sys.exit(1)

    query(" ".join(sys.argv[1:]))


if __name__ == "__main__":
    main()
