from src.chunking import Chunking
import pytest

SECTION_CASES = [
    # 1. Deux titres
    ("# A\ntext a\n## B\ntext b\n",
     [(0, 11, ["A"]), (11, 23, ["B"])]),
    # 2. Texte avant le premier titre
    ("Intro.\n\n# A\ntext\n",
     [(0, 8, []), (8, 17, ["A"])]),
    # 3. '#' dans un bloc de code
    ("# A\n```bash\n# comment\n```\n# B\nx\n",
     [(0, 26, ["A"]), (26, 32, ["B"])]),
    # 4. Bloc de code indenté
    ("# A\n??? code\n\n    ```python\n"
     "    # Configure\n    x = 1\n    ```\n\n# B\ny\n",
     [(0, 63, ["A"]), (63, 69, ["B"])]),
    # 5. Ligne indentée avec '#'
    ("# A\nExample:\n\n    # install vllm\n    pip install vllm\n",
     [(0, 54, ["A"])]),
    # 6. '#' sans espace après
    ("# A\n#include <x>\n#!/bin/bash\n",
     [(0, 29, ["A"])]),
    # 7. Titre seul fusionné avec le suivant
    ("## Installation\n\n### With pip\nRun pip.\n## GPU\nNeeds CUDA.\n",
     [(0, 39, ["Installation", "With pip"]), (39, 58, ["GPU"])]),
    # 8. Aucun titre
    ("Just text.\nMore text.\n",
     [(0, 22, [])]),
    # 9. Fichier vide
    ("",
     []),
    # 10. Pas de '\n' à la fin
    ("# A\ntext\n# B\nend",
     [(0, 9, ["A"]), (9, 16, ["B"])]),
]

@pytest.mark.parametrize("text, expected", SECTION_CASES)
def test_split_section(text: str, expected: list[tuple[int, int]]) -> None:
    chunker = Chunking("name")
    result = chunker.split_section(text)
    assert result == expected

PY_BLOCK_CASES = [
    # 1. Import, classe, fonction
    ("import os\n\nclass A:\n    def m(self):\n        return 1\n\n"
     "def f():\n    pass\n",
     [(0, 11), (11, 55), (55, 73)]),
    # 2. Fonction avec deux décorateurs
    ("x = 1\n\n@staticmethod\n@property\ndef g():\n    return 2\n",
     [(0, 7), (7, 53)]),
    # 3. Commentaire collé au-dessus d'une fonction
    ("x = 1\n\n# explains f\ndef f():\n    pass\n",
     [(0, 7), (7, 38)]),
    # 4. Commentaire séparé de la fonction par une ligne vide
    ("x = 1\n# about x\n\ndef f():\n    pass\n",
     [(0, 17), (17, 35)]),
    # 5. Docstring du module
    ('"""Doc."""\n\nimport os\n',
     [(0, 12), (12, 22)]),
    # 6. Fonction async
    ("import os\n\nasync def f():\n    return 1\n",
     [(0, 11), (11, 39)]),
    # 7. Bloc if __name__
    ("def f():\n    pass\n\nif __name__ == \"__main__\":\n    f()\n",
     [(0, 19), (19, 54)]),
    # 8. Pas de '\n' à la fin
    ("x = 1\ny = 2",
     [(0, 6), (6, 11)]),
    # 9. Fichier vide
    ("",
     []),
    # 10. Uniquement des commentaires
    ("# only a comment\n# another one\n",
     [(0, 31)]),
    # 11. Commentaire en tête de fichier
    ("# header comment\n\nimport os\n\ndef f():\n    pass\n",
     [(0, 29), (29, 47)]),
]

@pytest.mark.parametrize("text, expected", PY_BLOCK_CASES)
def test_split_section_py(text: str, expected: list[tuple[int, int]]) -> None:
    chunker = Chunking("name")
    result = chunker.split_section_py(text)
    assert result == expected

