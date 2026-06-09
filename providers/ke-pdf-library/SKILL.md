---
name: ke-pdf-library
description: "Use when querying PDF documents for source-grounded answers. Extracts text, parses sections, and answers questions from research papers, technical specs, and manuals. Provider for knowledge-engine."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [pdf, documents, extraction, provider, knowledge-engine]
    related_skills: [knowledge-engine, ke-notebook-selector, ocr-and-documents]
---

# Knowledge Engine — PDF Library Provider

Extracts and queries PDF documents for source-grounded answers. Handles research papers, technical specifications, manuals, and other PDF-based knowledge.

## When to Use

- User has PDF documents to query
- Research paper analysis
- Technical specification lookup
- Manual/documentation extraction

**Don't use for:**
- Scanned images without OCR
- Encrypted/password-protected PDFs
- Very large PDFs (>500 pages without specific sections)

## Architecture

```
PDF Library Provider
├── PDF Discovery        # Find PDF files
├── Text Extraction      # pymupdf / marker-pdf
├── Section Parser       # Identify headers, sections
├── Table Extractor      # Parse tables from PDF
├── Index Builder        # Create searchable index
└── Query Engine         # Search and retrieve
```

## Prerequisites

1. Python 3.8+
2. `pymupdf` or `marker-pdf` installed
3. PDF files accessible on filesystem

## PDF Discovery

### By Path

```bash
python3 query_pdf.py --path "/path/to/papers/" \
  --question "What is the transformer architecture?"
```

### By File

```bash
python3 query_pdf.py --file "/path/to/attention-is-all-you-need.pdf" \
  --question "What is the transformer architecture?"
```

### Auto-Discovery

Scans common locations:
1. `~/papers/` or `~/documents/`
2. Current directory
3. User-specified paths

## Text Extraction

### Extraction Methods

| Method | Library | Best For |
|--------|---------|----------|
| Text extraction | pymupdf | Native PDFs (digital text) |
| OCR | marker-pdf | Scanned documents |
| Hybrid | pymupdf + fallback | Mixed content |

### Section Detection

The provider identifies sections by:
1. Font size analysis (larger = headers)
2. Numbering patterns (1., 1.1, 1.1.1)
3. Bold/italic text patterns
4. Table of contents parsing

### Table Extraction

Tables are extracted and converted to structured format:

```
| Column 1 | Column 2 | Column 3 |
|----------|----------|----------|
| Data     | Data     | Data     |
```

## Querying

### Basic Query

```bash
python3 query_pdf.py --file "attention-is-all-you-need.pdf" \
  --question "What is multi-head attention?"
```

### Query with Page Range

```bash
python3 query_pdf.py --file "attention-is-all-you-need.pdf" \
  --question "What is multi-head attention?" \
  --pages "3-5"
```

### Response Format

```json
{
  "answer": "Multi-head attention allows the model to jointly attend...",
  "sources": [
    {
      "file": "attention-is-all-you-need.pdf",
      "page": 4,
      "section": "3.2.2 Multi-Head Attention",
      "excerpt": "Multi-head attention allows the model to jointly attend..."
    }
  ],
  "tables": [
    {
      "page": 5,
      "caption": "Table 1: Model configurations",
      "data": [["Model", "N", "d_model"], ["Transformer", "6", "512"]]
    }
  ]
}
```

## Caching

- Extracted text cached per PDF (with modification time check)
- Section index cached
- Table data cached separately

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `file_not_found` | PDF doesn't exist | Verify path |
| `extraction_failed` | Corrupted PDF | Try alternative extractor |
| `encrypted` | Password-protected | Report to user |
| `ocr_failed` | Scanned doc too low quality | Report limitation |
| `too_large` | PDF > 500 pages | Specify page range |

## Quality Checks

- [ ] PDF file exists and is readable
- [ ] Text extraction succeeded
- [ ] Sections were identified
- [ ] Query returned relevant results
- [ ] Sources include page numbers and sections

## Failure Conditions

- PDF doesn't exist or is encrypted
- Text extraction fails completely
- No relevant sections found
- OCR quality too low for reliable extraction

## Success Conditions

- PDF text extracted successfully
- Sections identified and indexed
- Query returns answer with page-level citations
- Tables extracted where relevant
- Response follows provider output interface
