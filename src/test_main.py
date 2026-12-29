from src.chunking import Chunking
from pathlib import Path
from src.validation import chunks, valid_minimal_source


def index(data: list[str], chunk_size, chunking: Chunking):
    for i, name in enumerate(data):
        try:
            text = Path(name).read_text(encoding="utf-8")
        except OSError as e:
            print(f"Cannot be read : {e}")
            continue
        if not text.strip():
            print(f"Warning: the file '{name}' must contain at least one word")
            continue
        chunking.create_list_chunks(name, text, chunk_size)


if __name__ == "__main__":
    data = chunks("mini_corpus")
    chunking = Chunking()
    index(data, 200, chunking)
    for i, chunk in enumerate(chunking.chunks):
        valid_minimal_source(chunk)
