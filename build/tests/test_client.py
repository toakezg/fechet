from __future__ import annotations

import io
import sys
import unittest
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from wikifetch.client import _load_json_response


class LoadJsonResponseTests(unittest.TestCase):
    def test_load_json_response_decodes_utf8_text(self) -> None:
        response = io.BytesIO(b'{"description":"English mathematician (1815\\u20131852)"}')
        payload = _load_json_response(response)
        self.assertEqual(payload["description"], "English mathematician (1815\u20131852)")


if __name__ == "__main__":
    unittest.main()
