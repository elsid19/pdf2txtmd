from __future__ import annotations

from pathlib import Path

import fitz

from cli import main


def test_text_pdf_default_outputs(tmp_path: Path) -> None:
    fixture = Path("tests/fixtures/text.pdf")
    out_dir = tmp_path / "out"

    code = main(["convert", str(fixture), "--out", str(out_dir)])

    assert code == 0
    txt_path = out_dir / "text.txt"
    md_path = out_dir / "text.md"
    assert txt_path.exists()
    assert md_path.exists()

    txt = txt_path.read_text(encoding="utf-8")
    md = md_path.read_text(encoding="utf-8")
    assert "Acceptance Criteria Test" in txt
    assert "Acceptance Criteria Test" in md


def test_multipage_separators_match_pages_minus_one(tmp_path: Path) -> None:
    fixture = Path("tests/fixtures/multipage.pdf")
    out_dir = tmp_path / "out"

    code = main(["convert", str(fixture), "--out", str(out_dir)])

    assert code == 0
    with fitz.open(fixture) as doc:
        page_count = doc.page_count

    txt = (out_dir / "multipage.txt").read_text(encoding="utf-8")
    md = (out_dir / "multipage.md").read_text(encoding="utf-8")

    assert txt.count("----- PAGE BREAK -----") == page_count - 1
    assert md.count("\n---\n") == page_count - 1


def test_image_only_without_ocr_exits_3_and_message(tmp_path: Path, capsys) -> None:
    fixture = Path("tests/fixtures/scan.pdf")
    out_dir = tmp_path / "out"

    code = main(["convert", str(fixture), "--out", str(out_dir)])

    assert code == 3
    stderr = capsys.readouterr().err
    assert "No extractable text. Use --ocr to enable OCR." in stderr


def test_image_only_with_ocr_produces_outputs(tmp_path: Path, monkeypatch) -> None:
    fixture = Path("tests/fixtures/scan.pdf")
    out_dir = tmp_path / "out"

    def fake_apply_ocr(input_pdf: Path, output_pdf: Path) -> None:
        # Create an OCR output PDF with real extractable text (>200 chars).
        doc = fitz.open()
        page = doc.new_page()
        rect = fitz.Rect(72, 72, 540, 770)
        text = "Acceptance Criteria Test\n\n" + ("OCR filler text. " * 200)
        page.insert_textbox(rect, text, fontsize=11)
        doc.save(output_pdf)
        doc.close()

    monkeypatch.setattr("converter.apply_ocr_to_pdf", fake_apply_ocr)

    code = main(["convert", str(fixture), "--out", str(out_dir), "--ocr"])

    assert code == 0
    assert (out_dir / "scan.txt").exists()
    assert (out_dir / "scan.md").exists()
    assert (out_dir / "scan.txt").read_text(encoding="utf-8").strip() != ""
    assert (out_dir / "scan.md").read_text(encoding="utf-8").strip() != ""


def test_overwrite_protection_exit_code_2(tmp_path: Path, capsys) -> None:
    fixture = Path("tests/fixtures/text.pdf")
    out_dir = tmp_path / "out"

    first = main(["convert", str(fixture), "--out", str(out_dir)])
    second = main(["convert", str(fixture), "--out", str(out_dir)])

    assert first == 0
    assert second == 2
    stderr = capsys.readouterr().err
    assert "Output file exists. Use --overwrite to replace." in stderr


def test_directory_non_recursive_by_default(tmp_path: Path) -> None:
    base = tmp_path / "input"
    nested = base / "nested"
    base.mkdir(parents=True)
    nested.mkdir(parents=True)

    rect = fitz.Rect(72, 72, 540, 770)

    doc1 = fitz.open()
    page1 = doc1.new_page()
    page1.insert_textbox(rect, "Top-level PDF text\n\n" + ("A filler. " * 200), fontsize=11)
    doc1.save(base / "top.pdf")
    doc1.close()

    doc2 = fitz.open()
    page2 = doc2.new_page()
    page2.insert_textbox(rect, "Nested PDF text\n\n" + ("B filler. " * 200), fontsize=11)
    doc2.save(nested / "nested.pdf")
    doc2.close()

    out_dir = tmp_path / "out"

    code = main(["convert", str(base), "--out", str(out_dir)])

    assert code == 0
    assert (out_dir / "top.txt").exists()
    assert not (out_dir / "nested.txt").exists()


def test_no_pdf_found_exit_code_2(tmp_path: Path, capsys) -> None:
    input_dir = tmp_path / "empty"
    input_dir.mkdir()
    out_dir = tmp_path / "out"

    code = main(["convert", str(input_dir), "--out", str(out_dir)])

    assert code == 2
    stderr = capsys.readouterr().err
    assert "No PDF files found." in stderr