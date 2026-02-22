from __future__ import annotations

from pathlib import Path

import fitz
import pytest


@pytest.fixture(scope="session", autouse=True)
def ensure_pdf_fixtures() -> None:
    fixtures_dir = Path(__file__).parent / "fixtures"
    fixtures_dir.mkdir(parents=True, exist_ok=True)

    _create_text_fixture(fixtures_dir / "text.pdf")
    _create_multipage_fixture(fixtures_dir / "multipage.pdf")
    _create_scan_fixture(fixtures_dir / "scan.pdf")


def _create_text_fixture(path: Path) -> None:
    if path.exists():
        path.unlink()

    doc = fitz.open()
    page = doc.new_page()

    text = "Acceptance Criteria Test\n\n" + ("This is filler text. " * 200)

    rect = fitz.Rect(72, 72, 540, 770)  # a big box on the page
    page.insert_textbox(rect, text, fontsize=11)

    doc.save(path)
    doc.close()


def _create_multipage_fixture(path: Path) -> None:
    if path.exists():
        path.unlink()

    doc = fitz.open()
    rect = fitz.Rect(72, 72, 540, 770)

    for i in range(3):
        page = doc.new_page()
        text = f"Multipage fixture page {i+1}\n\n" + ("More filler text. " * 200)
        page.insert_textbox(rect, text, fontsize=11)

    doc.save(path)
    doc.close()


def _create_scan_fixture(path: Path) -> None:
    # Image-only page: no embedded text.
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 300, 300), False)
    pix.clear_with(255)
    page.insert_image(fitz.Rect(72, 100, 372, 400), pixmap=pix)
    doc.save(path)
    doc.close()
