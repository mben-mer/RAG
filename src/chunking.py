from src.validation import chunks
import ast
from io import StringIO


class Chunking():
    def __init__(self, data, size_chunk: int):
        self.data = data
        self.chunks = []
        self.size_chunk = size_chunk

    @staticmethod
    def split_section(texte: str):
        start = 0
        pos = 0
        content = False
        in_block = False
        lines = texte.splitlines(keepends=True)
        result = []
        titles = []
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

    def split_class(self, node, text):
        start, end, line, name = node
        lines = StringIO(text).readlines()
        list_line = [(line, [name])]
        for n in name.body:
            if isinstance(n, ast.FunctionDef):
                nb_line = self.utils_split_py(n, lines)
                if not list_line:
                    list_line.append((0, [name, n]))
                elif list_line[-1][0] != nb_line:
                    list_line.append((nb_line, [name, n]))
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
            result.append((start, pos, list_line[j][1] if list_line else None))
        return result

    def split_section_py(self, texte: str):
        res = ast.parse(texte)
        list_line = []
        lines = StringIO(texte).readlines()
        for node in res.body:
            nb_line = self.utils_split_py(node, lines)
            if not list_line:
                list_line.append((0, node))
            elif list_line[-1][0] != nb_line:
                list_line.append((nb_line, node))
        start = 0
        pos = 0
        j = 0
        result = []
        for i, line in enumerate(lines):
            if j + 1 < len(list_line) and i == list_line[j + 1][0]:
                if start != pos:
                    result.append((start, pos, list_line[j][0], list_line[j][1]))
                start = pos
                j += 1
            pos += len(line)
        if start != pos:
            result.append((start, pos, list_line[j][0] if list_line else 0, list_line[j][1] if list_line else None))
        return result

    def read_file(self):
        for i, data in enumerate(self.data):
            data = str(data)
            text = ""
            try:
                with open(data, 'r') as f:
                    text = f.read()
            except (FileNotFoundError, PermissionError) as e:
                print(e)
                continue
            nodes = self.split_section_py(text)
            for node in nodes:
                start, end, line, name = node
                if isinstance(name, ast.ClassDef):
                    self.split_class(node, text)


if __name__ == "__main__":
    data = chunks("file")
    chunking = Chunking(data, 2000)
    chunking.read_file()
