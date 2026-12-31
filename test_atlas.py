import unittest
from unittest.mock import patch

from sources import servers
from atlas import load, search
from build import validate, safe


class AtlasTests(unittest.TestCase):
    def test_snapshot(self):
        validate(load())

    def test_regression(self):
        with self.assertRaises(ValueError):
            validate(load(), {"api": 99999})
        with self.assertRaises(ValueError):
            validate(load() + load()[:1])

    def test_filters(self):
        self.assertTrue(search("LangGraph", "agent"))
        self.assertEqual(len(search(kind="mcp", limit=3)), 3)
        self.assertTrue(search("openai", kind="model", tools=True))
        self.assertFalse(search("unknown-nonexistent-xyz-999"))
        with self.assertRaises(ValueError):
            search(limit=101)

    def test_urls(self):
        self.assertFalse(safe("javascript:alert(1)"))
        self.assertFalse(safe("https://a@b.com"))
        self.assertTrue(safe("https://example.com/"))


class PaginationTests(unittest.TestCase):
    @patch("sources.get")
    def test_full_build_passes_500_pages(self, get):
        from build import records
        get.side_effect = [
            {"servers": [], "metadata": {"nextCursor": str(i)}} for i in range(500)
        ] + [{"servers": [], "metadata": {}}]
        with patch.dict("os.environ", {}, clear=True), \
                patch("build.get", return_value={}):
            list(records())
        self.assertEqual(get.call_count, 501)
        self.assertTrue(get.call_args.args[0].endswith("&cursor=499"))

    @patch("sources.get")
    def test_limit_rejects_truncated_live_build(self, get):
        get.return_value = {"servers": [1], "metadata": {"nextCursor": "more"}}
        with patch.dict("os.environ", {"MCP_MAX_PAGES": "1"}):
            with self.assertRaisesRegex(ValueError, "MCP pagination limit exceeded"):
                list(servers())
        self.assertEqual(list(servers(cached=True, pages=1)), [1])

    @patch("sources.get")
    def test_cursor_cycle(self, get):
        get.return_value = {"servers": [], "metadata": {"nextCursor": "same"}}
        with self.assertRaisesRegex(ValueError, "Repeated MCP cursor"):
            list(servers(pages=3))
