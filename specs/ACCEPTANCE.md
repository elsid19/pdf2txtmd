# Acceptance Criteria — PDF → TXT/MD Converter (v1)

## Scope

This tool runs on Ubuntu inside WSL2 on Windows and converts PDF files into:

* Plain text (.txt)
* Markdown (.md)

The tool must behave deterministically and be suitable for automation and batch processing.

---

## CLI Interface

### Command

```
pdf2txtmd convert <input_path> --out <output_dir> [options]
```

### Input support

Accepted inputs:

* Single PDF file
* Directory containing PDF files

Directory behavior:

* Default: NON-recursive
* Recursive only with `--recursive`

If no PDF files found → exit code 2.

---

## Options

Required:

```
--out <output_dir>
```

Optional:

```
--recursive
--txt
--md
--ocr
--pages <spec>
--overwrite
--verbose
```

Defaults:

* TXT enabled
* MD enabled
* OCR disabled
* Recursive disabled
* Overwrite disabled

---

## Output Rules

Input:

```
input/example.pdf
```

Output:

```
output/example.txt
output/example.md
```

Base filename must remain identical.

Output directory must be created if missing.

---

## TXT Output Requirements

TXT files must:

* Be UTF-8 encoded
* Use `\n` line endings
* Remove trailing whitespace
* Preserve paragraph spacing
* Preserve reading order

Insert page separator between pages:

```
----- PAGE BREAK -----
```

Separator count must equal number_of_pages − 1.

---

## Markdown Output Requirements

Markdown must:

* Be UTF-8 encoded
* Preserve paragraph spacing
* Preserve reading order

Insert page separator:

```
---
```

Bullet normalization:

Convert:

```
•
–
—
*
```

into:

```
-
```

Heading heuristic:

Convert line into:

```
## Heading
```

IF:

* line length ≤ 80
* does not end with period
* followed by blank line

---

## Extraction Logic

Primary method: direct text extraction.

Threshold definition:

If extracted characters < 200 → considered image-only.

Behavior:

IF extractable text exists:

→ use direct extraction

IF insufficient AND `--ocr` set:

→ run OCR
→ extract text

IF insufficient AND `--ocr` NOT set:

Exit code: 3

Error message must include:

```
No extractable text. Use --ocr to enable OCR.
```

---

## Overwrite Rules

If output file exists AND `--overwrite` NOT set:

Exit code: 2

Error must include:

```
Output file exists. Use --overwrite to replace.
```

---

## Exit Codes

```
0  Success
1  Internal error
2  Invalid input or file conflict
3  Extraction failure (including OCR required but not enabled)
```

Program must never silently fail.

---

## Logging

Default:

Print only errors.

Verbose mode (`--verbose`) must print:

* Input file path
* Page count
* Extraction method (DIRECT or OCR)
* Output paths
* Status

Example:

```
Processing: input/test.pdf
Pages: 5
Method: DIRECT
Output: output/test.txt
Output: output/test.md
Status: SUCCESS
```

---

## Test Fixtures Required

Location:

```
tests/fixtures/
```

Required fixtures:

### text.pdf

Must:

* Produce non-empty TXT and MD
* Contain known phrase:
  Acceptance Criteria Test

---

### scan.pdf

Must:

Without `--ocr`:

Exit code 3

With `--ocr`:

Produce non-empty TXT and MD

---

### multipage.pdf

Must:

TXT separator count:

```
----- PAGE BREAK -----
```

equals pages − 1

MD separator count:

```
---
```

equals pages − 1

---

## Performance Requirements

Must convert:

50-page PDF in under 10 seconds on typical WSL2 system.

Memory usage target:

< 1 GB per conversion.

---

## Out of Scope (v1)

Not required:

* Header/footer removal
* Table reconstruction
* Image extraction
* GUI

---

## Definition of Done

Implementation complete ONLY IF:

* All exit codes correct
* TXT and MD outputs correct
* CLI behavior matches spec
* All tests pass
* No silent failures
