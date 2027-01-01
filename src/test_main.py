from src.chunking import Chunking
from pathlib import Path
from src.validation import chunks, valid_chunk_model
from src.indexing import Indexing


def create_chunks(data: str, chunking: Chunking, chunk_size: int) -> None:
    for i, name in enumerate(data):
        try:
            text = Path(name).read_text(encoding="utf-8")
        except OSError as e:
            print(f"Cannot be read : {e}")
            continue
        if not text.strip():
            print(f"Warning: the file '{name}' number '{i}' must contain at least one word")
            continue
        chunking.create_list_chunks(name, text, chunk_size)


def index(chunk_size):
    data = chunks("mini_corpus")
    chunking = Chunking()
    create_chunks(data, chunking, chunk_size)
    indexing = Indexing(chunking.chunks)
    for chunk in chunking.chunks:
        valid_chunk_model(chunk)
    indexing.tokenisation()
    indexing.create_indexation()


if __name__ == "__main__":
    index(2000)
