# Sources des données

Ces fichiers sont des copies intactes des sources. On ne les modifie jamais.

| Fichier | Source | Lignes |
|---|---|---|
| `titanic.csv` | Kaggle, compétition « Titanic: Machine Learning from Disaster », fichier `train.csv` | 891 passagers |
| `titanic3.csv` | Frank Harrell, Vanderbilt University, [titanic3.csv](https://hbiostat.org/data/repo/titanic3.csv), téléchargé le 18 novembre 2026. Conditions d'utilisation : voir le [dépôt de données](https://hbiostat.org/data/) | 1 309 passagers |
| `nouveaux_passagers.csv` | Passagers fictifs, créés pour la démonstration d'inférence | 4 passagers |

Empreinte SHA-256 de `titanic3.csv` : `db6df9666818c69a753cd85d743e01502c8518b00579b6aada0d4fc5a66ccb9d`.

## Colonnes de `titanic3.csv`

`titanic3.csv` contient tous les passagers de `titanic.csv` (les 891 noms s'y retrouvent), plus 418 autres
passagers, et trois colonnes absentes du fichier Kaggle :

| Colonne | Signification | Renseignée |
|---|---|---|
| `boat` | Canot de sauvetage | 486 passagers, dont 477 survivants |
| `body` | Numéro d'identification du corps retrouvé | 121 passagers, tous morts |
| `home.dest` | Domicile et destination | 745 passagers |

`boat` et `body` ne sont connues qu'après le naufrage : elles contiennent la réponse et servent d'exemples
de fuite de la cible. Elles ne doivent jamais être utilisées comme variables explicatives.
