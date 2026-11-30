# CLAUDE.md — DocuMind

## Project
DocuMind is a RAG chatbot for PDFs. You ask a question in Bangla or English, and it answers in the same language and cites the source pages.
It's a portfolio project for AI/ML internship applications.

## Stack
- Python 3.14 in `venv/`
- LangChain (`langchain-core`, `langchain-text-splitters`, `langchain-google-genai`, `langchain-chroma`). Do not use `langchain-community`.
- Gemini API (free tier). Key `GOOGLE_API_KEY` is loaded from `.env` via `python-dotenv`
  - Chat model: `gemini-3.5-flash-lite`
  - Embeddings: `models/gemini-embedding-001`
- ChromaDB (persistent, `chroma_db/`, collection `documind`)
- pypdf for PDF text extraction
- Streamlit for the UI (`app.py`)

## Files
- `config.py`: the only place for settings (models, `CHUNK_SIZE=1000`, `CHUNK_OVERLAP=200`, `CHROMA_DIR`, `TOP_K=4`, `MAX_RETRIES=2`)
- `ingest.py`: `load_pdf()` gives one Document per non-empty page with metadata `source` and `page_number` (1-based). `split_docs()` splits on paragraphs, lines, `।` / `. `, then words.
- `store.py`: `get_store()` opens Chroma. `add_pdf()` chunks, embeds and stores a PDF with stable IDs `{source}-{i}`, so re-running a PDF updates it instead of making duplicates. `list_sources()` returns `{filename: chunk_count}` from stored metadata (no API calls).
- `rag.py`: `answer(question, source=None)` returns `(answer_text, sorted_pages)`. It retrieves `TOP_K` chunks (only from `source` if given), tags them with their pages, and uses a prompt that only allows answers from the context and in the question's language, with inline `(p. N)` citations. The chat model uses `max_retries=MAX_RETRIES` (total attempts).
- `app.py`: Streamlit UI. The sidebar uploads a PDF to `data/` and indexes it. The PDF list starts from `list_sources()`, so a reload doesn't force re-indexing. Chat searches only the selected PDF, keeps a history per PDF, and shows source pages. `show_error()` turns Gemini 429 and 500/503/504 errors into friendly messages by following the exception's `__cause__` chain to the google-genai error's `.code`.
- `scripts/take_screenshots.py`: Playwright script for the README images in `docs/screenshots/`. It needs a running app, and its dev dependency is in `requirements-dev.txt`. Each question costs 1 embedding + 1 chat call.
- Embedding retries are left at the library default, which is one attempt with no retries. The embeddings class has no retry setting, so this is intentional.

CLI checks:
- `python ingest.py data/file.pdf`
- `python store.py data/file.pdf "question"`
- `python rag.py "question"` (searches all PDFs)
- `streamlit run app.py`

## Build steps and status
1. Setup: done
2. Ingest (`ingest.py`): done
3. Store (`store.py`): done
4. RAG (`rag.py`): done
5. Streamlit UI (`app.py`): done
6. README + push to GitHub: done, public at https://github.com/abs-rio09/DocuMind

Later, maybe: a Re-index button for a changed PDF with the same name (skipped for now).

## Rules
- Do one small step at a time, then stop and wait for my OK before continuing.
- Explain changes briefly, in English.
- Never commit `.env`, API keys, or `data/`.
- Never commit `chroma_db/`, `__pycache__/` or `venv/` (they're already in `.gitignore`).
- If a Gemini model gives a 404, list the available models with the google-genai client before changing `config.py`.
- If unsure, say so instead of guessing.
