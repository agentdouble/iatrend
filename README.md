# iatrend

Veille quotidienne, versionnée et sourcée sur le développement avec l’IA.

Le dépôt collecte des flux publics, normalise et déduplique les informations,
puis génère chaque jour :

- une édition Markdown dans `editions/YYYY/MM/` ;
- les métadonnées de collecte dans `data/YYYY/MM/` ;
- une pull request à relire avant publication sur `main`.

## Fonctionnement

```text
Sources publiques
      ↓
Collecte et normalisation
      ↓
Déduplication et classement
      ↓
Markdown + JSON de traçabilité
      ↓
Pull request GitHub quotidienne
```

Les sources sont configurées dans `config/sources.json`. Les sujets, poids et
seuils de sélection se trouvent dans `config/topics.json`. La ligne éditoriale
est versionnée dans `prompts/daily-digest.md`.

## Exécution locale

Python 3.9 ou supérieur est requis.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m iatrend.cli
```

Pour générer une date précise :

```bash
PYTHONPATH=src python -m iatrend.cli --date 2026-08-30
```

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Planification

Le workflow `.github/workflows/daily-digest.yml` est déclenché chaque heure,
mais ne s’exécute réellement qu’à 08:00 dans le fuseau `Europe/Paris`. Cette
méthode gère automatiquement les changements d’heure été/hiver.

Il est également possible de lancer le workflow manuellement depuis l’onglet
Actions de GitHub.

## Limites actuelles

- Les résumés proviennent des flux et doivent être relus dans la pull request.
- X n’est pas collecté sans accès API ou session explicitement configurée.
- Reddit et GitHub Trending seront ajoutés par des collecteurs dédiés afin de
  ne pas dépendre d’un scraping HTML fragile.
- La synthèse éditoriale par un agent IA sera ajoutée comme étape optionnelle ;
  le socle actuel reste déterministe et fonctionne sans clé de modèle.

