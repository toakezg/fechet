from __future__ import annotations

import csv
import json
from pathlib import Path

from .client import TopicSummary


EXPORT_FIELDS = [
    "query",
    "page_title",
    "summary",
    "url",
    "source",
    "fetched_at",
    "description",
]


def ensure_export_dir(export_dir: Path) -> Path:
    export_dir.mkdir(parents=True, exist_ok=True)
    return export_dir


def export_json(summary: TopicSummary, destination: Path) -> Path:
    destination.write_text(
        json.dumps(summary.to_record(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return destination


def export_csv(summary: TopicSummary, destination: Path) -> Path:
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=EXPORT_FIELDS)
        writer.writeheader()
        writer.writerow(summary.to_record())
    return destination


def export_markdown(summary: TopicSummary, destination: Path) -> Path:
    lines = [
        f"# {summary.page_title}",
        "",
    ]
    if summary.description:
        lines.extend([f"> {summary.description}", ""])
    lines.extend(
        [
            f"- Query: {summary.query}",
            f"- Source: {summary.source}",
            f"- URL: {summary.url}",
            f"- Fetched At: {summary.fetched_at}",
            "",
            "## Summary",
            "",
            summary.summary,
            "",
        ]
    )
    destination.write_text("\n".join(lines), encoding="utf-8")
    return destination
