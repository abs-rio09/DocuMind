"""Step 1 of RAG: read a PDF and split it into page-tagged chunks."""
import sys
from pathlib import Path
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import CHUNK_SIZE, CHUNK_OVERLAP


def load_pdf(pdf_path: str) -> list[Document]:
    """Return one Document per non-empty page, tagged with source + page."""
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF not found: {path}")

    reader = PdfReader(path)
    docs = []
    for i, page in enumerate(reader.pages):          # i is 0-based
        text = (page.extract_text() or "").strip()
        if text:                                      # skip blank/scanned pages
            docs.append(Document(
                page_content=text,
                metadata={"source": path.name, "page_number": i + 1},
            ))
    return docs


def split_docs(docs: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        # paragraph -> line -> sentence (English '.' and Bangla '।') -> word
        separators=["\n\n", "\n", "।", ". ", " ", ""],
    )
    return splitter.split_documents(docs)   # metadata is copied to each chunk


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python ingest.py data/yourfile.pdf")

    pages = load_pdf(sys.argv[1])
    if not pages:
        sys.exit("No text found — the PDF may be scanned images.")
    chunks = split_docs(pages)

    print(f"Pages with text: {len(pages)}")
    print(f"Chunks         : {len(chunks)}")
    print("\n--- First chunk ---")
    print(chunks[0].metadata)
    print(chunks[0].page_content[:400])
