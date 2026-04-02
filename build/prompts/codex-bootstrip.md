You are working inside a project folder that is also used as an Obsidian vault.

Help me build a small Python CLI tool called `wikifetch`.

Project goal:
Create a local-first command-line tool that fetches topic information from Wikipedia-style public sources and exports clean CSV/JSON/Markdown outputs for later use in Obsidian and other tools.

Priorities:
1. Keep the project minimal and easy to understand
2. Build the smallest working version first
3. Keep files organized and readable
4. Avoid unnecessary frameworks
5. Make output paths predictable

Initial MVP features:
- Search a topic or page title
- Fetch a page summary
- Fetch related page titles or section headings
- Export results to CSV
- Export results to JSON
- Keep the CLI easy to extend later

Project expectations:
- Use Python
- Use a simple CLI approach such as `argparse`
- Use `pathlib` for paths
- Save exports into `/exports`
- Create a clear folder structure if it does not exist
- Add a README with setup and usage instructions
- Keep functions small and easy to follow
- Add helpful error handling
- Do not add extra features unless they support the MVP directly

Please do the following:
1. Inspect the current project structure
2. Propose a minimal folder/file structure
3. Scaffold the initial Python CLI
4. Implement the first working command for fetching a topic summary
5. Add CSV and JSON export
6. Add a short README with exact run examples
7. Keep the code simple and high-confidence

When done, summarize:
- files created
- files changed
- how to run it
- one or two sensible next steps