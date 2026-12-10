"""Simulations de la séance 5 : deux fuites mesurées.

1. Fuite à la sélection des variables : 100 individus, 5 000 variables de bruit pur, une cible
   tirée au hasard. On compare une sélection faite avant la séparation (sur toutes les données)
   et une sélection faite sur l'entraînement seulement, dans un Pipeline.
2. Surapprentissage du jeu de test : le même modèle Titanic, sans fuite, évalué sur 30 découpages
   différents. Garder la meilleure graine gonfle le score annoncé.

Usage, depuis la racine du dépôt : uv run python seance5/simulations.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

GRAINES = range(30)


def selection(graine: int, k: int) -> tuple[float, float]:
    """Exactitude sur le test avec une sélection avant la séparation, puis dans le Pipeline."""
    rng = np.random.default_rng(graine)
    X = rng.normal(size=(100, 5000))
    y = rng.permutation([0, 1] * 50)

    X_choisi = SelectKBest(f_classif, k=k).fit_transform(X, y)
    a, b, ya, yb = train_test_split(X_choisi, y, test_size=0.3, stratify=y, random_state=graine)
    avec_fuite = LogisticRegression(max_iter=2000).fit(a, ya).score(b, yb)

    a, b, ya, yb = train_test_split(X, y, test_size=0.3, stratify=y, random_state=graine)
    modele = make_pipeline(SelectKBest(f_classif, k=k), LogisticRegression(max_iter=2000))
    sans_fuite = modele.fit(a, ya).score(b, yb)
    return avec_fuite, sans_fuite


def titanic_selon_graine() -> pd.Series:
    """Exactitude sur le test du modèle sans fuite du notebook, pour 30 découpages 60/20/20."""
    titanic = pd.read_csv(Path("mini-projet-ml/data/titanic3.csv"))
    titre = titanic["name"].str.extract(r",\s*([^.]+)\.", expand=False)
    titanic["titre"] = titre.where(titre.isin(["Mr", "Mrs", "Miss", "Master"]), "Rare")
    titanic["taille_famille"] = titanic["sibsp"] + titanic["parch"] + 1
    titanic["seul"] = (titanic["taille_famille"] == 1).astype(int)

    numeriques = ["age", "fare", "taille_famille"]
    categorielles = ["pclass", "sex", "embarked", "titre", "seul"]
    scores = {}
    for graine in GRAINES:
        train, reste = train_test_split(titanic, test_size=0.4, stratify=titanic["survived"],
                                        random_state=graine)
        _, test = train_test_split(reste, test_size=0.5, stratify=reste["survived"],
                                   random_state=graine)
        prep = ColumnTransformer([
            ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), numeriques),
            ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                  OneHotEncoder(handle_unknown="ignore")), categorielles),
        ])
        modele = make_pipeline(prep, LogisticRegression(max_iter=1000))
        modele.fit(train, train["survived"])
        scores[graine] = modele.score(test, test["survived"])
    return pd.Series(scores)


if __name__ == "__main__":
    print("1. Sélection de variables sur du bruit pur (exactitude moyenne sur le test)")
    for k in (10, 500):
        resultats = np.array([selection(g, k) for g in GRAINES])
        print(f"   k={k:>3} : avant la séparation {resultats[:, 0].mean():.2f}, "
              f"dans le Pipeline {resultats[:, 1].mean():.2f}")

    scores = titanic_selon_graine()
    print("2. Même modèle Titanic, 30 découpages (exactitude sur le test)")
    print(f"   minimum {scores.min():.3f} (graine {scores.idxmin()}), "
          f"moyenne {scores.mean():.3f}, écart-type {scores.std():.3f}, "
          f"maximum {scores.max():.3f} (graine {scores.idxmax()})")
