# DocuMind

**Chat with your PDFs in Bangla or English, and get answers that cite their source pages.**

DocuMind is a Retrieval-Augmented Generation (RAG) chatbot. Upload a PDF and ask questions about it. DocuMind finds the most relevant passages and answers **only from the document**, in the same language you asked in. Every answer lists the pages it came from, so you can check it.

## Features

- **Bangla + English:** ask in either language and get the answer in the same language. Chunking also splits on the Bangla sentence mark `।`.
- **Source pages:** answers cite pages inline, like `(p. 3)`, and list them under the answer.
- **Grounded answers:** if the answer isn't in the PDF, DocuMind says so instead of making something up.
- **Multiple PDFs:** each indexed PDF can be selected, and questions search only that PDF. Each PDF keeps its own chat history.
- **Persistent index:** embeddings are stored in ChromaDB, so PDFs stay indexed after a restart. Re-indexing the same file updates it instead of duplicating it.
- **Friendly errors:** Gemini rate limits (429) and busy servers (503) show a clear message instead of a crash.

## Demo

Example questions (one in each language) about an indexed PDF:

| Language | Question |
|----------|----------|
| English  | *What is the main topic of this document?* |
| Bangla   | *এই ডকুমেন্টের মূল বিষয় কী?* |

DocuMind answers each question in the language it was asked in and shows the source pages under the answer, like `Sources: p. 2, p. 5`.

## How it works

```
PDF ──► pypdf (text per page) ──► chunk (1000 chars, 200 overlap)
     ──► Gemini embeddings ──► ChromaDB (with source + page metadata)

Question ──► embed ──► top-4 similar chunks (from the selected PDF)
         ──► Gemini chat model (answer only from context, cite pages)
         ──► answer + source pages
```

## Tech stack

| Part | Tool |
|------|------|
| Language | Python 3.14 |
| RAG framework | LangChain (`langchain-core`, `langchain-text-splitters`, `langchain-google-genai`, `langchain-chroma`) |
| Chat model | Google Gemini `gemini-3.5-flash-lite` (free tier) |
| Embeddings | Google Gemini `models/gemini-embedding-001` |
| Vector store | ChromaDB (persistent, local) |
| PDF parsing | pypdf |
| UI | Streamlit |

## Setup

You need Python 3.14 and a free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/abs-rio09/DocuMind.git
cd DocuMind

python3.14 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # then put your key in .env
```

`.env` should contain:

```
GOOGLE_API_KEY=your_key_here
```

`.env` is in `.gitignore`. Never commit your real key.

## How to run

**Web app:**

```bash
streamlit run app.py
```

Then open http://localhost:8501, upload a PDF in the sidebar, click **Index PDF**, and start asking questions.

**Command-line checks (optional):**

```bash
python ingest.py data/file.pdf                 # show pages and chunks
python store.py data/file.pdf "test question"  # index a PDF + similarity search
python rag.py "your question"                  # answer from all indexed PDFs
```

## Project structure

```
DocuMind/
├── app.py            # Streamlit UI: upload, index, chat, friendly errors
├── rag.py            # Retrieval + Gemini answer with source pages
├── store.py          # Gemini embeddings + ChromaDB store
├── ingest.py         # PDF loading and page-tagged chunking
├── config.py         # All settings: models, chunk size, top-k, retries
├── requirements.txt
├── .env.example      # Template for your API key
├── data/             # Uploaded PDFs (git-ignored)
└── chroma_db/        # Vector database (git-ignored)
```

## Screenshots

| Screen | Image |
|--------|-------|
| Upload and index a PDF | ![Upload and index](docs/screenshots/upload.png) |
| English question with source pages | ![English answer](docs/screenshots/answer-english.png) |
| Bangla question with source pages | ![Bangla answer](docs/screenshots/answer-bangla.png) |

## Limitations

- Scanned (image-only) PDFs aren't supported, because there's no OCR yet.
- The Gemini free tier has rate limits. If you hit one, wait a minute and try again.
- Re-uploading a changed PDF with the same name doesn't re-index it. Rename the file instead.

## Author

Built by [abs-rio09](https://github.com/abs-rio09) as a portfolio project for AI/ML internship applications.
