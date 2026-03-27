"""
PageIndex POC Demo
==================
Demonstrates page-level document indexing and retrieval using BM25 (no Vector DB).
"""

from src.page_index import PageIndex
from src.loader import load_text_pages

# 1. Load document pages
pages = load_text_pages("sample_data/aws_services.txt")
print(f"Loaded {len(pages)} pages from aws_services.txt\n")

# 2. Build the PageIndex
index = PageIndex()
index.add_pages(source="aws_services.txt", pages=pages)
print(f"Indexed {index.total_pages} pages\n")

# 3. Run sample queries
queries = [
    "serverless compute Lambda",
    "object storage S3 bucket",
    "generative AI foundation models",
    "NoSQL database scalability",
]

for query in queries:
    print(f"{'='*60}")
    print(f"Query: {query}")
    print(f"{'='*60}")
    results = index.search(query, top_k=2)
    for r in results:
        preview = r.content.strip()[:120].replace("\n", " ")
        print(f"  Page {r.page_number} | Score: {r.score:.4f} | {preview}...")
    print()
