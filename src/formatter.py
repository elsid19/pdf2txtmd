from __future__ import annotations

import re

TXT_PAGE_SEPARATOR = "----- PAGE BREAK -----"
MD_PAGE_SEPARATOR = "---"
_BULLET_PATTERN = re.compile(r"^(\s*)[\u2022\u2013\u2014\*]\s+")


def format_txt(pages_text: list[str]) -> str:
    clean_pages = [_clean_text_block(page) for page in pages_text]
    return f"\n{TXT_PAGE_SEPARATOR}\n".join(clean_pages)


def format_md(pages_text: list[str]) -> str:
    clean_pages = [_format_md_page(page) for page in pages_text]
    return f"\n{MD_PAGE_SEPARATOR}\n".join(clean_pages)


def _clean_text_block(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in normalized.split("\n")]
    return "\n".join(lines).strip("\n")


def _format_md_page(text: str) -> str:
    block = _clean_text_block(text)
    lines = block.split("\n") if block else []

    for i, line in enumerate(lines):
        lines[i] = _BULLET_PATTERN.sub(r"\1- ", line)

    i = 0
    while i < len(lines):
        current = lines[i].strip()
        next_is_blank = i + 1 < len(lines) and lines[i + 1].strip() == ""
        if (
            current
            and len(current) <= 80
            and not current.endswith(".")
            and next_is_blank
            and not current.startswith("#")
            and not current.startswith("- ")
        ):
            indent = len(lines[i]) - len(lines[i].lstrip(" "))
            lines[i] = " " * indent + f"## {current}"
        i += 1

    return "\n".join(lines)
