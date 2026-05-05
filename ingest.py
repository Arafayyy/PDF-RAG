import sys
from pathlib import Path

from dotenv import load_dotenv

from rag import ingest_pdf

load_dotenv()


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python ingest.py <pdf> [pdf ...]")
        sys.exit(1)

    for arg in sys.argv[1:]:
        path = Path(arg)
        if not path.exists():
            print(f"File not found: {path}")
            continue
        if path.suffix.lower() != ".pdf":
            print(f"Skipping non-PDF: {path}")
            continue

        print(f"Ingesting {path} ...", end=" ", flush=True)
        n = ingest_pdf(str(path))
        print(f"{n} chunks stored.")


if __name__ == "__main__":
    main()
