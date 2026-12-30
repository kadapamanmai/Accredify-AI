
import time
import os
import streamlit as st
from google import genai
from .config import MIN_RELEVANCE_SCORE


def answer_question(question, retriever, model=None, top_k=3):
    start = time.perf_counter()

    sources = retriever.search(question, top_k=top_k)

    if not sources or sources[0]["score"] < MIN_RELEVANCE_SCORE:
        return {
            "answer": "I could not find sufficiently relevant evidence in the uploaded document. I cannot answer this reliably from the available source.",
            "sources": sources,
            "abstained": True,
            "elapsed_seconds": time.perf_counter() - start,
        }

    context = "\n\n".join(
        f"[SOURCE {i}; PAGE {item['page']}]\n{item['text']}"
        for i, item in enumerate(sources, start=1)
    )

    prompt = f"""You are Accredify AI, a careful academic document assistant.
Answer the user's question using ONLY the source passages below.

Rules:
- Do not use outside knowledge.
- If the passages do not contain enough information, say so.
- Do not invent policies, scores, dates or requirements.
- Keep the answer clear and concise.
- Cite supporting page numbers using [Page N].
- Distinguish requirements from examples or suggestions.

SOURCE PASSAGES:
{context}

USER QUESTION:
{question}

EVIDENCE-BASED ANSWER:"""

    api_key = (
        st.secrets.get("GEMINI_API_KEY")
        if "GEMINI_API_KEY" in st.secrets
        else os.getenv("GEMINI_API_KEY")
    )

    if not api_key:
        raise ValueError("Gemini API key is missing. Configure GEMINI_API_KEY in Streamlit Secrets.")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
        config={"temperature": 0},
    )

    answer = (response.text or "").strip()

    return {
        "answer": answer or "The model returned an empty response.",
        "sources": sources,
        "abstained": False,
        "elapsed_seconds": time.perf_counter() - start,
    }
