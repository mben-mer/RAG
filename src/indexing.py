import os
import json
import sys


class Indexing():
    def __init__(self, chunks):
        self.chunks = chunks
        self.words = {}
        self.len_chunks = []

    @staticmethod
    def create_directory():
        os.makedirs("data/processed", exist_ok=True)

    def create_indexation(self):
        self.create_directory()
        keys = {'file_path', 'first_character_index', 'last_character_index'}
        chunks = [{k: v for k, v in x.items() if k in keys}
                  for x in self.chunks]
        try:
            with open("data/processed/index.json", "w", encoding="utf-8") as f:
                json.dump({"chunks": chunks, "words": self.words,
                           "len_chunks": self.len_chunks},
                          f, ensure_ascii=False, indent=2)
        except OSError as e:
            print(f"Error: cannot write 'data/processed/index.json' : {e}",
                  file=sys.stderr)
            sys.exit(1)
        except (TypeError, ValueError) as e:
            print(f"Error: data is not JSON serializable : {e}",
                  file=sys.stderr)
            sys.exit(1)

    def tokenisation(self):
        for i, chunks in enumerate(self.chunks):
            number_words = dict()
            for word in chunks['words_text']:
                number_words[word] = number_words.get(word, 0) + 1
                chunks_word = self.words.setdefault(word, {})
                chunks_word[i] = number_words[word]
            self.len_chunks.append(len(chunks['words_text']) +
                                   len(chunks['titles']))

            for title in chunks['titles']:
                number_words[title] = number_words.get(title, 0) + 1
                chunks_word = self.words.setdefault(title, {})
                chunks_word[i] = number_words[title]