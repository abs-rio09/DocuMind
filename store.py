"""Step 3 of RAG: embed chunks with Gemini and store them in ChromaDB."""
import sys
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from config import EMBED_MODEL, CHROMA_DIR
from ingest import load_pdf, split_docs

load_dotenv()  # reads GOOGLE_API_KEY from .env


def get_store() -> Chroma:
    """Open (or create) the persistent Chroma collection."""
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL)
    return Chroma(
        collection_name="documind",
        embedding_function=embeddings,
        persist_directory=CHROMA_DIR,
    )


def add_pdf(pdf_path: str) -> int:
    """Load, chunk, embed and store one PDF. Returns number of chunks."""
    pages = load_pdf(pdf_path)
    if not pages:
        raise ValueError("No text found — the PDF may be scanned images.")
    chunks = split_docs(pages)
    # Stable IDs: re-running on the same PDF updates instead of duplicating
    ids = [f"{c.metadata['source']}-{i}" for i, c in enumerate(chunks)]
    get_store().add_documents(chunks, ids=ids)
    return len(chunks)


def list_sources() -> dict[str, int]:
    """Return {pdf filename: chunk count} for every PDF already in the store.

    Reads stored metadata only, so it makes no Gemini API calls.
    """
    counts: dict[str, int] = {}
    for meta in get_store().get(include=["metadatas"])["metadatas"]:
        counts[meta["source"]] = counts.get(meta["source"], 0) + 1
    return counts


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit('Usage: python store.py data/file.pdf "test question"')

    n = add_pdf(sys.argv[1])
    print(f"Stored {n} chunks in {CHROMA_DIR}/\n")

    results = get_store().similarity_search(sys.argv[2], k=3)
    for r in results:
        print(f"[page {r.metadata['page_number']}] {r.page_content[:120]!r}")
