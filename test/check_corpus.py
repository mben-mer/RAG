"""Check the chunking rules on the whole corpus."""

from pathlib import Path

from src.chunking import Chunking
from src.test_main import index
LIMIT = 2000
ROOT = Path("data/raw")
EXTENSIONS = {".md", ".txt", ".py"}


def main() -> None:
    files = sorted(
        str(p) for p in ROOT.rglob("*")
        if p.is_file() and not str(p).endswith('__init__.py') and p.suffix in EXTENSIONS
    )

    chunker = Chunking()
    index(LIMIT)

    by_file: dict[str, list[dict]] = {}
    for chunk in chunker.chunks:
        by_file.setdefault(chunk["file_path"], []).append(chunk)

    for name in files:
        text = Path(name).read_text(encoding="utf-8")
        chunks = by_file.get(name, [])
        if not chunks:
            if text:
                print("no chunk:", name)
            continue
        assert chunks[0]["first_character_index"] == 0, name
        assert chunks[-1]["last_character_index"] == len(text), name
        previous = 0
        for chunk in chunks:
            size = chunk["last_character_index"] - chunk["first_character_index"]
            assert 0 < size <= LIMIT, name
            assert chunk["first_character_index"] == previous, name
            previous = chunk["last_character_index"]

    print(f"{len(files)} files, {len(chunker.chunks)} chunks: OK")


if __name__ == "__main__":
    main()
