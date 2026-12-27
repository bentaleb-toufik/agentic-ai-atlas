import unittest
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
