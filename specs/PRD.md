# Product Requirements Document (PRD)

## Project: pdf2txtmd — PDF to TXT and Markdown Converter

## Version: v1

## Target environment: Ubuntu on WSL2 (Windows)

---

# 1. Purpose

The purpose of this tool is to convert PDF files into clean, structured, machine-readable formats:

* Plain text (.txt)
* Markdown (.md)

The tool must be deterministic, reliable, and suitable for:

* Knowledge ingestion
* Obsidian vault import
* AI processing (OpenClaw, Codex, GPT, embeddings)
* Automation and batch conversion

This tool will be used primarily in a CLI environment.

---

# 2. Goals

Primary goals:

* Convert PDF → TXT reliably
* Convert PDF → Markdown reliably
* Support batch processing
* Support scanned PDFs via OCR (optional)
* Provide deterministic and testable behavior
* Provide clear exit codes and errors

Secondary goals:

* Clean output formatting
* Preserve reading order
* Work efficiently in WSL2 environment

Non-goals (v1):

* Perfect layout reconstruction
* Table reconstruction
* GUI interface
* Image extraction
* Annotation extraction

---

# 3. Users

Primary user:

Technical user working in:

* WSL2
* Linux CLI
* Python environment
* Knowledge systems (Obsidian, OpenClaw, AI tools)

Skill level:

* Intermediate technical user
* Comfortable with terminal and Git

---

# 4. Core Features

## 4.1 Convert Single PDF

Input:

```
pdf2txtmd convert file.pdf --out output/
```

Output:

```
output/file.txt
output/file.md
```

---

## 4.2 Convert Directory

Input:

```
pdf2txtmd convert folder/ --out output/
```

Behavior:

* Convert all PDF files in folder
* Non-recursive by default
* Recursive only with:

```
--recursive
```

---

## 4.3 OCR Support

Problem:

Some PDFs contain images instead of text.

Solution:

Optional OCR mode:

```
--ocr
```

Behavior:

If extractable text insufficient:

* Without --ocr → fail
* With --ocr → run OCR then extract

---

## 4.4 Markdown Formatting

Markdown must:

* Preserve paragraphs
* Normalize bullets
* Insert page separators:

```
---
```

Simple heading detection heuristic allowed.

---

## 4.5 Text Formatting

TXT must:

* Preserve readable structure
* Include page separators:

```
----- PAGE BREAK -----
```

---

## 4.6 Logging

Default:

Minimal output

Verbose mode:

```
--verbose
```

Shows:

* Files processed
* Pages processed
* Extraction method
* Output paths
* Errors

---

# 5. CLI Interface Design

Command structure:

```
pdf2txtmd convert <input_path> --out <output_dir> [options]
```

Options:

```
--recursive
--ocr
--txt
--md
--pages
--overwrite
--verbose
```

---

# 6. Architecture Overview

## 6.1 Pipeline

For each PDF:

Step 1: Validate input

Step 2: Attempt direct text extraction

Step 3: Check extraction threshold

Step 4: If insufficient and OCR enabled:

Run OCR

Step 5: Extract text per page

Step 6: Normalize text

Step 7: Write TXT output

Step 8: Write Markdown output

---

## 6.2 Components

Modules:

```
cli.py
converter.py
extractor.py
formatter.py
ocr.py
writer.py
```

Responsibilities:

cli.py
Handles arguments

converter.py
Coordinates conversion process

extractor.py
Extracts text from PDF

ocr.py
Runs OCR when needed

formatter.py
Formats TXT and MD

writer.py
Writes files

---

# 7. Technology Stack

Language:

Python 3.10+

Libraries:

Primary extraction:

PyMuPDF

OCR:

OCRmyPDF
Tesseract

CLI:

argparse or typer

Testing:

pytest

Environment:

Ubuntu (WSL2)

---

# 8. File Structure

```
pdf2text/
│
├─ specs/
│  ├─ PRD.md
│  └─ ACCEPTANCE.md
│
├─ src/
│  ├─ cli.py
│  ├─ converter.py
│  ├─ extractor.py
│  ├─ formatter.py
│  ├─ writer.py
│  └─ ocr.py
│
├─ tests/
│  ├─ test_cli.py
│  └─ fixtures/
│
└─ pyproject.toml
```

---

# 9. Reliability Requirements

Must:

* Never silently fail
* Always return correct exit codes
* Always produce deterministic output

Must handle:

* Invalid paths
* Missing files
* Image-only PDFs
* Output file conflicts

---

# 10. Performance Requirements

Must convert:

50-page text PDF in < 10 seconds

Target system:

WSL2
Typical laptop CPU

Memory usage target:

< 1 GB per conversion

---

# 11. Security Requirements

Must not:

* Execute arbitrary PDF content
* Write outside specified output directory
* Overwrite files without explicit flag

---

# 12. Definition of Done

Complete when:

* ACCEPTANCE.md criteria fully satisfied
* Tests implemented and passing
* CLI fully functional
* Reliable on multiple real PDFs

---

# 13. Future Enhancements (v2)

Header/footer removal

Table detection

Image extraction

JSON structured output

Metadata extraction

GUI interface

---

End of PRD
