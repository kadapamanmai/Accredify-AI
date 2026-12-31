
import streamlit as st
from pathlib import Path
import tempfile
import os

from src.document_processor import extract_pdf_pages, chunk_pages
from src.retriever import LocalRetriever
from src.ai_engine import answer_question
from src.config import DEFAULT_EMBEDDING_MODEL

st.set_page_config(
    page_title="Accredify AI",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Accredify AI")
st.caption(
    "Evidence-based academic accreditation assistant | "
    "Document intelligence powered by RAG"
)

# Sidebar settings
with st.sidebar:
    st.header("AI settings")

    embedding_model = st.text_input(
        "Embedding model",
        value=DEFAULT_EMBEDDING_MODEL
    )

    top_k = st.slider(
        "Retrieved passages (top-k)",
        min_value=1,
        max_value=8,
        value=3
    )

    st.markdown("---")
    st.markdown("**Privacy and processing**")

    st.write(
        "PDF extraction, embeddings and document retrieval "
        "are performed by the application server."
    )

    st.write(
        "Answer generation uses the Gemini API. "
        "Relevant document passages are sent to Google "
        "for generating evidence-based answers."
    )

    st.caption(
        "An internet connection and a configured Gemini API key "
        "are required for answer generation."
    )

# Session state
if "retriever" not in st.session_state:
    st.session_state.retriever = None

if "document_name" not in st.session_state:
    st.session_state.document_name = None

if "page_count" not in st.session_state:
    st.session_state.page_count = 0

# Main layout
left, right = st.columns([1, 1])

with left:
    st.subheader("1. Add an accreditation document")

    uploaded = st.file_uploader(
        "Upload a public PDF",
        type=["pdf"]
    )

    if uploaded is not None:

        if st.button("Process document", type="primary"):

            with st.spinner(
                "Extracting pages and building the document index..."
            ):

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".pdf"
                ) as tmp:

                    tmp.write(uploaded.getvalue())
                    pdf_path = tmp.name

                try:
                    pages = extract_pdf_pages(pdf_path)

                    if len(pages) < 1:
                        st.error(
                            "No selectable text was found. "
                            "OCR is not included in this version."
                        )

                    else:
                        chunks = chunk_pages(pages)

                        retriever = LocalRetriever(embedding_model)
                        retriever.build(chunks)

                        st.session_state.retriever = retriever
                        st.session_state.document_name = uploaded.name
                        st.session_state.page_count = len(pages)

                        st.success(
                            f"Successfully indexed {len(pages)} pages "
                            f"into {len(chunks)} searchable passages."
                        )

                        if len(pages) < 40:
                            st.warning(
                                "The assignment requires a document "
                                "of at least 40 pages."
                            )

                except Exception as e:
                    st.error(f"Document processing failed: {e}")

                finally:
                    try:
                        os.unlink(pdf_path)
                    except OSError:
                        pass

with right:
    st.subheader("2. Document status")

    if st.session_state.retriever:

        st.success("Document indexed and ready")

        st.write(
            f"**File:** {st.session_state.document_name}"
        )

        st.write(
            f"**Pages extracted:** {st.session_state.page_count}"
        )

        st.write(
            f"**Embedding model:** {embedding_model}"
        )

    else:
        st.info(
            "Upload a PDF and select Process document to begin."
        )

    st.caption(
        "Upload a public university accreditation manual, "
        "syllabus or institutional policy document."
    )

# Question answering
st.markdown("---")
st.subheader("3. Ask Accredify AI")

question = st.text_area(
    "Enter a question about the uploaded document",
    placeholder="Example: What evidence does the document describe for research and innovation?"
)

ask = st.button(
    "Find evidence and answer",
    disabled=st.session_state.retriever is None,
    type="primary"
)

if ask:

    if not question.strip():
        st.warning("Enter a question first.")

    else:

        with st.spinner(
            "Searching document passages and generating an answer..."
        ):

            try:
                result = answer_question(
                    question=question,
                    retriever=st.session_state.retriever,
                    top_k=top_k
                )

                st.markdown("### Answer")

                if result["abstained"]:
                    st.warning(result["answer"])
                else:
                    st.write(result["answer"])

                st.markdown("### Evidence used")

                for i, item in enumerate(
                    result["sources"],
                    start=1
                ):

                    with st.expander(
                        f"Source {i} — Page {item['page']} | "
                        f"Relevance {item['score']:.3f}",
                        expanded=(i == 1)
                    ):

                        st.write(item["text"])

                        st.caption(
                            f"{st.session_state.document_name} "
                            f"· Page {item['page']}"
                        )

                st.caption(
                    f"Retrieval + generation time: "
                    f"{result['elapsed_seconds']:.2f} seconds"
                )

            except Exception:
                st.error(
                    "Something went wrong while processing your question. "
                    "Please check the application logs and try again."
                )

st.markdown("---")

st.caption(
    "Accredify AI is a prototype decision-support tool. "
    "It does not issue accreditation decisions or replace "
    "official institutional review."
)
