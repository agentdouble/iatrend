from __future__ import annotations

import json
import os
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from .pipeline import Item


RESPONSES_URL = "https://api.openai.com/v1/responses"


def response_text(payload: Dict[str, Any]) -> str:
    chunks: List[str] = []
    for output in payload.get("output", []):
        if output.get("type") != "message":
            continue
        for content in output.get("content", []):
            if content.get("type") == "output_text" and content.get("text"):
                chunks.append(content["text"])
    text = "\n".join(chunks).strip()
    if not text:
        raise ValueError("La Responses API n’a retourné aucun texte exploitable.")
    return text


def build_input(edition_date: date, items: List[Item]) -> str:
    sources = [
        {
            "title": item.title,
            "url": item.url,
            "publisher": item.source,
            "source_type": item.source_kind,
            "published_at": item.published_at,
            "source_excerpt": item.summary,
            "selection_score": item.score,
        }
        for item in items
    ]
    return f"""Rédige la newsletter du {edition_date.isoformat()} à partir de ces seules données.

<sources>
{json.dumps(sources, ensure_ascii=False, indent=2)}
</sources>

Retourne uniquement le corps Markdown de la newsletter, en français.

Structure attendue :
- un titre H1 et une introduction éditoriale de 2 à 4 phrases ;
- « L’essentiel du jour » avec 5 à 8 sujets réellement racontés ;
- pour chaque sujet : ce qui s’est passé, pourquoi cela compte pour un développeur,
  une piste concrète à essayer, puis le lien et la date de la source ;
- « Trouvailles rapides » pour les éléments secondaires ;
- « L’idée à construire » avec une idée de projet dérivée des tendances observées ;
- « Le signal faible » avec une interprétation prudente et explicitement présentée
  comme une analyse ;
- « Méthode et limites » distinguant annonces officielles et signaux communautaires.

Contraintes absolues :
- ne crée aucun fait, chiffre, lien, nom de produit ou citation absent des sources ;
- ne prétends pas avoir testé un outil ;
- explique les incertitudes et le faible niveau de validation des annonces communautaires ;
- privilégie une narration utile à une succession de fiches ;
- tous les liens doivent provenir exactement du champ `url` d’une source ;
- n’ajoute ni frontmatter YAML ni bloc de code englobant la réponse.
"""


def generate_newsletter(
    root: Path,
    edition_date: date,
    items: List[Item],
    model: str,
    api_key: Optional[str] = None,
) -> str:
    api_key = api_key or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY est requis pour produire la newsletter narrative. "
            "Aucun brouillon basé uniquement sur les titres ne sera publié."
        )

    instructions = (root / "prompts" / "daily-digest.md").read_text(encoding="utf-8")
    response = requests.post(
        RESPONSES_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "instructions": instructions,
            "input": build_input(edition_date, items),
            "max_output_tokens": 7000,
            "store": False,
        },
        timeout=(10, 180),
    )
    response.raise_for_status()
    body = response_text(response.json())
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    frontmatter = "\n".join(
        [
            "---",
            f'title: "Veille IA & développement — {edition_date.isoformat()}"',
            f"date: {edition_date.isoformat()}",
            f"generated_at: {generated_at}",
            "edition: 1",
            "status: draft",
            "generator: openai-responses-api",
            f"model: {model}",
            f"items_selected: {len(items)}",
            "---",
            "",
        ]
    )
    return frontmatter + body.rstrip() + "\n"
