"""Marine survey PDF ingestion -> chunks ready for a RAG knowledge base.

Uses PyMuPDF when available; falls back to a bundled sample so the demo runs
with zero dependencies. Real surveys are often scanned -> an OCR hook is shown.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

SAMPLE_SURVEY = """
CONDITION SURVEY - 2016 Beneteau Oceanis 45
Hull: GRP, moderate osmosis blistering noted on port topsides, minor.
Rigging: Standing rigging original, age approx 9 years. Replacement advised.
Engine: Yanmar 4JH57, 1,820 hours. Compression within spec.
Electronics: B&G chartplotter (2019), AIS transponder fitted.
Recommendation: Address rigging within 12 months. Budget hull blister repair.
""".strip()


@dataclass
class Chunk:
    source: str
    page: int
    text: str


def _chunk_text(text: str, source: str, page: int, size: int = 240) -> List[Chunk]:
    """Split text into overlapping-ish sentence-aware chunks for embedding."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks, buf = [], ""
    for s in sentences:
        if len(buf) + len(s) > size and buf:
            chunks.append(Chunk(source, page, buf.strip()))
            buf = s
        else:
            buf = f"{buf} {s}".strip()
    if buf:
        chunks.append(Chunk(source, page, buf.strip()))
    return chunks


def ingest(pdf_path: str | None = None) -> List[Chunk]:
    """Return RAG-ready chunks from a survey PDF (or the bundled sample)."""
    if pdf_path:
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise SystemExit("Install PyMuPDF to ingest real PDFs: pip install pymupdf")
        doc = fitz.open(pdf_path)
        out: List[Chunk] = []
        for i, page in enumerate(doc, start=1):
            text = page.get_text().strip()
            # Scanned page with no text layer -> OCR hook would go here
            # (e.g. pytesseract on page.get_pixmap()).
            if text:
                out.extend(_chunk_text(text, pdf_path, i))
        return out
    return _chunk_text(SAMPLE_SURVEY, "sample_survey.pdf", 1)


if __name__ == "__main__":
    import sys
    chunks = ingest(sys.argv[1] if len(sys.argv) > 1 else None)
    print(f"{len(chunks)} chunks ingested\n")
    for c in chunks:
        print(f"[{c.source} p{c.page}] {c.text}")
