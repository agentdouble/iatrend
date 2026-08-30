from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from .pipeline import collect, load_json, write_edition


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Génère la veille IA quotidienne.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Date d’édition au format YYYY-MM-DD")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Racine du dépôt")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    edition_date = date.fromisoformat(args.date)
    sources = load_json(root / "config" / "sources.json")
    topics = load_json(root / "config" / "topics.json")
    items, errors = collect(sources, topics)
    edition_path, data_path = write_edition(root, edition_date, items, errors)
    print(f"Édition: {edition_path}")
    print(f"Sources: {data_path}")
    print(f"Éléments: {len(items)} — erreurs de source: {len(errors)}")
    return 0 if items else 2


if __name__ == "__main__":
    sys.exit(main())

