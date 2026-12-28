"""Check the chunking rules on the whole corpus."""

from pathlib import Path

from src.chunking import Chunking, index

LIMIT = 2000
ROOT = Path("data/raw")
EXTENSIONS = {".md", ".txt", ".py"}


def main() -> None:
    files = sorted(
        str(p) for p in ROOT.rglob("*")
        if p.is_file() and not str(p).endswith('__init__.py') and p.suffix in EXTENSIONS
    )

    chunker = Chunking()
    index(files, LIMIT, chunker)

    by_file: dict[str, list[dict]] = {}
    for chunk in chunker.chunks:
        by_file.setdefault(chunk["name"], []).append(chunk)

    for name in files:
        text = Path(name).read_text(encoding="utf-8")
        chunks = by_file.get(name, [])
        if not chunks:
            if text:
                print("no chunk:", name)
            continue
        assert chunks[0]["start"] == 0, name
        assert chunks[-1]["end"] == len(text), name
        previous = 0
        for chunk in chunks:
            size = chunk["end"] - chunk["start"]
            assert 0 < size <= LIMIT, name
            assert chunk["start"] == previous, name
            previous = chunk["end"]

    print(f"{len(files)} files, {len(chunker.chunks)} chunks: OK")


if __name__ == "__main__":
    main()
