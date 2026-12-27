"""
Run a repeatable evaluation against evaluation/test_questions.csv.
Expected CSV columns:
id,category,question,reference_answer,expected_pages,answerable,manual_correct,manual_hallucination
Fill reference_answer and expected_pages after checking the source PDF.
After running, manually fill manual_correct (1/0) and manual_hallucination (1/0)
in evaluation/evaluation_results.csv. The script reports model outputs and timings;
it does not pretend to automatically judge factual correctness.
"""
import csv, time, os, sys, statistics
from pathlib import Path
import psutil
from src.document_processor import extract_pdf_pages, chunk_pages
from src.retriever import LocalRetriever
from src.ai_engine import answer_question
from src.config import DEFAULT_MODEL, DEFAULT_EMBEDDING_MODEL

ROOT = Path(__file__).parent
PDF = ROOT / "data" / "source_document.pdf"
INPUT = ROOT / "evaluation" / "test_questions.csv"
OUTPUT = ROOT / "evaluation" / "evaluation_results.csv"

def main():
    if not PDF.exists():
        print("Put your 40+ page public PDF at data/source_document.pdf")
        sys.exit(1)
    with INPUT.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 25:
        print(f"Expected 25 test rows; found {len(rows)}. Complete the template first.")
        sys.exit(1)

    pages = extract_pdf_pages(str(PDF))
    chunks = chunk_pages(pages)
    retriever = LocalRetriever(DEFAULT_EMBEDDING_MODEL)
    retriever.build(chunks)
    process = psutil.Process(os.getpid())
    results = []
    for row in rows:
        before = process.memory_info().rss / (1024 * 1024)
        start = time.perf_counter()
        result = answer_question(row["question"], retriever, DEFAULT_MODEL, top_k=3)
        elapsed = time.perf_counter() - start
        after = process.memory_info().rss / (1024 * 1024)
        results.append({
            **row,
            "model_answer": result["answer"],
            "retrieved_pages": ";".join(str(x["page"]) for x in result["sources"]),
            "top_retrieval_score": result["sources"][0]["score"] if result["sources"] else "",
            "response_seconds": round(elapsed, 3),
            "process_ram_mb_before": round(before, 1),
            "process_ram_mb_after": round(after, 1),
            "abstained": int(result["abstained"]),
        })
        print(f"{row['id']}: {elapsed:.2f}s | {result['answer'][:100]}")

    fields = list(results[0].keys())
    with OUTPUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)

    times = [r["response_seconds"] for r in results]
    print("\nEvaluation run complete.")
    print(f"Pages extracted: {len(pages)} | chunks: {len(chunks)}")
    print(f"Average response time: {statistics.mean(times):.2f}s")
    print(f"Peak observed process RAM after each answer: {max(r['process_ram_mb_after'] for r in results):.1f} MB")
    print(f"Results saved to: {OUTPUT}")
    print("Now manually score correctness and hallucinations using the source PDF.")

if __name__ == "__main__":
    main()
