from src.chunking import Chunking
import pytest
"""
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
    chunker = Chunking("name", 2000)
    result = chunker.split_section(text)
    assert result == expected
"""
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
    chunker = Chunking("name", 2000)
    result = chunker.split_section_py(text)
    assert result == expected