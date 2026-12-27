import fitz
from .config import CHUNK_SIZE, CHUNK_OVERLAP

def extract_pdf_pages(pdf_path: str):
    """Return non-empty PDF pages with 1-based page numbers."""
    doc = fitz.open(pdf_path)
    pages = []
    for page_number, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            pages.append({"page": page_number, "text": text})
    doc.close()
    return pages

def chunk_pages(pages, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split each page separately so page citations remain traceable."""
    chunks = []
    for page in pages:
        text = " ".join(page["text"].split())
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            passage = text[start:end].strip()
            if passage:
                chunks.append({"page": page["page"], "text": passage})
            if end >= len(text):
                break
            start = max(end - overlap, start + 1)
    return chunks
