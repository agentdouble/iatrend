from __future__ import annotations

import calendar
import concurrent.futures
import html
import json
import re
from dataclasses import dataclass, asdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import feedparser
import requests


USER_AGENT = "iatrend/0.1 (+https://github.com/agentdouble/iatrend)"


@dataclass
class Item:
    title: str
    url: str
    source: str
    source_kind: str
    published_at: Optional[str]
    summary: str
    score: int


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def clean_text(value: str, limit: int = 420) -> str:
    value = re.sub(r"<[^>]+>", " ", value or "")
    value = html.unescape(value)
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) <= limit:
        return value
    return value[: limit - 1].rstrip() + "…"


def canonical_url(value: str) -> str:
    parts = urlsplit(value)
    filtered = [
        (key, val)
        for key, val in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith("utm_")
        and key.lower() not in {"ref", "source", "campaign"}
    ]
    return urlunsplit(
        (parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), urlencode(filtered), "")
    )


def entry_datetime(entry: Any) -> Optional[datetime]:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if not parsed:
        return None
    return datetime.fromtimestamp(calendar.timegm(parsed), tz=timezone.utc)


def relevance_score(text: str, keywords: Dict[str, int], source_weight: int) -> int:
    lowered = text.lower()
    matches = sum(weight for keyword, weight in keywords.items() if keyword.lower() in lowered)
    return matches + source_weight


def collect_source(
    source: Dict[str, Any],
    keywords: Dict[str, int],
    cutoff: datetime,
    timeout: int = 12,
) -> List[Item]:
    response = requests.get(
        source["url"],
        headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/atom+xml, text/xml"},
        timeout=(4, timeout),
    )
    response.raise_for_status()
    feed = feedparser.parse(response.content)
    if feed.bozo and not feed.entries:
        raise ValueError(f"Flux illisible: {source['url']}: {feed.bozo_exception}")

    items: List[Item] = []
    for entry in feed.entries:
        title = clean_text(entry.get("title", ""), 180)
        url = canonical_url(entry.get("link", ""))
        if not title or not url:
            continue

        published = entry_datetime(entry)
        if published and published < cutoff:
            continue

        summary = clean_text(entry.get("summary") or entry.get("description") or "")
        score = relevance_score(
            f"{title} {summary}",
            keywords,
            int(source.get("weight", 0)),
        )
        if score <= int(source.get("weight", 0)):
            continue

        items.append(
            Item(
                title=title,
                url=url,
                source=source["name"],
                source_kind=source["kind"],
                published_at=published.isoformat() if published else None,
                summary=summary,
                score=score,
            )
        )
    return items


def deduplicate(items: Iterable[Item]) -> List[Item]:
    selected: Dict[str, Item] = {}
    for item in items:
        key = item.url or re.sub(r"\W+", " ", item.title.lower()).strip()
        current = selected.get(key)
        if current is None or item.score > current.score:
            selected[key] = item
    return list(selected.values())


def collect(
    sources_config: Dict[str, Any],
    topics_config: Dict[str, Any],
    now: Optional[datetime] = None,
) -> tuple[List[Item], List[Dict[str, str]]]:
    now = now or datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=int(topics_config.get("lookback_hours", 72)))
    items: List[Item] = []
    errors: List[Dict[str, str]] = []

    sources = sources_config["sources"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(sources))) as executor:
        futures = {
            executor.submit(collect_source, source, topics_config["keywords"], cutoff): source
            for source in sources
        }
        for future in concurrent.futures.as_completed(futures):
            source = futures[future]
            try:
                items.extend(future.result())
            except Exception as exc:  # One unavailable source must not block the edition.
                errors.append({"source": source["name"], "error": str(exc)})

    unique = deduplicate(items)
    unique.sort(key=lambda item: (item.score, item.published_at or ""), reverse=True)
    return unique[: int(topics_config.get("max_items", 12))], errors


def render_markdown(edition_date: date, items: List[Item], errors: List[Dict[str, str]]) -> str:
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    lines = [
        "---",
        f'title: "Veille IA & développement — {edition_date.isoformat()}"',
        f"date: {edition_date.isoformat()}",
        f"generated_at: {generated_at}",
        "edition: 1",
        "status: draft",
        f"sources_with_selected_items: {len({item.source for item in items})}",
        f"source_errors: {len(errors)}",
        f"items_selected: {len(items)}",
        "---",
        "",
        f"# Veille IA & développement — {edition_date.isoformat()}",
        "",
        "> Édition générée automatiquement. Les résumés restent à valider avant publication.",
        "",
        "## L’essentiel",
        "",
    ]

    if not items:
        lines.extend(["Aucune information récente n’a dépassé le seuil de sélection.", ""])

    for index, item in enumerate(items, start=1):
        published = item.published_at[:10] if item.published_at else "date non fournie"
        summary = item.summary or "La source ne fournit pas de résumé exploitable."
        lines.extend(
            [
                f"### {index}. {item.title}",
                "",
                summary,
                "",
                f"- Source : [{item.source}]({item.url})",
                f"- Publication : {published}",
                f"- Type : `{item.source_kind}`",
                f"- Score de sélection : {item.score}",
                "",
            ]
        )

    lines.extend(["## Transparence de collecte", ""])
    if errors:
        lines.append("Certaines sources n’ont pas pu être consultées :")
        lines.append("")
        for error in errors:
            lines.append(f"- {error['source']} — {error['error']}")
    else:
        lines.append("Toutes les sources configurées ont répondu.")
    lines.append("")
    return "\n".join(lines)


def write_edition(
    root: Path,
    edition_date: date,
    items: List[Item],
    errors: List[Dict[str, str]],
    newsletter: Optional[str] = None,
) -> tuple[Path, Path]:
    month_dir = Path(str(edition_date.year)) / f"{edition_date.month:02d}"
    edition_path = root / "editions" / month_dir / f"{edition_date.isoformat()}.md"
    data_path = root / "data" / month_dir / f"{edition_date.isoformat()}.sources.json"
    edition_path.parent.mkdir(parents=True, exist_ok=True)
    data_path.parent.mkdir(parents=True, exist_ok=True)

    edition_path.write_text(
        newsletter if newsletter is not None else render_markdown(edition_date, items, errors),
        encoding="utf-8",
    )
    payload = {
        "edition_date": edition_date.isoformat(),
        "collected_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "items": [asdict(item) for item in items],
        "errors": errors,
    }
    data_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return edition_path, data_path
