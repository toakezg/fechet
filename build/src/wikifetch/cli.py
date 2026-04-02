from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from .client import SearchMatch, WikiFetchError, fetch_related_titles, fetch_topic_summary
from .exporters import ensure_export_dir, export_csv, export_json, export_markdown


ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_EXPORT_DIR = ROOT_DIR / "exports"


def build_fetch_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wikifetch",
        description="Fetch a Wikipedia topic summary and export it to JSON and CSV.",
    )
    parser.add_argument("query", nargs="?", help="Topic or page title to fetch.")
    parser.add_argument(
        "--batch-file",
        type=Path,
        help="Optional text file containing one query per line.",
    )
    parser.add_argument(
        "--export-dir",
        type=Path,
        default=DEFAULT_EXPORT_DIR,
        help=f"Directory for export files. Defaults to {DEFAULT_EXPORT_DIR}",
    )
    parser.add_argument(
        "--slug",
        help="Optional filename slug override for the exported files.",
    )
    parser.add_argument(
        "--show-alternatives",
        action="store_true",
        help="Print alternative search matches alongside the chosen page.",
    )
    parser.add_argument(
        "--markdown",
        action="store_true",
        help="Also export an Obsidian-friendly Markdown note.",
    )
    parser.add_argument(
        "--alternatives-limit",
        type=int,
        default=5,
        help="Maximum number of search matches to display when showing alternatives.",
    )
    return parser


def build_related_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wikifetch related",
        description="Fetch titles linked from the best matching Wikipedia page.",
    )
    parser.add_argument("query", help="Topic or page title to inspect.")
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum number of related page titles to print.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    raw_args = list(argv) if argv is not None else sys.argv[1:]
    if raw_args and raw_args[0] == "related":
        return run_related_command(raw_args[1:])
    if raw_args and raw_args[0] == "fetch":
        raw_args = raw_args[1:]
    return run_fetch_command(raw_args)


def run_fetch_command(argv: list[str]) -> int:
    parser = build_fetch_parser()
    args = parser.parse_args(argv)

    try:
        validate_fetch_args(args.query, args.batch_file, args.slug)
        queries = collect_queries(args.query, args.batch_file)
    except WikiFetchError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    export_dir = ensure_export_dir(args.export_dir)
    had_error = False
    for index, query in enumerate(queries):
        if len(queries) > 1:
            if index:
                print()
            print(f"Processing query {index + 1}/{len(queries)}: {query}")
        result = export_query(
            query=query,
            export_dir=export_dir,
            slug_override=args.slug,
            export_markdown_file=args.markdown,
            show_alternatives=args.show_alternatives,
            alternatives_limit=args.alternatives_limit,
        )
        had_error = had_error or result != 0
    return 1 if had_error else 0


def run_related_command(argv: list[str]) -> int:
    parser = build_related_parser()
    args = parser.parse_args(argv)

    try:
        related_titles = fetch_related_titles(args.query, args.limit)
    except WikiFetchError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Related titles for: {args.query}")
    if not related_titles:
        print("  No related titles were returned.")
        return 0

    for title in related_titles:
        print(f"  - {title}")
    return 0


def collect_queries(query: str | None, batch_file: Path | None) -> list[str]:
    if query and batch_file:
        raise WikiFetchError("Choose either a single query or --batch-file, not both.")
    if query:
        return [query]
    if batch_file:
        if not batch_file.is_file():
            raise WikiFetchError(f"Batch file not found: {batch_file}")
        entries = [
            line.strip()
            for line in batch_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        if not entries:
            raise WikiFetchError("Batch file did not contain any usable queries.")
        return entries
    raise WikiFetchError("Provide a query or use --batch-file.")


def validate_fetch_args(query: str | None, batch_file: Path | None, slug: str | None) -> None:
    if batch_file and slug:
        raise WikiFetchError("Do not use --slug with --batch-file because it would overwrite exports.")


def export_query(
    query: str,
    export_dir: Path,
    slug_override: str | None,
    export_markdown_file: bool,
    show_alternatives: bool,
    alternatives_limit: int,
) -> int:
    try:
        summary = fetch_topic_summary(query)
    except WikiFetchError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    slug = slug_override or slugify(summary.page_title)
    json_path = export_json(summary, export_dir / f"{slug}.json")
    csv_path = export_csv(summary, export_dir / f"{slug}.csv")

    print(f"Fetched: {summary.page_title}")
    print(f"Summary: {summary.summary}")
    print(f"URL: {summary.url}")
    print(f"JSON: {json_path}")
    print(f"CSV: {csv_path}")
    if export_markdown_file:
        markdown_path = export_markdown(summary, export_dir / f"{slug}.md")
        print(f"Markdown: {markdown_path}")
    if show_alternatives:
        print_alternatives(summary.search_matches or [], summary.page_title, alternatives_limit)
    return 0


def print_alternatives(matches: list[SearchMatch], chosen_title: str, limit: int) -> None:
    if not matches:
        print("Alternatives: no search matches were returned.")
        return

    print("Alternatives:")
    for match in matches[: max(limit, 1)]:
        label = "best match" if match.title == chosen_title else "alternate"
        description = f" - {match.description}" if match.description else ""
        print(f"  [{label}] {match.title}{description}")


def slugify(value: str) -> str:
    lowered = value.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", lowered).strip("-")
    return slug or "wikifetch-export"


if __name__ == "__main__":
    raise SystemExit(main())
