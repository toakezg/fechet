from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys


ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from wikifetch.cli import collect_queries, validate_fetch_args
from wikifetch.client import WikiFetchError


class CollectQueriesTests(unittest.TestCase):
    def test_collect_queries_accepts_single_query(self) -> None:
        self.assertEqual(collect_queries("Ada Lovelace", None), ["Ada Lovelace"])

    def test_collect_queries_ignores_blank_and_comment_lines(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            batch_file = Path(temp_dir) / "queries.txt"
            batch_file.write_text(
                "\n# comment\nAda Lovelace\n  \nRoman Empire\n",
                encoding="utf-8",
            )

            self.assertEqual(
                collect_queries(None, batch_file),
                ["Ada Lovelace", "Roman Empire"],
            )

    def test_collect_queries_requires_query_or_batch_file(self) -> None:
        with self.assertRaises(WikiFetchError):
            collect_queries(None, None)


class ValidateFetchArgsTests(unittest.TestCase):
    def test_validate_fetch_args_rejects_slug_with_batch_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            batch_file = Path(temp_dir) / "queries.txt"
            batch_file.write_text("Ada Lovelace\n", encoding="utf-8")

            with self.assertRaises(WikiFetchError):
                validate_fetch_args(None, batch_file, "custom-slug")


if __name__ == "__main__":
    unittest.main()
