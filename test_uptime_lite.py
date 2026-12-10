#!/usr/bin/env python3
"""Unit tests for uptime_lite. No network access is used.

Run with:  python3 -m unittest -v
"""

import unittest

from uptime_lite import format_markdown, is_reachable, parse_urls


class ParseUrlsTests(unittest.TestCase):
    def test_keeps_plain_urls(self):
        lines = ["https://example.com\n", "https://openrouter.ai\n"]
        self.assertEqual(
            parse_urls(lines), ["https://example.com", "https://openrouter.ai"]
        )

    def test_skips_blanks_and_comments(self):
        lines = [
            "\n",
            "   \n",
            "# a comment\n",
            "   # indented comment\n",
            "https://example.com\n",
        ]
        self.assertEqual(parse_urls(lines), ["https://example.com"])

    def test_strips_surrounding_whitespace(self):
        lines = ["  https://example.com/path  \n", "\thttps://a.example\t"]
        self.assertEqual(
            parse_urls(lines), ["https://example.com/path", "https://a.example"]
        )

    def test_empty_input(self):
        self.assertEqual(parse_urls([]), [])
        self.assertEqual(parse_urls(["\n", "# only comments\n"]), [])


class IsReachableTests(unittest.TestCase):
    def test_2xx_and_3xx_are_reachable(self):
        for status in (200, 201, 204, 301, 302, 307, 308, 399):
            self.assertTrue(is_reachable(status), status)

    def test_4xx_and_5xx_are_not_reachable(self):
        for status in (400, 403, 404, 500, 503):
            self.assertFalse(is_reachable(status), status)

    def test_none_and_out_of_range_are_not_reachable(self):
        self.assertFalse(is_reachable(None))
        self.assertFalse(is_reachable(100))
        self.assertFalse(is_reachable(199))


class FormatMarkdownTests(unittest.TestCase):
    def test_table_shape(self):
        results = [
            {
                "url": "https://example.com",
                "status": 200,
                "latency_ms": 42,
                "final_url": "https://example.com",
                "error": None,
            },
            {
                "url": "http://old.example",
                "status": 200,
                "latency_ms": 87,
                "final_url": "https://new.example",
                "error": None,
            },
            {
                "url": "https://down.example",
                "status": None,
                "latency_ms": 10001,
                "final_url": "https://down.example",
                "error": "timed out",
            },
        ]
        table = format_markdown(results)
        rows = table.splitlines()
        self.assertEqual(len(rows), 5)  # header + separator + 3 results
        self.assertIn("| https://example.com | 200 | 42 | - |", table)
        self.assertIn(
            "| http://old.example | 200 | 87 | https://new.example |", table
        )
        self.assertIn("| https://down.example | ERROR | 10001 | - |", table)


if __name__ == "__main__":
    unittest.main()
