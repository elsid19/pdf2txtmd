from __future__ import annotations

import subprocess
from pathlib import Path


class OCRFailure(Exception):
    pass


def apply_ocr_to_pdf(input_pdf: Path, output_pdf: Path) -> None:
    """Run OCRmyPDF and create OCR-augmented PDF at output_pdf."""
    command = [
        "ocrmypdf",
        "--skip-text",
        "--quiet",
        str(input_pdf),
        str(output_pdf),
    ]

    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        raise OCRFailure(f"OCRmyPDF failed with code {result.returncode}: {stderr}")
