"""Conversion of Markdown line breaks to Remarkup line breaks."""

from collections.abc import Callable

from markdown_it import MarkdownIt
from markdown_it.rules_inline import StateInline, escape, newline
from markdown_it.token import Token

InlineRule = Callable[[StateInline, bool], bool]


def _record_hard_break_position(rule: InlineRule) -> InlineRule:
    """Store the position of the newline in each hard break token of a rule."""

    def wrapper(state: StateInline, silent: bool) -> bool:
        start = state.pos
        token_count = len(state.tokens)
        matched = rule(state, silent)
        if (
            matched
            and len(state.tokens) > token_count
            and state.tokens[-1].type == "hardbreak"
        ):
            state.tokens[-1].meta["newline"] = state.src.index("\n", start)
        return matched

    return wrapper


def _create_parser() -> MarkdownIt:
    """Create a CommonMark parser with tables that locates hard breaks."""
    parser = MarkdownIt("commonmark").enable("table")
    # A hard break is two trailing spaces (newline) or a backslash (escape).
    parser.inline.ruler.at("newline", _record_hard_break_position(newline))
    parser.inline.ruler.at("escape", _record_hard_break_position(escape))
    return parser


_parser = _create_parser()


def _join_lines(source: list[str], token: Token) -> list[str]:
    """Join the source lines of one inline token, except at its hard breaks.

    Args:
        source: The source lines the token covers, with the indentation and
            the blockquote markers that the token content lacks
        token: The inline token
    """
    hard_breaks = {
        child.meta["newline"]
        for child in token.children or []
        if child.type == "hardbreak"
    }
    joined: list[str] = []
    position = -1
    after_hard_break = True
    for source_line, line in zip(source, token.content.split("\n"), strict=True):
        position += len(line) + 1
        text = line.strip()
        if position in hard_breaks and line.endswith("\\"):
            text = text[:-1].rstrip()

        if after_hard_break:
            prefix_length = len(source_line.rstrip()) - len(line.strip())
            joined.append(source_line[:prefix_length] + text)
        else:
            joined[-1] += f" {text}"
        after_hard_break = position in hard_breaks

    return joined


def join_soft_line_breaks(text: str) -> str:
    """Join the wrapped lines of the paragraphs and list items in Markdown text.

    Remarkup renders a newline inside a paragraph as a line break, while
    Markdown renders it as a space. The text lines of a heading underlined with
    "===" or "---" are joined too, as Remarkup accepts only one. Code blocks,
    tables, blank lines and the boundaries of blocks are unchanged.

    A Markdown hard break (two trailing spaces or a backslash) becomes a plain
    newline, which Remarkup renders as a line break in a paragraph, but as a
    space in a list item.

    Args:
        text: Markdown text

    Returns:
        The text with the lines joined, except at hard breaks
    """
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    # Replace from the end, so that the line numbers of earlier tokens stay valid.
    for token in reversed(_parser.parse("\n".join(lines))):
        if token.type != "inline" or token.map is None or "\n" not in token.content:
            continue
        start, end = token.map
        # The parser trims a first or last line that holds only whitespace other
        # than spaces and tabs, such as a no-break space, from the content. The
        # lines then no longer correspond.
        if token.content.count("\n") + 1 != end - start:
            continue
        lines[start:end] = _join_lines(lines[start:end], token)

    return "\n".join(lines)
