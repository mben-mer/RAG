from src.validation import chunks
import ast
from io import StringIO


class Chunking():
    def __init__(self):
        self.chunks = []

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

    def split_section_py(self, texte: str):
        res = ast.parse(texte)
        list_line = []
        lines = StringIO(texte).readlines()
        for node in res.body:
            nb_line = self.utils_split_py(node, lines)
            if not list_line:
                list_line.append((0, [node]))
            elif list_line[-1][0] != nb_line:
                list_line.append((nb_line, [node]))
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
        line_start = list_line[j][0] if list_line else 0
        node = list_line[j][1] if list_line else []
        if start != pos:
            result.append((start, pos, line_start, node))
        return result

    def sub_segmentation(self, name, texte: str, chunk_size, block):
        start, end, title = block
        half_chunk = chunk_size // 2
        while start < end:
            if end - start <= chunk_size:
                self.chunks.append({"name": name, "start": start, "end": end, "title": title})
                break
            if texte.rfind("\n\n", start + (half_chunk), start + chunk_size) != -1:
                value = texte.rfind("\n\n", start + (half_chunk), start + chunk_size) + 2
            elif texte.rfind("\n", start + (half_chunk), start + chunk_size) != -1:
                value = texte.rfind("\n", start + (half_chunk), start + chunk_size) + 1
            else:
                value = start + chunk_size
            self.chunks.append({"name": name, "start": start, "end": value, "title": title})
            start = value

    def split_py(self, texte):
        nodes = self.split_section_py(texte)
        for node in nodes:
            start, end, line, name = node
            if isinstance(name, ast.ClassDef):
                print(self.split_class(node, texte))
                return self.split_class(node, texte)


def beta_chunking(chunking: Chunking, data, chunk_size):
    for i, d in enumerate(data):
        d = str(d)
        text = ""
        with open(d, 'r') as f:
            text = f.read()
        if d.endswith('.md'):
            section = chunking.split_section(text)
            for sec in section:
                chunking.sub_segmentation(d, text, chunk_size, sec)
        elif d.endswith(".py"):
            for block in chunking.split_section_py(text):
                start, end, _, nodes = block
                names = [n.name for n in nodes if hasattr(n, "name")]
                is_class = bool(nodes) and isinstance(nodes[0], ast.ClassDef)
                if is_class and end - start > chunk_size:
                    for part in chunking.split_class(block, text):
                        chunking.sub_segmentation(d, text, chunk_size, part)
                else:
                    chunking.sub_segmentation(
                        d, text, chunk_size, (start, end, names)
                    )
        else:
            chunking.sub_segmentation(d, text, chunk_size, (0, len(text), []))


if __name__ == "__main__":
    data = chunks("mini_corpus")
    print(data)
    chunking = Chunking()
    beta_chunking(chunking, data, 200)
    print(chunking.chunks)