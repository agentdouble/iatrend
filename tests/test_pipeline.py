import unittest
from datetime import date

from iatrend.narrative import build_input, response_text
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

    def test_narrative_input_contains_source_url(self):
        item = Item("Outil", "https://example.com/tool", "Example", "official", None, "Résumé", 8)
        prompt = build_input(date(2026, 8, 30), [item])
        self.assertIn("https://example.com/tool", prompt)
        self.assertIn("pourquoi cela compte", prompt)

    def test_extracts_responses_api_text(self):
        payload = {
            "output": [
                {
                    "type": "message",
                    "content": [{"type": "output_text", "text": "# Newsletter"}],
                }
            ]
        }
        self.assertEqual(response_text(payload), "# Newsletter")


if __name__ == "__main__":
    unittest.main()
