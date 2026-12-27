import time
import requests
from .config import MIN_RELEVANCE_SCORE

def answer_question(question, retriever, model, top_k=3):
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
- If the passages do not contain enough information, say that the document does not provide enough evidence.
- Do not invent policies, scores, dates, requirements or page numbers.
- Keep the answer clear and concise.
- Cite supporting source page numbers in the answer using [Page N].
- Distinguish an explicit requirement from an example or suggestion.

SOURCE PASSAGES:
{context}

USER QUESTION:
{question}

EVIDENCE-BASED ANSWER:"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": model, "prompt": prompt, "stream": False, "options": {"temperature": 0}},
        timeout=180,
    )
    response.raise_for_status()
    answer = response.json().get("response", "").strip()
    return {
        "answer": answer or "The model returned an empty response.",
        "sources": sources,
        "abstained": False,
        "elapsed_seconds": time.perf_counter() - start,
    }
