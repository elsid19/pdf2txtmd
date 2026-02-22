from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import fitz


@dataclass(frozen=True)
class ExtractionResult:
    page_count: int
    selected_pages: list[int]
    pages_text: list[str]

    @property
    def extracted_characters(self) -> int:
        return sum(len(page) for page in self.pages_text)


def parse_pages_spec(spec: str | None, page_count: int) -> list[int]:
    """Parse a 1-based page specification like "1,3-5" into 0-based indices."""
    if spec is None or spec.strip() == "":
        return list(range(page_count))

    indices: set[int] = set()
    for part in spec.split(","):
        token = part.strip()
        if not token:
            raise ValueError("Invalid empty page token in --pages specification")

        if "-" in token:
            start_text, end_text = token.split("-", 1)
            if not start_text or not end_text:
                raise ValueError(f"Invalid page range: {token}")
            start = int(start_text)
            end = int(end_text)
            if start > end:
                raise ValueError(f"Invalid page range (start > end): {token}")
            for page in range(start, end + 1):
                _validate_page_number(page, page_count)
                indices.add(page - 1)
        else:
            page = int(token)
            _validate_page_number(page, page_count)
            indices.add(page - 1)

    return sorted(indices)


def extract_pdf_text(pdf_path: Path, pages_spec: str | None = None) -> ExtractionResult:
    with fitz.open(pdf_path) as doc:
        page_count = doc.page_count
        selected_pages = parse_pages_spec(pages_spec, page_count)

        page_texts: list[str] = []
        for index in selected_pages:
            text = doc.load_page(index).get_text("text")
            page_texts.append(_normalize_page_text(text))

    return ExtractionResult(
        page_count=page_count,
        selected_pages=selected_pages,
        pages_text=page_texts,
    )


def _normalize_page_text(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in normalized.split("\n")]
    return "\n".join(lines).strip("\n")


def _validate_page_number(page: int, page_count: int) -> None:
    if page < 1 or page > page_count:
        raise ValueError(f"Page {page} out of range 1..{page_count}")
