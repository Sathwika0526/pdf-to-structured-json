"""
PDF-to-Structured-JSON Pipeline
Extracts text from product manual PDFs and converts to structured JSON using Claude AI.
"""

import json
import argparse
import sys
from pathlib import Path
import pdfplumber
from anthropic import Anthropic
from pydantic import BaseModel, ValidationError
from typing import Optional
import pandas as pd

# ── Pydantic schema ────────────────────────────────────────────────────────────

class ProductAttributes(BaseModel):
    product_name: Optional[str] = None
    model_number: Optional[str] = None
    key_specifications: Optional[list[str]] = None
    compatibility: Optional[list[str]] = None
    price_range: Optional[str] = None
    category: Optional[str] = None
    chunk_index: int = 0

# ── PDF extraction ─────────────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract all text from a PDF using pdfplumber."""
    text_pages = []
    with pdfplumber.open(pdf_path) as pdf:
        print(f"  📄 PDF loaded — {len(pdf.pages)} pages")
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                text_pages.append(f"[Page {i+1}]\n{page_text}")
    return "\n\n".join(text_pages)


def chunk_text(text: str, chunk_size: int = 2000) -> list[str]:
    """Split text into ~2,000-character chunks at paragraph boundaries."""
    paragraphs = text.split("\n\n")
    chunks, current = [], ""
    for para in paragraphs:
        if len(current) + len(para) > chunk_size and current:
            chunks.append(current.strip())
            current = para
        else:
            current += "\n\n" + para
    if current.strip():
        chunks.append(current.strip())
    return chunks

# ── LLM extraction ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a precise data extraction assistant.
Your sole job is to read product manual text and return a JSON object — nothing else.
Always return valid JSON. Use null for any field you cannot find."""

EXTRACTION_PROMPT = """Extract the following attributes from this product manual section and return as JSON:
- product_name
- model_number
- key_specifications (list of strings)
- compatibility (list of strings)
- price_range
- category

Return ONLY valid JSON. If a field is missing, use null.

Manual text:
{chunk}"""


def extract_attributes_from_chunk(client: Anthropic, chunk: str, chunk_index: int) -> Optional[ProductAttributes]:
    """Send a text chunk to Claude and parse the structured response."""
    try:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": EXTRACTION_PROMPT.format(chunk=chunk)}
            ]
        )
        raw = response.content[0].text.strip()

        # Strip markdown fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()

        data = json.loads(raw)
        data["chunk_index"] = chunk_index
        return ProductAttributes(**data)

    except (json.JSONDecodeError, ValidationError) as e:
        print(f"  ⚠️  Chunk {chunk_index} validation error: {e}")
        return None
    except Exception as e:
        print(f"  ❌  Chunk {chunk_index} API error: {e}")
        return None

# ── Deduplication / merge ──────────────────────────────────────────────────────

def merge_results(results: list[ProductAttributes]) -> dict:
    """Merge all chunk results into a single consolidated product record."""
    merged = {
        "product_name": None,
        "model_number": None,
        "key_specifications": [],
        "compatibility": [],
        "price_range": None,
        "category": None,
        "source_chunks": len(results),
    }
    for r in results:
        if r.product_name and not merged["product_name"]:
            merged["product_name"] = r.product_name
        if r.model_number and not merged["model_number"]:
            merged["model_number"] = r.model_number
        if r.price_range and not merged["price_range"]:
            merged["price_range"] = r.price_range
        if r.category and not merged["category"]:
            merged["category"] = r.category
        if r.key_specifications:
            merged["key_specifications"].extend(r.key_specifications)
        if r.compatibility:
            merged["compatibility"].extend(r.compatibility)

    # Deduplicate lists
    merged["key_specifications"] = list(dict.fromkeys(merged["key_specifications"]))
    merged["compatibility"] = list(dict.fromkeys(merged["compatibility"]))
    return merged

# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="PDF → Structured JSON Pipeline")
    parser.add_argument("pdf", help="Path to the product manual PDF")
    parser.add_argument("--output", default="output.json", help="Output JSON file (default: output.json)")
    parser.add_argument("--csv", action="store_true", help="Also export a CSV file")
    parser.add_argument("--chunk-size", type=int, default=2000, help="Characters per chunk (default: 2000)")
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        print(f"❌  File not found: {pdf_path}")
        sys.exit(1)

    print(f"\n🚀  PDF-to-Structured-JSON Pipeline")
    print(f"{'─'*45}")
    print(f"  Input : {pdf_path.name}")
    print(f"  Output: {args.output}")

    # Step 1 — Extract text
    print("\n[1/4] Extracting text from PDF...")
    raw_text = extract_text_from_pdf(str(pdf_path))
    print(f"  ✅  Extracted {len(raw_text):,} characters")

    # Step 2 — Chunk
    print(f"\n[2/4] Chunking text (~{args.chunk_size} chars/chunk)...")
    chunks = chunk_text(raw_text, args.chunk_size)
    print(f"  ✅  {len(chunks)} chunks created")

    # Step 3 — LLM extraction
    print(f"\n[3/4] Sending chunks to Claude API...")
    client = Anthropic()
    results = []
    for i, chunk in enumerate(chunks):
        print(f"  → Chunk {i+1}/{len(chunks)}...", end=" ", flush=True)
        result = extract_attributes_from_chunk(client, chunk, i)
        if result:
            results.append(result)
            print("✅")
        else:
            print("⚠️  skipped")

    if not results:
        print("❌  No structured data extracted. Check your PDF content.")
        sys.exit(1)

    # Step 4 — Merge and save
    print(f"\n[4/4] Merging {len(results)} results and saving...")
    merged = merge_results(results)

    # Save master JSON
    with open(args.output, "w") as f:
        json.dump(merged, f, indent=2)
    print(f"  ✅  JSON saved → {args.output}")

    # Save all-chunks JSON
    all_chunks_path = args.output.replace(".json", "_all_chunks.json")
    with open(all_chunks_path, "w") as f:
        json.dump([r.model_dump() for r in results], f, indent=2)
    print(f"  ✅  All chunks saved → {all_chunks_path}")

    # Optional CSV
    if args.csv:
        csv_path = args.output.replace(".json", ".csv")
        df = pd.DataFrame([r.model_dump() for r in results])
        df.to_csv(csv_path, index=False)
        print(f"  ✅  CSV saved → {csv_path}")

    print(f"\n{'─'*45}")
    print(f"✨  Done!  Product: {merged.get('product_name') or 'Unknown'}")
    print(f"          Model:   {merged.get('model_number') or 'Unknown'}")
    print(f"          Specs:   {len(merged['key_specifications'])} extracted")
    print(f"          Compat:  {len(merged['compatibility'])} items\n")


if __name__ == "__main__":
    main()
