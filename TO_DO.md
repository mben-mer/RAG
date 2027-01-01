# Liste de taches a faire

## Indexing

### Premiere Etape
Decouper chaque chunks en mots et les mettre dans une liste:
-> Utilisation de re.findall(r"\b\w+\b", texte)

## Search Bm25

### Boucle imbriqué
Parcourir les mots de la question
Pour chaque mots stocker dans l'index calculer le Bm25 du morceau
dict[(index du morceau)] += Bm25