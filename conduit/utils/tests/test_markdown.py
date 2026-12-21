"""Tests for the conversion of Markdown line breaks to Remarkup."""

import pytest

from conduit.utils import join_soft_line_breaks


class TestJoinSoftLineBreaks:
    """Test the join_soft_line_breaks function."""

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            pytest.param("", "", id="empty"),
            pytest.param(
                "one\ntwo\n\nthree\nfour\n", "one two\n\nthree four\n", id="text"
            ),
            pytest.param("one\r\ntwo\r\n", "one two\n", id="windows-newlines"),
            pytest.param(
                "- one\n  two\n- three\n  - four\n    five\n\n  six\n  seven",
                "- one two\n- three\n  - four five\n\n  six seven",
                id="nested-list",
            ),
            pytest.param(
                "1. one\n   two\n2. three", "1. one two\n2. three", id="numbered"
            ),
            pytest.param("- one\ntwo", "- one two", id="lazy-continuation"),
            pytest.param(
                "intro\n- one\n- two", "intro\n- one\n- two", id="list-after-text"
            ),
            pytest.param(
                "> one\n> two\n>\n> three", "> one two\n>\n> three", id="quote"
            ),
            pytest.param(
                "one\ntwo\n```python\na\nb\n```\nthree\nfour",
                "one two\n```python\na\nb\n```\nthree four",
                id="fenced-code",
            ),
            pytest.param(
                "- one\n  two\n\n  ```\n  a\n\n  b\n  ```",
                "- one two\n\n  ```\n  a\n\n  b\n  ```",
                id="fenced-code-in-list",
            ),
            pytest.param(
                "one\n\n    a\n    b\n", "one\n\n    a\n    b\n", id="indented-code"
            ),
            pytest.param(
                "one\ntwo\n\n| a | b |\n|---|---|\n| c | d |\n| e | f |",
                "one two\n\n| a | b |\n|---|---|\n| c | d |\n| e | f |",
                id="table",
            ),
            pytest.param("# one\ntwo\nthree", "# one\ntwo three", id="heading"),
            pytest.param(
                "one\n===\ntwo\nthree", "one\n===\ntwo three", id="setext-heading"
            ),
            pytest.param("one\ntwo\n===", "one two\n===", id="wrapped-setext-heading"),
            pytest.param("one  \ntwo\nthree", "one\ntwo three", id="hard-break-spaces"),
            pytest.param(
                "- one\\\n  two\n  three", "- one\n  two three", id="hard-break"
            ),
            pytest.param("> one\\\n> two", "> one\n> two", id="hard-break-in-quote"),
            pytest.param("one `a\\\nb` two", "one `a\\ b` two", id="code-span"),
            pytest.param("[one\ntwo](/url)\nthree", "[one two](/url) three", id="link"),
            pytest.param(
                "\u00a0\none\ntwo", "\u00a0 one two", id="no-break-space-first"
            ),
            pytest.param(
                "one\ntwo\n\u00a0", "one two \u00a0", id="no-break-space-last"
            ),
        ],
    )
    def test_line_breaks(self, text, expected):
        """Only the soft line breaks are joined."""
        assert join_soft_line_breaks(text) == expected

    def test_plan_section(self):
        """A plan section with paragraphs, list items and a code block is joined."""
        text = (
            "The audit counts the listed\nproperties of a website.\n\n"
            "- `_parse_count` returns `None`\n  for a count above the bound.\n"
            "- Second item.\n\n```\nline one\nline two\n```"
        )
        assert join_soft_line_breaks(text) == (
            "The audit counts the listed properties of a website.\n\n"
            "- `_parse_count` returns `None` for a count above the bound.\n"
            "- Second item.\n\n```\nline one\nline two\n```"
        )
