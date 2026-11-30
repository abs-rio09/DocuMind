# DocuMind

[![Python 3.14](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C?logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20store-FF6446)](https://www.trychroma.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Chat with your PDFs in Bangla or English, and get answers that cite their source pages.**

| Upload and index | English answer with sources | Bangla answer with sources |
|:---:|:---:|:---:|
| ![Upload and index a PDF](docs/screenshots/upload.png) | ![English question and answer](docs/screenshots/answer-english.png) | ![Bangla question and answer](docs/screenshots/answer-bangla.png) |

DocuMind is a Retrieval-Augmented Generation (RAG) chatbot. Upload a PDF and ask questions about it. DocuMind finds the most relevant passages and answers **only from the document**, in the same language you asked in. Every answer lists the pages it came from, so you can check it.

## Features

- **Bangla + English:** ask in either language and get the answer in the same language. Chunking also splits on the Bangla sentence mark `।`.
- **Source pages:** answers cite pages inline, like `(p. 3)`, and list them under the answer.
- **Grounded answers:** if the answer isn't in the PDF, DocuMind says so instead of making something up.
- **Multiple PDFs:** pick any indexed PDF, and questions search only that PDF. Each PDF keeps its own chat history.
- **Persistent index:** embeddings are stored in ChromaDB, so PDFs stay indexed after a restart. Re-indexing the same file updates it instead of duplicating it.
- **Friendly errors:** Gemini rate limits (429) and busy servers (503) show a clear message instead of a crash.

## How it works

```mermaid
flowchart LR
    subgraph Indexing
        A[PDF] --> B[pypdf<br/>text per page]
        B --> C[Chunks<br/>1000 chars, 200 overlap]
        C --> D[Gemini embeddings]
        D --> E[(ChromaDB<br/>source + page metadata)]
    end
    subgraph Answering
        Q[Question] --> F[Embed question]
        F --> G[Top-4 chunks<br/>from the selected PDF]
        E --> G
        G --> H[Gemini chat model<br/>answer only from context]
        H --> I[Answer + source pages]
    end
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

## Usage

**Web app:**

```bash
streamlit run app.py
```

1. Open http://localhost:8501.
2. Upload a PDF in the sidebar and click **Index PDF**.
3. Pick the PDF under **Ask about** and type a question in Bangla or English.

**Command-line checks (optional):**

```bash
python ingest.py data/file.pdf                 # show pages and chunks
python store.py data/file.pdf "test question"  # index a PDF + similarity search
python rag.py "your question"                  # answer from all indexed PDFs
```

## Project structure

```
DocuMind/
├── app.py               # Streamlit UI: upload, index, chat, friendly errors
├── rag.py               # Retrieval + Gemini answer with source pages
├── store.py             # Gemini embeddings + ChromaDB store
├── ingest.py            # PDF loading and page-tagged chunking
├── config.py            # All settings: models, chunk size, top-k, retries
├── requirements.txt     # Runtime dependencies
├── requirements-dev.txt # Dev tools (Playwright, used for screenshots)
├── scripts/
│   └── take_screenshots.py  # Regenerates docs/screenshots with Playwright
├── .env.example         # Template for your API key
├── docs/screenshots/    # README images
├── data/                # Uploaded PDFs (git-ignored)
└── chroma_db/           # Vector database (git-ignored)
```

## Limitations

- Scanned (image-only) PDFs aren't supported, because there's no OCR yet.
- The Gemini free tier has rate limits. If you hit one, wait a minute and try again.
- Re-uploading a changed PDF with the same name doesn't re-index it. Rename the file instead.

## Future work

- **OCR for scanned PDFs**, so image-only pages can be read too.
- **Re-index button** to refresh a PDF that changed but kept the same name.
- **Deployment** to a public demo, for example Streamlit Community Cloud.

## License

[MIT](LICENSE)

## Author

**Abu Bakkar Siddik**, [@abs-rio09](https://github.com/abs-rio09)

Built as a portfolio project for AI/ML internship applications.
