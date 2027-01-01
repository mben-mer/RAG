import ast
from io import StringIO
import re


class Chunking():
    def __init__(self):
        self.chunks = []

    @staticmethod
    def split_section(texte: str):
        start, pos = 0, 0
        content, in_block = False, False
        lines = texte.splitlines(keepends=True)
        result, titles = [], []
        for line in lines:
            is_title = line.startswith(('# ', '## ', '### ')) and not in_block
            if is_title:
                if content:
                    result.append((start, pos, titles))
                    titles = []
                    start = pos
                titles.append(line.strip('#').strip())
                content = False
            if line.strip().startswith('```'):
                in_block = not in_block
            if not is_title and line.strip():
                content = True
            pos += len(line)

        if start != pos:
            result.append((start, pos, titles))
        return result

    @staticmethod
    def utils_split_py(node, lines) -> int:
        nb_line = node.lineno
        decorator_list = getattr(node, "decorator_list", [])
        if decorator_list:
            nb_line = min(decorator_list, key=lambda x: x.lineno).lineno
        nb_line -= 1
        tmp = nb_line - 1
        while tmp >= 0 and lines[tmp].strip().startswith('#'):
            tmp -= 1
        nb_line = tmp + 1
        return nb_line

    def add_sub_nodes_class(self, list_line, lines, start, end):
        j = 0
        result = []
        pos = 0
        for i, line in enumerate(lines):
            if pos == end:
                break
            if j + 1 < len(list_line) and i == list_line[j + 1][0]:
                if start != pos:
                    result.append((start, pos, list_line[j][1]))
                start = pos
                j += 1
            pos += len(line)
        if start != pos:
            result.append((start, pos, list_line[j][1] if list_line else []))
        return result

    def split_class(self, block, text):
        start, end, line, node = block
        node = node[0]
        lines = StringIO(text).readlines()
        list_line = [(line, [node.name])]
        for n in node.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nb_line = self.utils_split_py(n, lines)
                if not list_line:
                    list_line.append((0, [node.name, n.name]))
                elif list_line[-1][0] != nb_line:
                    list_line.append((nb_line, [node.name, n.name]))
        return self.add_sub_nodes_class(list_line, lines, start, end)

    def add_nodes_py(self, list_line, lines) -> list | int:
        start, pos, j = 0, 0, 0
        result = []
        for i, line in enumerate(lines):
            if j + 1 < len(list_line) and i == list_line[j + 1][0]:
                if start != pos:
                    result.append((start, pos, list_line[j][0],
                                   list_line[j][1]))
                start = pos
                j += 1
            pos += len(line)
        line_start = list_line[j][0] if list_line else 0
        node = list_line[j][1] if list_line else []
        if start != pos:
            result.append((start, pos, line_start, node))
        return result

    def split_section_py(self, texte: str):
        try:
            res = ast.parse(texte)
        except SyntaxError as e:
            print(f"Syntax error on line {e.lineno} : {e.msg}")
            return 1
        list_line = []
        lines = StringIO(texte).readlines()
        for node in res.body:
            nb_line = self.utils_split_py(node, lines)
            if not list_line:
                list_line.append((0, [node]))
            elif list_line[-1][0] != nb_line:
                list_line.append((nb_line, [node]))
        return self.add_nodes_py(list_line, lines)

    def find_split(self, text: str, size, start):
        half_size = size // 2
        empty_line = text.rfind("\n\n", start + (half_size), start + size)
        new_line = text.rfind("\n", start + (half_size), start + size)
        if empty_line != -1:
            return empty_line + 2
        elif new_line != -1:
            return new_line + 1
        return start + size

    @staticmethod
    def transform_titles(titles: list[str]):
        if not titles:
            return []
        result = []
        for title in titles:
            words_title = re.findall(r"[A-Za-z0-9]+", title)
            if words_title:
                for word in words_title:
                    result.append(word.lower())
        return result

    @staticmethod
    def tranform_text(text):
        words = re.findall(r"[A-Za-z0-9]+", text)
        if not words:
            return []
        return [word.lower() for word in words]

    def add_chunks(self, name, start, end, titles, words):
        self.chunks.append({"file_path": name,
                            "first_character_index": start,
                            "last_character_index": end,
                            "titles": titles, "words_text": words})

    def sub_segmentation(self, name, text: str, chunk_size, block):
        start, end, titles = block
        titles = self.transform_titles(titles)
        while start < end:
            if end - start <= chunk_size:
                words = self.tranform_text(text[start:end])
                self.add_chunks(name, start, end, titles, words)
                break
            value = self.find_split(text, chunk_size, start)
            words = self.tranform_text(text[start:value])
            self.add_chunks(name, start, value, titles, words)
            start = value

    def create_list_chunks(self, name: str, text: str,
                           chunk_size: int) -> None:
        if name.endswith('.md'):
            section = self.split_section(text)
            for sec in section:
                self.sub_segmentation(name, text, chunk_size, sec)
        elif name.endswith(".py"):
            value = self.split_section_py(text)
            if value == 1:
                print(f"Warning: files '{name}' are skipped.")
                return
            for block in value:
                start, end, _, nodes = block
                names = [n.name for n in nodes if hasattr(n, "name")]
                is_class = bool(nodes) and isinstance(nodes[0], ast.ClassDef)
                if is_class and end - start > chunk_size:
                    for part in self.split_class(block, text):
                        self.sub_segmentation(name, text, chunk_size, part)
                else:
                    self.sub_segmentation(
                        name, text, chunk_size, (start, end, names)
                    )
        else:
            self.sub_segmentation(name, text, chunk_size, (0, len(text), []))
