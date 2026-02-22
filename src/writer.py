from __future__ import annotations

from pathlib import Path


class OutputExistsError(Exception):
    pass


def write_text_file(path: Path, content: str, overwrite: bool = False) -> None:
    if path.exists() and not overwrite:
        raise OutputExistsError("Output file exists. Use --overwrite to replace.")

    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(normalized)
