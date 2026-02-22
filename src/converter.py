from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from extractor import extract_pdf_text
from formatter import format_md, format_txt
from ocr import OCRFailure, apply_ocr_to_pdf
from writer import OutputExistsError, write_text_file

IMAGE_ONLY_CHAR_THRESHOLD = 200


class ConversionError(Exception):
    exit_code = 1


class InvalidInputError(ConversionError):
    exit_code = 2


class ExtractionFailureError(ConversionError):
    exit_code = 3


@dataclass(frozen=True)
class ConvertOptions:
    output_dir: Path
    recursive: bool = False
    enable_txt: bool = True
    enable_md: bool = True
    enable_ocr: bool = False
    pages_spec: str | None = None
    overwrite: bool = False
    verbose: bool = False


@dataclass(frozen=True)
class FileResult:
    input_file: Path
    page_count: int
    method: str
    outputs: list[Path]


def convert(input_path: Path, options: ConvertOptions) -> list[FileResult]:
    if not options.enable_txt and not options.enable_md:
        raise InvalidInputError("At least one output format must be enabled.")

    options.output_dir.mkdir(parents=True, exist_ok=True)
    files = _collect_pdf_files(input_path, options.recursive)
    if not files:
        raise InvalidInputError("No PDF files found.")

    results: list[FileResult] = []
    for pdf_path in files:
        result = _convert_single_pdf(pdf_path, options)
        results.append(result)

    return results


def _collect_pdf_files(input_path: Path, recursive: bool) -> list[Path]:
    if not input_path.exists():
        raise InvalidInputError(f"Input path does not exist: {input_path}")

    if input_path.is_file():
        if input_path.suffix.lower() != ".pdf":
            raise InvalidInputError(f"Input file is not a PDF: {input_path}")
        return [input_path.resolve()]

    if not input_path.is_dir():
        raise InvalidInputError(f"Input path is not a file or directory: {input_path}")

    if recursive:
        candidates = (path for path in input_path.rglob("*") if path.is_file())
    else:
        candidates = (path for path in input_path.iterdir() if path.is_file())

    files = sorted(path.resolve() for path in candidates if path.suffix.lower() == ".pdf")
    return files


def _convert_single_pdf(pdf_path: Path, options: ConvertOptions) -> FileResult:
    try:
        extraction = extract_pdf_text(pdf_path, options.pages_spec)
    except ValueError as exc:
        raise InvalidInputError(str(exc)) from exc
    method = "DIRECT"

    if extraction.extracted_characters < IMAGE_ONLY_CHAR_THRESHOLD:
        if not options.enable_ocr:
            raise ExtractionFailureError("No extractable text. Use --ocr to enable OCR.")

        with TemporaryDirectory(prefix="pdf2txtmd_ocr_") as tmp_dir:
            ocr_pdf_path = Path(tmp_dir) / pdf_path.name
            try:
                apply_ocr_to_pdf(pdf_path, ocr_pdf_path)
            except OCRFailure as exc:
                raise ExtractionFailureError(str(exc)) from exc
            try:
                extraction = extract_pdf_text(ocr_pdf_path, options.pages_spec)
            except ValueError as exc:
                raise InvalidInputError(str(exc)) from exc
            method = "OCR"

        if extraction.extracted_characters < IMAGE_ONLY_CHAR_THRESHOLD:
            raise ExtractionFailureError("No extractable text after OCR.")

    output_paths = _build_output_paths(pdf_path, options)
    if not options.overwrite:
        for output_path in output_paths:
            if output_path.exists():
                raise InvalidInputError("Output file exists. Use --overwrite to replace.")

    written_outputs: list[Path] = []
    try:
        if options.enable_txt:
            txt_path = options.output_dir / f"{pdf_path.stem}.txt"
            write_text_file(txt_path, format_txt(extraction.pages_text), overwrite=options.overwrite)
            written_outputs.append(txt_path)

        if options.enable_md:
            md_path = options.output_dir / f"{pdf_path.stem}.md"
            write_text_file(md_path, format_md(extraction.pages_text), overwrite=options.overwrite)
            written_outputs.append(md_path)
    except OutputExistsError as exc:
        raise InvalidInputError(str(exc)) from exc

    return FileResult(
        input_file=pdf_path,
        page_count=extraction.page_count,
        method=method,
        outputs=written_outputs,
    )


def _build_output_paths(pdf_path: Path, options: ConvertOptions) -> list[Path]:
    paths: list[Path] = []
    if options.enable_txt:
        paths.append(options.output_dir / f"{pdf_path.stem}.txt")
    if options.enable_md:
        paths.append(options.output_dir / f"{pdf_path.stem}.md")
    return paths
