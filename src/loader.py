"""Utility to load documents page-by-page."""

from PyPDF2 import PdfReader


def load_pdf_pages(filepath: str) -> list[str]:
    """Extract text from each page of a PDF file."""
    reader = PdfReader(filepath)
    return [page.extract_text() or "" for page in reader.pages]


def load_text_pages(filepath: str, page_delimiter: str = "\n---\n") -> list[str]:
    """Load a text file split into pages by a delimiter."""
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read().split(page_delimiter)
