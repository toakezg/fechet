# AGENTS.md

This project is a small local-first CLI tool for fetching topic data from public knowledge sources.

Rules:
- Keep the code simple and readable.
- Prefer Python standard library where practical.
- Use `requests` only if needed.
- Use `pathlib` for file handling.
- Export outputs to `/exports`.
- Keep raw/source files in `/data/raw` if caching is added.
- Do not introduce unnecessary frameworks.
- Do not refactor unrelated files.
- Fail clearly with helpful terminal messages.
- Prefer CSV and JSON as primary outputs.
- Keep functions small and composable.
- Add a short README section whenever a new command is added.
