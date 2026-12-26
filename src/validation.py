from pydantic import BaseModel, DirectoryPath, ValidationError
import sys
from pathlib import Path


class DirectoryModel(BaseModel):
    d: DirectoryPath


def valided_directory_path(name_directory: str) -> None:
    try:
        DirectoryModel(d=name_directory)
    except ValidationError as e:
        print(f"Error: {e.errors()[0]['msg']} '{e.errors()[0]['input']}'")
        sys.exit(1)


def add_files(name_directory: str) -> list[str]:
    list_files = []
    p = Path(name_directory)
    list_files.extend(list(p.rglob('*.md')))
    list_files.extend(list(p.rglob('*.txt')))
    list_files.extend(list(p.rglob('*.py')))
    return list_files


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
