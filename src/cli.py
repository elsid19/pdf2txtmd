from __future__ import annotations

import argparse
import sys
from pathlib import Path

from converter import ConversionError, ConvertOptions, convert


EXIT_SUCCESS = 0
EXIT_INTERNAL_ERROR = 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pdf2txtmd")
    subparsers = parser.add_subparsers(dest="command", required=True)

    convert_parser = subparsers.add_parser("convert", help="Convert PDF(s) to TXT and Markdown")
    convert_parser.add_argument("input_path", help="PDF file or directory")
    convert_parser.add_argument("--out", required=True, dest="output_dir", help="Output directory")
    convert_parser.add_argument("--recursive", action="store_true", help="Recursively find PDFs in directory")
    convert_parser.add_argument("--txt", action="store_true", help="Write TXT output")
    convert_parser.add_argument("--md", action="store_true", help="Write Markdown output")
    convert_parser.add_argument("--ocr", action="store_true", help="Enable OCR fallback with OCRmyPDF")
    convert_parser.add_argument("--pages", dest="pages_spec", help="Page spec, e.g. 1,3-5")
    convert_parser.add_argument("--overwrite", action="store_true", help="Overwrite existing outputs")
    convert_parser.add_argument("--verbose", action="store_true", help="Verbose logging")

    return parser


def _resolve_output_modes(args: argparse.Namespace) -> tuple[bool, bool]:
    if args.txt or args.md:
        return args.txt, args.md
    return True, True


def _print_verbose(results) -> None:
    for result in results:
        print(f"Processing: {result.input_file}")
        print(f"Pages: {result.page_count}")
        print(f"Method: {result.method}")
        for output in result.outputs:
            print(f"Output: {output}")
        print("Status: SUCCESS")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command != "convert":
        parser.print_help()
        return EXIT_INTERNAL_ERROR

    enable_txt, enable_md = _resolve_output_modes(args)
    options = ConvertOptions(
        output_dir=Path(args.output_dir),
        recursive=args.recursive,
        enable_txt=enable_txt,
        enable_md=enable_md,
        enable_ocr=args.ocr,
        pages_spec=args.pages_spec,
        overwrite=args.overwrite,
        verbose=args.verbose,
    )

    try:
        results = convert(Path(args.input_path), options)
    except ConversionError as exc:
        print(str(exc), file=sys.stderr)
        return exc.exit_code
    except Exception as exc:  # pragma: no cover - defensive guard
        print(f"Internal error: {exc}", file=sys.stderr)
        return EXIT_INTERNAL_ERROR

    if args.verbose:
        _print_verbose(results)
    return EXIT_SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
