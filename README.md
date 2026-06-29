# pdf-to-structured-json

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Anthropic](https://img.shields.io/badge/Claude-API-D97757?logo=anthropic&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)
![pdfplumber](https://img.shields.io/badge/pdfplumber-PDF%20Extraction-4A90D9)
![License](https://img.shields.io/badge/License-MIT-green)

A Python pipeline that takes a **messy product manual PDF** → extracts raw text → sends chunked sections to the Claude AI API → validates and outputs clean structured JSON with product attributes. Built to answer the interview question: *"How would you convert a 50-page camera equipment manual into a searchable database?"*

---

## Pipeline Flow

```
📄 PDF Manual
     │
     ▼
[pdfplumber]  ──── extract raw text (page by page)
     │
     ▼
[Chunker]  ──── split into ~2,000-char sections
     │
     ▼
[Claude API]  ──── structured extraction prompt per chunk
     │
     ▼
[Pydantic]  ──── validate & enforce schema
     │
     ▼
[Merge]  ──── deduplicate & consolidate all chunks
     │
     ▼
✅ output.json  +  output_all_chunks.json  (+optional .csv)
```

---

## Input → Output Example

**Input — raw PDF text (messy):**
```
[Page 2]
TECHNICAL SPECIFICATIONS

Sensor: 45.0 MP Full-Frame CMOS
ISO Range: 100-51200 (expandable to 50-102400)
Shutter Speed: 1/8000 to 30 sec, Bulb
Continuous Shooting: Up to 20 fps (electronic shutter)
Video: 8K RAW (up to 29.97fps), 4K up to 120fps
...FCC ID: XXXX-EOSR5    IC: XXXX-EOSR5
...CAN ICES-3(B)/NMB-3(B) regulatory noise...
```

**Output — clean structured JSON:**
```json
{
  "product_name": "Canon EOS R5 Mirrorless Camera",
  "model_number": "EOS R5 / DS126781",
  "key_specifications": [
    "45.0 MP Full-Frame CMOS sensor",
    "ISO Range: 100-51200 (expandable to 50-102400)",
    "Video: 8K RAW up to 29.97fps, 4K up to 120fps",
    "8-stop In-Body Image Stabilization (IBIS)"
  ],
  "compatibility": [
    "Canon RF mount lenses (native)",
    "Canon EF/EF-S lenses via EF-EOS R adapter",
    "Wi-Fi 802.11ac 5GHz / 2.4GHz"
  ],
  "price_range": "$3,899.00 USD",
  "category": "Professional Mirrorless Camera",
  "source_chunks": 6
}
```

See [`sample_output.json`](sample_output.json) for the full result.

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set your Anthropic API key
cp .env.example .env        # then paste your key into .env
export ANTHROPIC_API_KEY=your_key_here

# 3. Run the pipeline
python pipeline.py your_manual.pdf --output output.json --csv
```

**Optional flags:**
```
--output output.json    Output file name (default: output.json)
--csv                   Also export a CSV of all chunks
--chunk-size 2000       Characters per chunk (default: 2000)
```

**Generate a sample test PDF (camera manual):**
```bash
python generate_sample_pdf.py
python pipeline.py sample_camera_manual.pdf --output output.json --csv
```

---

## Tech Stack

| Library | Purpose |
|---|---|
| `pdfplumber` | Text extraction from PDF pages |
| `anthropic` | Claude API — structured LLM extraction |
| `pydantic` v2 | Schema validation and type enforcement |
| `pandas` | Tabular CSV export |
| `reportlab` | Generates sample test PDFs |

**Optional OCR (scanned PDFs):**  
Uncomment `pytesseract` + `pdf2image` + `Pillow` in `requirements.txt` for image-based PDFs.

---

## Prompt Structure

```
Extract the following attributes from this product manual section
and return as JSON:
- product_name
- model_number
- key_specifications (list)
- compatibility (list)
- price_range
- category

Return ONLY valid JSON. If a field is missing, use null.

Manual text:
{chunk}
```

The pipeline chunks PDFs into ~2,000-character sections, sends each to Claude, validates with Pydantic, then merges all chunks into a single consolidated record.

---

## Interview Answer (50-page Camera Manual → Searchable DB)

**Libraries:** `pdfplumber` for text-based PDFs, `pytesseract` + `pdf2image` for scanned pages, `anthropic` Claude API for structured extraction, `Pydantic` for schema validation, `pandas` for tabular output.

**Process:** chunk the PDF into 2,000-token sections → send each chunk to the LLM with a schema-anchored prompt → validate output with Pydantic → append to master JSON/CSV → export as searchable database file.

---

## Project Structure

```
pdf-to-structured-json/
├── pipeline.py              # Main extraction pipeline
├── generate_sample_pdf.py   # Generates a sample camera manual PDF for testing
├── sample_output.json       # Example clean JSON output
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## License

MIT
