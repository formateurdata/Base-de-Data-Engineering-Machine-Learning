# Mini-projet ML : pipeline Titanic orchestré avec ZenML

Le projet entraîne et met en production un modèle de survie sur le jeu Titanic, avec deux
pipelines ZenML :

- **entraînement** : ingestion, préparation, feature engineering, découpage
  entraînement / validation / test, entraînement de deux candidats, évaluation sur le test,
  puis passage en production si l'accuracy dépasse 0,70 ;
- **inférence** : prédiction sur de nouveaux passagers avec la version du modèle en production.

Le serveur ZenML (métadonnées et dashboard) tourne dans Docker. Les pipelines tournent sur
votre poste, avec Python géré par uv.

Ce guide est écrit pour Windows 10 ou 11 (64 bits). Toutes les commandes se tapent dans
**PowerShell**.

## 1. Préparer l'environnement Docker

### 1.1 Installer WSL et Docker Desktop

1. Installer WSL, dont Docker Desktop a besoin et que son installeur n'installe pas. Ouvrir
   PowerShell **en administrateur** (clic droit sur PowerShell, *Exécuter en tant
   qu'administrateur*), puis :

```powershell
wsl --install --no-distribution
```

   Redémarrer le PC à la fin. Si `wsl --version` affiche déjà un numéro de version, WSL est
   installé : passer à l'étape suivante.

2. Installer [Docker Desktop pour Windows](https://docs.docker.com/desktop/setup/install/windows-install/)
   et garder l'option **WSL 2** proposée à l'installation. Redémarrer si l'installeur le
   demande.
3. Lancer Docker Desktop depuis le menu Démarrer et attendre que la barre du bas affiche
   *Engine running*.
4. Vérifier dans un PowerShell normal :

```powershell
docker --version
docker compose version
```

### 1.2 Créer le fichier `.env`

Les mots de passe du serveur se trouvent dans `mini-projet-ml\.env`, un fichier non versionné.
La commande ci-dessous le crée avec des valeurs aléatoires. Elle se lance depuis le dossier
`mini-projet-ml` :

```powershell
cd mini-projet-ml

@"
MYSQL_ROOT_PASSWORD=$([guid]::NewGuid().ToString('N'))
MYSQL_PASSWORD=$([guid]::NewGuid().ToString('N'))
ZENML_USER=admin
ZENML_PASSWORD=$([guid]::NewGuid().ToString('N'))
ZENML_JWT_SECRET=$([guid]::NewGuid().ToString('N'))$([guid]::NewGuid().ToString('N'))
"@ | Set-Content -Encoding ascii .env

Get-Content .env    # affiche les valeurs : ZENML_USER et ZENML_PASSWORD servent à se connecter
```

Gardez `-Encoding ascii`. Sans cette option, `>` et `Out-File` écrivent le fichier en UTF-16
sous Windows PowerShell 5.1, et Docker ne sait pas le lire (voir Dépannage). Si vous écrivez
le `.env` à la main dans VS Code ou le Bloc-notes, enregistrez-le en UTF-8 ; les fins de ligne
Windows ne posent pas de problème.

### 1.3 Démarrer le serveur ZenML

Toujours depuis `mini-projet-ml` :

```powershell
docker compose up -d --wait   # rend la main quand les deux conteneurs sont prêts
docker compose ps             # les deux lignes doivent afficher (healthy)
```

Le premier lancement télécharge les images (environ 2 Go sur le disque) : comptez quelques
minutes.

`docker-compose.yml` lance deux conteneurs :

- `zenml` : le serveur ZenML 0.98.0 et son dashboard, sur http://127.0.0.1:8080 ;
- `mysql` : la base où le serveur range les runs, les artefacts et les modèles. Les données
  restent dans le volume Docker `mysql_data`, et survivent à un arrêt des conteneurs.

Ouvrez http://127.0.0.1:8080 dans le navigateur et connectez-vous avec `ZENML_USER` et
`ZENML_PASSWORD` : le dashboard est vide pour l'instant.

### 1.4 Arrêter et relancer

```powershell
docker compose stop      # arrête les conteneurs, garde les données
docker compose up -d     # relance (après un redémarrage du PC, lancer d'abord Docker Desktop)
docker compose down -v   # supprime les conteneurs ET le volume : la base repart de zéro
```

## 2. Préparer l'environnement Python

Les dépendances sont celles du module : elles sont déclarées dans le `pyproject.toml` et le
`uv.lock` à la racine du dépôt, et gérées avec [uv](https://docs.astral.sh/uv/). Le projet
utilise Python 3.13 et ZenML 0.98.0.

1. Installer uv :

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

2. **Fermer PowerShell et en ouvrir un nouveau** : la commande `uv` n'est connue que des
   fenêtres ouvertes après l'installation. Vérifier ensuite :

```powershell
uv --version
```

3. Installer les dépendances, depuis la **racine du dépôt** :

```powershell
uv sync    # crée .venv à la racine et installe les versions exactes de uv.lock
```

uv télécharge lui-même Python 3.13 s'il n'est pas installé. Le fichier `.python-version` de
la racine fixe cette version : sans lui, uv prendrait la dernière version de Python, pour
laquelle certaines dépendances n'ont pas encore de paquet prêt à installer sous Windows.

## 3. Connecter le client au serveur

Depuis `mini-projet-ml` :

```powershell
uv run zenml login http://127.0.0.1:8080
uv run zenml init
```

`zenml login` ouvre le navigateur : connectez-vous avec `ZENML_USER` et `ZENML_PASSWORD`, puis
autorisez l'appareil. Vous avez 5 minutes pour le faire. La connexion est gardée ensuite, même
après un redémarrage du serveur.

Écrivez `127.0.0.1` plutôt que `localhost` : sous Windows, `localhost` essaie d'abord l'IPv6
et ralentit chaque appel au serveur.

N'utilisez pas `zenml login --local` : sous Windows, ZenML refuse de lancer son serveur local
en arrière-plan. Le serveur Docker le remplace.

## 4. Lancer les pipelines

Depuis `mini-projet-ml` (les chemins `data\...` sont relatifs à ce dossier) :

```powershell
uv run python run.py train     # entraîne, évalue, passe en production si accuracy > 0.70
uv run python run.py predict   # prédit avec la version en production

uv run zenml model version list --model titanic_survival   # versions et stages du modèle
```

`uv run` remonte jusqu'au `pyproject.toml` de la racine et utilise son `.venv` : pas besoin
d'activer l'environnement.

Chaque run apparaît dans le dashboard, avec son DAG : http://127.0.0.1:8080. Les étapes
s'exécutent sur votre poste, et les artefacts (données, modèles) y restent, dans
`%APPDATA%\zenml`. Le serveur ne garde que leurs métadonnées.

## 5. Lire les résultats

Les scores sont enregistrés comme métadonnées, à deux endroits :

- sur les étapes `train_model` et `evaluate_model` : dans le dashboard, ouvrir le run, cliquer
  sur l'étape dans le DAG, onglet *Metadata* ;
- sur la version du modèle `titanic_survival`. Le dashboard open source n'affiche pas les
  modèles : on les lit en Python.

```powershell
uv run python -c "from zenml.client import Client; print(Client().get_model_version('titanic_survival', 'production').run_metadata)"
```

Résultats attendus sur `titanic3.csv` (785 passagers en entraînement, 262 en validation,
262 en test) : la forêt aléatoire est retenue sur la validation (0,821 contre 0,805 pour la
régression logistique), avec une accuracy de 0,851 sur le test. Avec `titanic.csv`, on
retrouve le résultat de la séance 1 : la régression logistique est retenue (0,848 contre
0,843), avec une accuracy de 0,849 sur le test.

Relancer `uv run python run.py train` relit le CSV et refait la promotion en production : ces
deux étapes sont exclues du cache, car le contenu d'un fichier peut changer sous le même
chemin, et une promotion doit porter sur la version courante du modèle. Les transformations
déterministes, elles, réutilisent le cache quand leurs entrées n'ont pas changé : c'est
l'occasion de montrer le cache de ZenML. Pour forcer une exécution complète, ajouter
`enable_cache=False` au décorateur `@pipeline` de `training_pipeline`.

## Fichiers du projet

- `docker-compose.yml` : le serveur ZenML et sa base MySQL.
- `steps.py` : les étapes (`@step`).
- `pipelines.py` : `training_pipeline` et `inference_pipeline`, reliés par le même `Model`
  (Model Control Plane).
- `run.py` : point d'entrée (`train` ou `predict`).
- `data/titanic3.csv` : le jeu Titanic complet de Frank Harrell (1 309 passagers, 500
  survivants), utilisé par défaut.
- `data/titanic.csv` : le fichier `train.csv` de la compétition Kaggle « Titanic: Machine
  Learning from Disaster » (891 passagers, 342 survivants), tous présents dans `titanic3.csv`.
- `data/nouveaux_passagers.csv` : quatre passagers fictifs pour l'inférence.
- `data/SOURCES.md` : provenance des fichiers et sens des colonnes.

## Les colonnes de `titanic3.csv`

`load_data` ramène les noms de colonnes de `titanic3.csv`, écrits en minuscules, au schéma du
pipeline (`pclass` devient `Pclass`, `home.dest` devient `HomeDest`, etc.). Il numérote aussi
les passagers dans `PassengerId`, une colonne absente du fichier. Le pipeline accepte donc
aussi `titanic.csv` et `nouveaux_passagers.csv` sans changement.

Trois colonnes n'existent pas dans le fichier Kaggle :

- `Boat` (canot de sauvetage) et `Body` (numéro du corps retrouvé) ne sont connues qu'après le
  naufrage : elles contiennent la réponse. C'est une fuite de la cible, et `prepare_data` les
  supprime.
- `HomeDest` (domicile et destination) est connue à l'embarquement, mais c'est un texte libre,
  absent pour 43 % des passagers. `prepare_data` l'écarte aussi.

## Dépannage

**`docker compose up` affiche `unexpected character "�" in variable name`.** Le `.env` est
en UTF-16. Recréez-le avec la commande de la section 1.2, ou ouvrez-le dans VS Code et
enregistrez-le en UTF-8 (encodage en bas à droite de la fenêtre).

**`docker compose up` affiche `complétez .env à partir de .env.example`.** Il manque le `.env`
ou l'une de ses variables : la commande se lance-t-elle bien depuis `mini-projet-ml` ?

**`docker compose` affiche `error during connect` et `pipe/dockerDesktopLinuxEngine`.**
Docker Desktop n'est pas lancé : ouvrez-le et attendez *Engine running*.

**Docker Desktop reste sur *Engine starting*, ou `wsl --version` affiche `The Windows
Subsystem for Linux is not installed`.** WSL manque : refaites l'étape 1 de la section 1.1.
Si `wsl --install` échoue, téléchargez le fichier `wsl.<version>.x64.msi` de la dernière
version sur https://github.com/microsoft/WSL/releases, double-cliquez dessus, puis
redémarrez.

**Docker Desktop signale que la virtualisation est désactivée.** Activez-la dans le BIOS
(option *Intel VT-x* ou *AMD-V / SVM*).

**`docker compose up` affiche `port is already allocated` pour 8080.** Un autre programme
utilise le port 8080. Dans `docker-compose.yml`, remplacez `"127.0.0.1:8080:8080"` par
`"127.0.0.1:8081:8080"`, puis utilisez http://127.0.0.1:8081 partout.

**Le dashboard refuse `ZENML_PASSWORD`, ou le conteneur `zenml` ne devient pas `healthy`
après une modification du `.env`.** Le compte admin et les mots de passe MySQL sont fixés au
premier démarrage, dans le volume. Pour repartir des valeurs du `.env` actuel :
`docker compose down -v`, puis `docker compose up -d --wait`. Cela efface les runs.

**`run.py` ou `zenml` échoue avec `Connection refused` sur `127.0.0.1:8080`.** Les conteneurs
sont arrêtés, par exemple après un redémarrage du PC : `docker compose up -d --wait`.

**`zenml login` ne peut pas ouvrir de navigateur.** Le client lit aussi la connexion dans
l'environnement, pour la session PowerShell en cours :

```powershell
$env:ZENML_STORE_URL = "http://127.0.0.1:8080"
$env:ZENML_STORE_USERNAME = "admin"
$env:ZENML_STORE_PASSWORD = "valeur de ZENML_PASSWORD dans .env"
```

**`uv sync` échoue avec `Microsoft Visual C++ 14.0 or greater is required`.** uv a pris une
version de Python trop récente : le fichier `.python-version` manque à la racine du dépôt.
Depuis la racine : `uv python pin 3.13`, puis `uv sync`.

**`uv` n'est pas reconnu (`The term 'uv' is not recognized`).** La fenêtre PowerShell date
d'avant l'installation de uv : ouvrez-en une nouvelle.

**Une commande `zenml` affiche `UnicodeEncodeError: 'charmap' codec can't encode`.** Sa
sortie est redirigée vers un fichier (`>`, `Out-File`) : Python écrit alors dans l'encodage
de Windows, qui ne connaît pas les traits des tableaux. Avant la commande :
`$env:PYTHONIOENCODING = "utf-8"`. Dans la console, sans redirection, le problème ne se pose
pas.

**uv affiche `VIRTUAL_ENV=... does not match the project environment path .venv`.** Un autre
environnement est activé dans le terminal (conda, ancien venv). uv l'ignore et utilise bien
`.venv` : l'avertissement est sans effet, et `deactivate` le fait disparaître.
