import sys
from pathlib import Path

from dotenv import load_dotenv

from rag import ingest_csv, ingest_pdf

load_dotenv()


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python ingest.py <file> [file ...]")
        sys.exit(1)

    for arg in sys.argv[1:]:
        path = Path(arg)
        if not path.exists():
            print(f"File not found: {path}")
            continue

        suffix = path.suffix.lower()
        if suffix == ".pdf":
            print(f"Ingesting PDF {path} ...", end=" ", flush=True)
            n = ingest_pdf(str(path))
            print(f"{n} chunks stored.")
        elif suffix == ".csv":
            print(f"Ingesting CSV {path} ...", end=" ", flush=True)
            n = ingest_csv(str(path))
            print(f"{n} rows stored.")
        else:
            print(f"Skipping unsupported file type: {path}")


if __name__ == "__main__":
    main()