CLASS_CASES = [
    # 1. En-tête et deux méthodes
    ("class A:\n    x = 1\n\n    def f(self):\n        pass\n\n"
     "    def g(self):\n        pass\n",
     [(0, 20, ["A"]), (20, 51, ["A", "f"]), (51, 81, ["A", "g"])]),
    # 2. Classe entre deux autres blocs
    ("import os\n\nclass A:\n    def f(self):\n        pass\n\ny = 2\n",
     [(11, 20, ["A"]), (20, 51, ["A", "f"])]),
    # 3. Classe en premier bloc, après un commentaire
    ("# License\n\nclass A:\n    x = 1\n\n"
     "    def f(self):\n        pass\n",
     [(0, 31, ["A"]), (31, 61, ["A", "f"])]),
    # 4. Aucune méthode
    ("class A:\n    x = 1\n    y = 2\n",
     [(0, 29, ["A"])]),
    # 5. Commentaires indentés au-dessus d'une méthode
    ("class A:\n    x = 1\n\n    # explains f\n    # again\n"
     "    def f(self):\n        pass\n",
     [(0, 20, ["A"]), (20, 79, ["A", "f"])]),
    # 6. Décorateur sur plusieurs lignes
    ("class A:\n    x = 1\n\n    @deco(\n        1,\n    )\n"
     "    def f(self):\n        pass\n",
     [(0, 20, ["A"]), (20, 78, ["A", "f"])]),
    # 7. Méthode async
    ("class A:\n    x = 1\n\n    async def f(self):\n        pass\n",
     [(0, 20, ["A"]), (20, 56, ["A", "f"])]),
    # 8. Attribut entre deux méthodes
    ("class A:\n    def f(self):\n        pass\n\n    y = 2\n\n"
     "    def g(self):\n        pass\n",
     [(0, 9, ["A"]), (9, 51, ["A", "f"]), (51, 81, ["A", "g"])]),
    # 9. Fonction imbriquée dans une méthode
    ("class A:\n    def f(self):\n        def g():\n"
     "            pass\n        return g\n",
     [(0, 9, ["A"]), (9, 77, ["A", "f"])]),
    # 10. Commentaire à la fin de la classe
    ("class A:\n    def f(self):\n        pass\n    # end\n\nx = 1\n",
     [(0, 9, ["A"]), (9, 50, ["A", "f"])]),
]

@pytest.mark.parametrize("text, expected", CLASS_CASES)
def test_split_section_py(text: str, expected: list[tuple[int, int]]) -> None:
    chunker = Chunking("name")
    result = chunker.split_py(text)
    assert result == expected


TEXT = "aaaa bbbb\ncccc\n\ndddd eeee ffff\ngggg\n"

SUB_CASES = [
    # 1. Coupe sur une ligne vide
    (TEXT, 20, (0, 36), [(0, 16), (16, 36)]),
    # 2. Coupe sur un retour à la ligne, puis à la limite exacte
    (TEXT, 15, (0, 36), [(0, 15), (15, 30), (30, 36)]),
    # 3. Bloc qui ne commence pas à 0
    ("# A\n" + TEXT, 20, (4, 40), [(4, 20), (20, 40)]),
    # 4. Aucun retour à la ligne
    ("a" * 50, 20, (0, 50), [(0, 20), (20, 40), (40, 50)]),
    # 5. Exactement la limite
    ("a" * 20, 20, (0, 20), [(0, 20)]),
]


@pytest.mark.parametrize("text, limit, block, expected", SUB_CASES)
def test_sub_segmentation(
    text: str,
    limit: int,
    block: tuple[int, int],
    expected: list[tuple[int, int]],
) -> None:
    chunker = Chunking("name")
    chunker.sub_segmentation("f.md", text, limit, (*block, ["A"]))
    result = [(c["start"], c["end"]) for c in chunker.chunks]
    assert result == expected
    assert all(c["title"] == ["A"] for c in chunker.chunks)