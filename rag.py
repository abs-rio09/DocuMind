"""Step 4 of RAG: retrieve relevant chunks and answer with source pages."""
import sys
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from config import CHAT_MODEL, TOP_K, MAX_RETRIES
from store import get_store

load_dotenv()

PROMPT = """You are DocuMind, an assistant that answers questions about a PDF.
Rules:
- Use ONLY the context below. If the answer is not there, say you could not find it in the document.
- Reply in the same language as the question (Bangla or English).
- Cite pages inline like (p. 3).

Context:
{context}

Question: {question}
Answer:"""


def answer(question: str, source: str | None = None) -> tuple[str, list[int]]:
    """Return (answer_text, sorted unique source pages).

    If source is a PDF filename, search only that PDF's chunks.
    """
    where = {"source": source} if source else None
    docs = get_store().similarity_search(question, k=TOP_K, filter=where)
    if not docs:
        return "No documents indexed yet.", []

    # Tag each chunk with its page so the model can cite it
    context = "\n\n".join(
        f"[page {d.metadata['page_number']}]\n{d.page_content}" for d in docs
    )
    llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL, temperature=0, max_retries=MAX_RETRIES
    )
    reply = llm.invoke(PROMPT.format(context=context, question=question))

    pages = sorted({d.metadata["page_number"] for d in docs})
    return reply.text, pages


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Usage: python rag.py "your question"')
    text, pages = answer(sys.argv[1])
    print(text)
    print(f"\nSources: pages {pages}")
