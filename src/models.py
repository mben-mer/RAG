from pydantic import BaseModel,  DirectoryPath


class DirectoryModel(BaseModel):
    d: DirectoryPath


class MinimalSource(BaseModel):
    file_path: str
    first_character_index: int
    last_character_index: int
    titles: list[str] = []
    words_text: list[str] = []
