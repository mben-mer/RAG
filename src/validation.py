from pydantic import ValidationError
import sys
from pathlib import Path
from src.models import MinimalSource, DirectoryModel


def valided_directory_path(name_directory: str) -> None:
    try:
        DirectoryModel(d=name_directory)
    except ValidationError as e:
        print(f"Error: {e.errors()[0]['msg']} '{e.errors()[0]['input']}'")
        sys.exit(1)


def add_files(name_directory: str) -> list[str]:
    PATH_DIRECTORY = Path(name_directory)
    EXTENSIONS = {'.md', '.py', '.txt'}
    files = sorted(
            str(p) for p in PATH_DIRECTORY.rglob("*")
            if p.is_file() and not str(p).endswith('__init__.py')
            and p.suffix in EXTENSIONS
        )
    return files


def valided_files(files: list[str]) -> None:
    if len(files) == 0:
        print("Error: missing files with suffix (.py, .txt, .md)",
              file=sys.stderr)
        sys.exit(1)


def chunks(name):
    valided_directory_path(name)
    data = add_files(name)
    valided_files(data)
    return data


def valid_minimal_source(minimal_source):
    try:
        MinimalSource(**minimal_source)
    except ValidationError as e:
        print(f"Error: {e.errors()[0]['type']} \n"
              f"{e.errors()[0]['msg']}: {e.errors()[0]['loc']} \n"
              f"Input: {e.errors()[0]['input']}")
        sys.exit(1)
