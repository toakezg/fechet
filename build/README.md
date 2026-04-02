# wikifetch

`wikifetch` is a local-first Python CLI for fetching structured topic data from Wikimedia-style public sources and exporting clean outputs for later use in Obsidian and other tools.

## Project Layout

```text
fechet/
  .codex/
  .obsidian/
  docs/
  notes/
  prompts/
  src/
  scripts/
  data/
    raw/
    processed/
  exports/
```

## Current Status

The workspace is bootstrapped for an MVP with:

- repo instructions in `AGENTS.md`
- planning and API notes under `docs/`
- schema notes under `notes/`
- a reusable Codex kickoff prompt under `prompts/`

## Run The CLI

From the `build/` folder, use the Python launcher on Windows:

```powershell
py .\wikifetch.py --help
py .\wikifetch.py "Ada Lovelace"
py .\wikifetch.py "The Cranberries song ode to my family" --show-alternatives
```

Exports are written to `exports/` as JSON and CSV files.

## Markdown Export

Add `--markdown` when you want an Obsidian-friendly note alongside the JSON and CSV exports:

```powershell
py .\wikifetch.py "Ada Lovelace" --markdown
```

## Related Titles

Use the `related` command to print page titles linked from the best matching Wikipedia page:

```powershell
py .\wikifetch.py related "Ada Lovelace"
py .\wikifetch.py related "Roman Empire" --limit 15
```

## Batch Input

Use `--batch-file` to process multiple queries from a text file with one query per line. Blank lines and lines starting with `#` are ignored:

```powershell
py .\wikifetch.py --batch-file .\queries.txt --markdown
```

## MVP Status

The first working command now supports:

- search-first matching for natural-language queries
- fetching a Wikipedia page summary
- exporting one JSON file
- exporting one CSV file
- optionally exporting one Markdown note
- optionally processing a text batch file
- optionally printing alternative search matches
- fetching related page titles with a dedicated command
