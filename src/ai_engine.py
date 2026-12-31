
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

Answer using ONLY the source passages below.

Rules:
- Do not use outside knowledge.
- Do not invent information.
- Keep answers clear and concise.
- Cite page numbers using [Page N].
- If evidence is insufficient, say so.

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
        return {
            "answer": "Gemini API key is missing. Please configure GEMINI_API_KEY.",
            "sources": sources,
            "abstained": True,
            "elapsed_seconds": time.perf_counter() - start,
        }

    client = genai.Client(api_key=api_key)

    # Primary model followed by a fallback model.
    models = [
        "gemini-3.8-flash",
        "gemini-2.5-flash",
    ]

    last_error = None

    for selected_model in models:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=selected_model,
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

            except Exception as e:
                last_error = e
                error = str(e)

                if "503" in error or "UNAVAILABLE" in error:
                    time.sleep(2 ** attempt)
                    continue

                break

    return {
        "answer": (
            "The AI service is temporarily unavailable. "
            "Your document was indexed successfully, but answer generation failed. "
            "Please try again later."
        ),
        "sources": sources,
        "abstained": True,
        "elapsed_seconds": time.perf_counter() - start,
    }
