"""Step 5 of DocuMind: Streamlit UI to upload, index and chat with a PDF."""
from pathlib import Path
import streamlit as st
from google.genai import errors as genai_errors
from store import add_pdf, list_sources
from rag import answer

DATA_DIR = Path("data")

st.set_page_config(page_title="DocuMind", page_icon="📄")
st.title("📄 DocuMind")
st.caption("Ask questions about a PDF in Bangla or English.")


def gemini_status(e: BaseException | None) -> int | None:
    """Find the HTTP status code of a Gemini error.

    LangChain wraps Gemini errors, so follow the chain of causes until we
    reach the original google-genai error, which carries .code.
    """
    while e is not None:
        if isinstance(e, genai_errors.APIError):
            return e.code
        e = e.__cause__ or e.__context__
    return None


def show_error(e: Exception) -> None:
    """Show a friendly message instead of a traceback."""
    code = gemini_status(e)
    if code == 429:
        st.warning("Gemini's free-tier limit was reached. Wait about a minute and try again.",
                   icon=":material/hourglass_top:")
    elif code in (500, 503, 504):
        st.warning("Gemini is busy right now. Please try again in a moment.",
                   icon=":material/cloud_off:")
    else:
        st.error("Something went wrong. Please try again.", icon=":material/error:")
        with st.expander("Details"):
            st.code(f"{type(e).__name__}: {e}")


# Streamlit reruns this script on every click, so keep state in session_state
if "indexed" not in st.session_state:
    # filename -> number of chunks; start from PDFs already in Chroma so a
    # page reload doesn't force re-indexing (reads metadata, no API calls)
    st.session_state.indexed = list_sources()
if "chats" not in st.session_state:
    st.session_state.chats = {}     # filename -> list of chat messages

def select_uploaded() -> None:
    """When a PDF that is already indexed is uploaded, switch the dropdown to it.

    Runs as a callback (before the script reruns), so it may set the
    dropdown's value before the dropdown is drawn.
    """
    f = st.session_state.get("pdf_upload")
    if f is not None and Path(f.name).name in st.session_state.indexed:
        st.session_state.selected_pdf = Path(f.name).name


with st.sidebar:
    st.header("Upload a PDF")
    uploaded = st.file_uploader("Choose a PDF", type="pdf", key="pdf_upload",
                                on_change=select_uploaded)

    if uploaded is not None:
        name = Path(uploaded.name).name   # drop any folder parts from the name
        if name in st.session_state.indexed:
            st.success(f"{name} is indexed ({st.session_state.indexed[name]} chunks).")
        elif st.button("Index PDF", type="primary"):
            DATA_DIR.mkdir(exist_ok=True)
            path = DATA_DIR / name
            path.write_bytes(uploaded.getvalue())   # add_pdf() needs a file path
            try:
                with st.spinner(f"Reading and embedding {name}..."):
                    n = add_pdf(str(path))
            except ValueError as e:                 # no text, e.g. a scanned PDF
                st.warning(str(e))
            except Exception as e:                  # Gemini 429/503 etc.
                show_error(e)
            else:
                st.session_state.indexed[name] = n
                st.session_state.selected_pdf = name   # switch to the new PDF
                st.rerun()                             # redraw to show it

    if st.session_state.indexed:
        st.header("Ask about")
        st.selectbox("PDF to search", list(st.session_state.indexed), key="selected_pdf")

selected = st.session_state.get("selected_pdf")
if not selected:
    st.info("Upload a PDF in the sidebar and click **Index PDF** to start.")
    st.stop()

# Each PDF has its own chat history
messages = st.session_state.chats.setdefault(selected, [])


def show_sources(pages: list[int]) -> None:
    if pages:
        st.caption("Sources: " + ", ".join(f"p. {p}" for p in pages))


for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        show_sources(msg.get("pages", []))

if question := st.chat_input(f"Ask about {selected}", submit_mode="disable"):
    messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the PDF..."):
                text, pages = answer(question, source=selected)   # only this PDF
        except Exception as e:
            show_error(e)
            messages.pop()   # drop the unanswered question; the user can ask again
        else:
            st.markdown(text)
            show_sources(pages)
            messages.append({"role": "assistant", "content": text, "pages": pages})
