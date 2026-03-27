"""
PageIndex: Page-level document indexing and retrieval without Vector DB.
Uses BM25 (keyword-based ranking) to search across individual pages.
"""

import re
from dataclasses import dataclass
from rank_bm25 import BM25Okapi


@dataclass
class PageResult:
    source: str
    page_number: int
    content: str
    score: float


class PageIndex:
    """Indexes documents at page-level granularity and retrieves relevant pages using BM25."""

    def __init__(self):
        self._pages: list[dict] = []
        self._tokenized_corpus: list[list[str]] = []
        self._index: BM25Okapi | None = None

    def _tokenize(self, text: str) -> list[str]:
        return re.findall(r"\w+", text.lower())

    def add_pages(self, source: str, pages: list[str]):
        """Add pages from a document. Each item in `pages` is the text of one page."""
        for i, text in enumerate(pages):
            self._pages.append({"source": source, "page": i + 1, "content": text})
            self._tokenized_corpus.append(self._tokenize(text))
        self._index = BM25Okapi(self._tokenized_corpus)

    def search(self, query: str, top_k: int = 3) -> list[PageResult]:
        """Search indexed pages and return top-k most relevant pages."""
        if not self._index:
            return []
        scores = self._index.get_scores(self._tokenize(query))
        ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:top_k]
        return [
            PageResult(
                source=self._pages[idx]["source"],
                page_number=self._pages[idx]["page"],
                content=self._pages[idx]["content"],
                score=round(score, 4),
            )
            for idx, score in ranked
            if score > 0
        ]

    @property
    def total_pages(self) -> int:
        return len(self._pages)
