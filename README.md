# Recommandation de vins par analyse sémantique

Projet NLP — ECE ING5 Data & IA (2026-27) : *Analyse sémantique et systèmes intelligents de recommandation contextuelle*, thème 5 « Recommandation de vins fondée sur des profils gustatifs sémantiques ».

> ⚠️ Prototype **éducatif** destiné à des utilisateurs adultes. Aucun achat ni incitation à la consommation. L'abus d'alcool est dangereux pour la santé.

## Installation

Python 3.12 est recommandé. Vite requiert Node.js 20.19 ou ultérieur dans la branche 20, ou Node.js 22.12 et ultérieur.

Depuis la racine du projet, créez un environnement Python.

```bash
python -m venv .venv
```

Activez-le avec `source .venv/bin/activate` sous macOS ou Linux, ou `.\.venv\Scripts\Activate.ps1` sous PowerShell.

```bash
python -m pip install -r requirements.txt
npm --prefix web ci
```

## Lancer l'application

Dans deux terminaux, depuis la racine du projet :

```bash
python -m uvicorn api.main:app --port 8000
```

```bash
npm --prefix web run dev
```

Ouvrez [l'application en local](http://localhost:5173). Au premier lancement, l'API télécharge le modèle SBERT (environ 470 Mo) et calcule les embeddings des 600 vins. Elle réutilise ensuite le cache. Les données de référence sont incluses.

## Bonus A — Explication détaillée

Lancez [Ollama](https://ollama.com/) avec son application ou la commande `ollama serve`, puis préparez le modèle local.

```bash
ollama pull qwen2.5:1.5b
```

Sur l’écran de résultats, cliquez sur **Explication détaillée**. Le modèle reçoit le profil, le classement, les scores et les arguments documentés pour chaque vin. Il choisit un rapprochement calculé par SBERT entre une phrase du questionnaire et un extrait de la note de dégustation. L’API vérifie les références, cite l’extrait dans sa langue d’origine et ajoute un critère vérifiable comme le prix. La requête est envoyée à Ollama sur `127.0.0.1:11434`.

Le parcours standard fonctionne indépendamment du bonus. En cas d’indisponibilité du modèle, l’écran affiche un message et permet une nouvelle tentative. La variable d’environnement `OLLAMA_MODEL` permet à l’API de choisir un autre modèle Ollama installé.

## Reproduire l’évaluation

Depuis la racine, dans l’environnement Python du projet, exécutez le notebook sur les 20 requêtes de `data/eval/test_queries.json`.

```bash
python -m nbconvert --to notebook --execute --ExecutePreprocessor.timeout=300 --output-dir data/cache/evaluation notebooks/05_evaluation.ipynb
```

La commande conserve une copie exécutée dans `data/cache/evaluation/` et régénère [le graphique comparatif](slides/eval_comparison.png). Le notebook compare TF-IDF, Word2Vec et SBERT avec blocs sur le top 3, sans filtre de couleur ni de budget.

## Vérifier et présenter

```bash
python -m pytest -q
npm --prefix web run build
```

Le [guide de démo](DEMO.md) fournit trois scénarios vérifiés et un déroulé de soutenance. Le [PowerPoint](slides/Recommandation%20de%20vins%20-%20Soutenance.pptx) présente le moteur, l’interface et les résultats de l’évaluation.

## Structure

```
api/main.py                        API FastAPI : options du questionnaire, recommandation, sauvegarde des réponses
web/                               application React + TypeScript (Vite)
  src/components/Home.tsx          accueil
  src/components/Questionnaire.tsx questionnaire en 9 étapes + relecture
  src/components/Results.tsx       top 3 expliqué
  src/components/Glass.tsx         verre SVG animé (progression, score)
src/
  reference.py                     chargement des vins, blocs et accords (lot 1)
  embeddings.py                    encodage SBERT multilingue (lot 2)
  scoring.py, recommender.py       score et recommandation (lot 3)
  explain.py, viz.py               explications et graphiques (lot 5)
  llm.py                           sélection d’arguments avec Ollama (bonus A)
data/
  raw/winemag_reviews.csv.gz       corpus complet (169k critiques)
  processed/                       jeu de référence (600 vins), blocs, accords
  eval/test_queries.json           20 requêtes d'évaluation et résultats attendus
  responses/                       réponses enregistrées (non versionnées)
notebooks/                         documentation et expériences
slides/                            support de soutenance et graphique d'évaluation
scripts/prepare_data.py            pipeline de préparation des données
tests/                             tests (pytest)
```

Détail des données : [data/README.md](data/README.md). Répartition du travail : [PLAN.md](PLAN.md).
