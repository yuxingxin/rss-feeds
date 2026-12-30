"""Unit tests for OpenAI Developer Blog date parsing and year rollover handling."""

import unittest
from datetime import datetime

import pytz

import openai_developer_blog


def _make_html(cards: list[tuple[str, str, str]]) -> str:
    parts = []
    for slug, title, date_text in cards:
        parts.append(
            f'<a class="resource-item" href="/blog/{slug}">'
            f'<div class="line-clamp-2">{title}</div>'
            f'<div class="text-secondary">{date_text}</div>'
            f'<p class="line-clamp-3">{title} summary</p>'
            f'<div class="pt-2 text-sm text-secondary">General</div>'
            f"</a>"
        )
    return "".join(parts)


class OpenAIDeveloperBlogTests(unittest.TestCase):
    def test_dec_30_2026_rollover_keeps_2025_post_in_2025(self):
        html = _make_html(
            [
                ("post-dec-29", "How to make your 3D worlds sound better", "Dec 29"),
                ("post-jan-11", "Supercharging Codex with JetBrains MCP at Skyscanner", "Jan 11"),
                ("openai-for-developers-2025", "OpenAI for Developers in 2025", "Dec 30"),
            ]
        )
        today = datetime(2026, 12, 30, 0, 7, tzinfo=pytz.UTC)
        posts = openai_developer_blog.parse_blog_html(html, today=today)
        self.assertEqual(
            [p["date"] for p in posts],
            [
                datetime(2026, 12, 29, tzinfo=pytz.UTC),
                datetime(2026, 1, 11, tzinfo=pytz.UTC),
                datetime(2025, 12, 30, tzinfo=pytz.UTC),
            ],
        )

    def test_jan_11_2027_rollover_keeps_2026_posts_in_2026(self):
        html = _make_html(
            [
                ("post-jan-5-2027", "New year post", "Jan 5"),
                ("post-dec-29-2026", "Year end post", "Dec 29"),
                ("post-jan-22-2026", "Testing Agent Skills Systematically with Evals", "Jan 22"),
                ("post-jan-11-2026", "Supercharging Codex with JetBrains MCP at Skyscanner", "Jan 11"),
            ]
        )
        today = datetime(2027, 1, 11, 0, 7, tzinfo=pytz.UTC)
        posts = openai_developer_blog.parse_blog_html(html, today=today)
        self.assertEqual(
            [p["date"] for p in posts],
            [
                datetime(2027, 1, 5, tzinfo=pytz.UTC),
                datetime(2026, 12, 29, tzinfo=pytz.UTC),
                datetime(2026, 1, 22, tzinfo=pytz.UTC),
                datetime(2026, 1, 11, tzinfo=pytz.UTC),
            ],
        )

    def test_same_day_and_minor_out_of_order_stay_in_same_year(self):
        html = _make_html(
            [
                ("post-nov-24-a", "First Nov 24 post", "Nov 24"),
                ("post-nov-24-b", "Second Nov 24 post", "Nov 24"),
                ("post-nov-20", "Nov 20 post", "Nov 20"),
                ("post-nov-21", "Nov 21 slightly out of order", "Nov 21"),
            ]
        )
        today = datetime(2026, 12, 30, 0, 7, tzinfo=pytz.UTC)
        posts = openai_developer_blog.parse_blog_html(html, today=today)
        self.assertEqual(
            [p["date"] for p in posts],
            [
                datetime(2026, 11, 24, tzinfo=pytz.UTC),
                datetime(2026, 11, 24, tzinfo=pytz.UTC),
                datetime(2026, 11, 20, tzinfo=pytz.UTC),
                datetime(2026, 11, 21, tzinfo=pytz.UTC),
            ],
        )

    def test_explicit_year_parses_directly_and_anchors_following_cards(self):
        html = _make_html(
            [
                ("post-explicit-2025", "Explicit 2025 post", "Dec 30, 2025"),
                ("post-dec-15", "Older December post", "Dec 15"),
            ]
        )
        today = datetime(2026, 12, 30, 0, 7, tzinfo=pytz.UTC)
        posts = openai_developer_blog.parse_blog_html(html, today=today)
        self.assertEqual(
            [p["date"] for p in posts],
            [
                datetime(2025, 12, 30, tzinfo=pytz.UTC),
                datetime(2025, 12, 15, tzinfo=pytz.UTC),
            ],
        )

    def test_single_arg_parse_date_remains_compatible(self):
        parsed = openai_developer_blog.parse_date("Dec 30, 2025")
        self.assertEqual(parsed, datetime(2025, 12, 30, tzinfo=pytz.UTC))
