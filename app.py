import streamlit as st
from pathlib import Path
import tempfile
import os

from src.document_processor import extract_pdf_pages, chunk_pages
from src.retriever import LocalRetriever
from src.ai_engine import answer_question
from src.config import DEFAULT_MODEL, DEFAULT_EMBEDDING_MODEL

st.set_page_config(page_title="Accredify AI", page_icon="🎓", layout="wide")

st.title("🎓 Accredify AI")
st.caption("Evidence-based academic accreditation assistant | Local-first document intelligence")

with st.sidebar:
    st.header("Local AI settings")
    model = st.text_input("Ollama model", value=DEFAULT_MODEL)
    embedding_model = st.text_input("Embedding model", value=DEFAULT_EMBEDDING_MODEL)
    top_k = st.slider("Retrieved passages (top-k)", min_value=1, max_value=8, value=3)
    st.markdown("---")
    st.markdown("**Privacy mode**")
    st.write("PDF extraction, embeddings, retrieval and answer generation run on this device after the models are downloaded.")
    st.caption("No paid API key is used. Model downloads require an internet connection.")

if "retriever" not in st.session_state:
    st.session_state.retriever = None
if "document_name" not in st.session_state:
    st.session_state.document_name = None
if "page_count" not in st.session_state:
    st.session_state.page_count = 0

left, right = st.columns([1, 1])
with left:
    st.subheader("1. Add an accreditation document")
    uploaded = st.file_uploader("Upload a public PDF (at least 40 pages for the assignment)", type=["pdf"])
    if uploaded is not None:
        if st.button("Process document", type="primary"):
            with st.spinner("Extracting pages and building the local search index..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(uploaded.getvalue())
                    pdf_path = tmp.name
                try:
                    pages = extract_pdf_pages(pdf_path)
                    if len(pages) < 1:
                        st.error("No selectable text was found. This PDF may be scanned; OCR is not included in this version.")
                    else:
                        chunks = chunk_pages(pages)
                        retriever = LocalRetriever(embedding_model)
                        retriever.build(chunks)
                        st.session_state.retriever = retriever
                        st.session_state.document_name = uploaded.name
                        st.session_state.page_count = len(pages)
                        st.success(f"Indexed {len(pages)} pages into {len(chunks)} searchable passages.")
                        if len(pages) < 40:
                            st.warning("The assignment requires a public document of at least 40 pages. Upload a longer document before final submission.")
                except Exception as e:
                    st.exception(e)
                finally:
                    try:
                        os.unlink(pdf_path)
                    except OSError:
                        pass

with right:
    st.subheader("2. Document status")
    if st.session_state.retriever:
        st.success("Document indexed and ready")
        st.write(f"**File:** {st.session_state.document_name}")
        st.write(f"**Pages extracted:** {st.session_state.page_count}")
        st.write(f"**Embedding model:** {embedding_model}")
    else:
        st.info("Upload a PDF and select Process document to begin.")
    st.caption("Tip: use a public university accreditation manual, syllabus or institutional policy document.")

st.markdown("---")
st.subheader("3. Ask Accredify AI")
question = st.text_area("Enter a question about the uploaded document", placeholder="Example: What evidence does the document describe for research and innovation?")
ask = st.button("Find evidence and answer", disabled=st.session_state.retriever is None, type="primary")

if ask:
    if not question.strip():
        st.warning("Enter a question first.")
    else:
        with st.spinner("Searching local passages and generating an answer..."):
            try:
                result = answer_question(
                    question=question,
                    retriever=st.session_state.retriever,
                    model=model,
                    top_k=top_k,
                )
                st.markdown("### Answer")
                if result["abstained"]:
                    st.warning(result["answer"])
                else:
                    st.write(result["answer"])
                st.markdown("### Evidence used")
                for i, item in enumerate(result["sources"], start=1):
                    with st.expander(f"Source {i} — page {item['page']} | relevance {item['score']:.3f}", expanded=(i == 1)):
                        st.write(item["text"])
                        st.caption(f"{st.session_state.document_name} · Page {item['page']}")
                st.caption(f"Retrieval + generation time: {result['elapsed_seconds']:.2f} seconds")
            except Exception as e:
                st.error("The local model could not complete the request. Check that Ollama is running and the selected model is installed.")
                st.exception(e)

st.markdown("---")
st.caption("Accredify AI is a prototype decision-support tool. It does not issue accreditation decisions or replace official institutional review.")
