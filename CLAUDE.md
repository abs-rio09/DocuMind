# CLAUDE.md — DocuMind

## Project
DocuMind is a RAG chatbot for PDFs. You ask a question in Bangla or English, and it answers in the same language and cites the source pages.
It's a portfolio project for AI/ML internship applications.

## Stack
- Python 3.14 in `venv/`
- LangChain (`langchain-core`, `langchain-text-splitters`, `langchain-google-genai`, `langchain-chroma`). Do not use `langchain-community`.
- Gemini API (free tier). Key `GOOGLE_API_KEY` is loaded from `.env` via `python-dotenv`
  - Chat model: `gemini-3.8-flash`
  - Embeddings: `models/gemini-embedding-001`
- ChromaDB (persistent, `chroma_db/`, collection `documind`)
- pypdf for PDF text extraction
- Streamlit for the UI (not built yet)

## Files
- `config.py`: the only place for settings (models, `CHUNK_SIZE=1000`, `CHUNK_OVERLAP=200`, `CHROMA_DIR`, `TOP_K=4`)
- `ingest.py`: `load_pdf()` gives one Document per non-empty page with metadata `source` and `page_number` (1-based). `split_docs()` splits on paragraphs, lines, `।` / `. `, then words.
- `store.py`: `get_store()` opens Chroma. `add_pdf()` chunks, embeds and stores a PDF with stable IDs `{source}-{i}`, so re-running a PDF updates it instead of making duplicates.
- `rag.py`: `answer(question)` returns `(answer_text, sorted_pages)`. It retrieves `TOP_K` chunks, tags them with their pages, and uses a prompt that only allows answers from the context and in the question's language, with inline `(p. N)` citations.

CLI checks:
- `python ingest.py data/file.pdf`
- `python store.py data/file.pdf "question"`
- `python rag.py "question"`

## Build steps and status
1. Setup: done
2. Ingest (`ingest.py`): done
3. Store (`store.py`): done
4. RAG (`rag.py`): done
5. Streamlit UI: next
6. README + push to GitHub (`abs-rio09`)

## Rules
- Do one small step at a time, then stop and wait for my OK before continuing.
- Explain changes briefly, in English.
- Never commit `.env`, API keys, or `data/`.
- Never commit `chroma_db/`, `__pycache__/` or `venv/` (they're already in `.gitignore`).
- If a Gemini model gives a 404, list the available models with the google-genai client before changing `config.py`.
- If unsure, say so instead of guessing.
