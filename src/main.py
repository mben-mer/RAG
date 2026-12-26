from pathlib import Path
import json

data = {}
with open("dataset_docs_public.json", 'r') as f:
    data = json.load(f)

count = {}
i = 0
for source in data["rag_questions"]:
    if i == 4:
        break
    path = source["sources"][0]["file_path"]
    print(path)
    print()
    print(source["sources"][0]["first_character_index"])
    print(source["sources"][0]["last_character_index"])
    text = ""
    with open(path, 'r') as f:
        text = f.read()
    print(len(text))
    print(repr(text[source["sources"][0]["first_character_index"] - 5: source["sources"][0]["first_character_index"]]))
    print(repr(text[source["sources"][0]["first_character_index"]: source["sources"][0]["first_character_index"] + 5]))
    i += 1

if __name__ == "__main__":
    print("we")



