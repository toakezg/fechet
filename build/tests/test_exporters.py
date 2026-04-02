from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys


ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from wikifetch.client import TopicSummary
from wikifetch.exporters import export_markdown


class ExportMarkdownTests(unittest.TestCase):
    def test_export_markdown_writes_obsidian_friendly_note(self) -> None:
        summary = TopicSummary(
            query="Ada Lovelace",
            page_title="Ada Lovelace",
            summary="English mathematician and writer.",
            url="https://en.wikipedia.org/wiki/Ada_Lovelace",
            source="wikipedia",
            fetched_at="2026-04-03T00:00:00+00:00",
            description="Pioneer of computing",
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            destination = Path(temp_dir) / "ada-lovelace.md"
            export_markdown(summary, destination)
            content = destination.read_text(encoding="utf-8")

        self.assertIn("# Ada Lovelace", content)
        self.assertIn("> Pioneer of computing", content)
        self.assertIn("## Summary", content)
        self.assertIn("English mathematician and writer.", content)


if __name__ == "__main__":
    unittest.main()
