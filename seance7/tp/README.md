# Séance 7 : TP de régression multiple et régularisation

Estimer la consommation électrique d'un magasin : exploration univariée, bivariée et multivariée, régression linéaire
multiple, détection du sur-apprentissage, Ridge et Lasso, comparaison sur la validation, puis test et conclusion.

| Fichier | Contenu |
|---|---|
| `TP_regression_enonce.ipynb` | le TP à compléter : 15 exercices courts, 12 questions, une conclusion (2 h 15) |
| `data/magasins.csv` | données synthétiques : 400 magasins, 12 variables explicatives, une cible |

## Lancer le TP

1. Préparer l'environnement comme indiqué dans le [README du module](../../README.md) : `uv sync`, à la racine du dépôt.
2. Ouvrir `TP_regression_enonce.ipynb` et choisir le noyau Python de `.venv`.

Les chemins du notebook partent de la racine du dépôt. Si `seance7/tp/data/magasins.csv` est introuvable, le notebook
s'exécute depuis son propre dossier :

- **VS Code** : ouvrir le dossier du dépôt, régler le paramètre `jupyter.notebookFileRoot` sur `${workspaceFolder}`, puis
  redémarrer le noyau.
- **JupyterLab** : exécuter une fois `%cd ../..` dans une cellule, au début du notebook.
