from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from .narrative import generate_newsletter
from .pipeline import collect, load_json, write_edition


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Génère la veille IA quotidienne.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Date d’édition au format YYYY-MM-DD")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Racine du dépôt")
    parser.add_argument("--narrative", action="store_true", help="Rédige une véritable newsletter avec OpenAI")
    parser.add_argument("--model", default="gpt-5.6-luna", help="Modèle OpenAI utilisé pour la rédaction")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    edition_date = date.fromisoformat(args.date)
    sources = load_json(root / "config" / "sources.json")
    topics = load_json(root / "config" / "topics.json")
    items, errors = collect(sources, topics)
    if not items:
        print("Aucun élément sélectionné : aucune newsletter ne sera produite.", file=sys.stderr)
        return 2
    newsletter = (
        generate_newsletter(root, edition_date, items, args.model)
        if args.narrative
        else None
    )
    edition_path, data_path = write_edition(root, edition_date, items, errors, newsletter)
    print(f"Édition: {edition_path}")
    print(f"Sources: {data_path}")
    print(f"Éléments: {len(items)} — erreurs de source: {len(errors)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
