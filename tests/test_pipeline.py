import unittest
from datetime import date

from iatrend.pipeline import Item, canonical_url, deduplicate, render_markdown


class PipelineTests(unittest.TestCase):
    def test_canonical_url_removes_tracking(self):
        self.assertEqual(
            canonical_url("https://Example.com/post/?utm_source=x&keep=1#section"),
            "https://example.com/post?keep=1",
        )

    def test_deduplicate_keeps_highest_score(self):
        low = Item("Title", "https://example.com/a", "A", "community", None, "", 2)
        high = Item("Title", "https://example.com/a", "B", "official", None, "", 8)
        self.assertEqual(deduplicate([low, high]), [high])

    def test_markdown_contains_source(self):
        item = Item(
            "Nouvel outil",
            "https://example.com/tool",
            "Example",
            "official_blog",
            "2026-08-30T06:00:00+00:00",
            "Résumé factuel.",
            9,
        )
        rendered = render_markdown(date(2026, 8, 30), [item], [])
        self.assertIn("[Example](https://example.com/tool)", rendered)
        self.assertIn("items_selected: 1", rendered)


if __name__ == "__main__":
    unittest.main()

