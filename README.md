
# 🎓 Accredify AI
### Intelligent Academic Accreditation & Compliance Assistant

🚀 **Live Demo:** https://accredify-ai-manmai.streamlit.app/

💻 **GitHub Repository:** https://github.com/kadapamanmai/Accredify-AI


Accredify AI is a local-first prototype that lets a user question an academic/accreditation PDF and receive answers grounded in retrieved passages with page references.

## What is included
- Streamlit user interface
- PDF text extraction with page metadata
- Semantic retrieval using Sentence Transformers and NumPy cosine similarity
- Local answer generation through Ollama
- Source passage display and page references
- 25-question evaluation template and repeatable evaluation runner
- University research/scoring template for Part C

## Important scope and honesty notes
- This prototype does not issue NAAC/UGC accreditation decisions.
- It only analyzes the PDF uploaded in the current session. It cannot conclude that a university lacks evidence unless the relevant records have been provided.
- PDF extraction currently supports selectable text. Scanned PDFs need OCR, which is not included.
- The similarity threshold is a starting point, not a calibrated confidence probability.
- The evaluation script records outputs, time and process RAM. A human must score correctness, citation support and hallucinations against the reference document.
- The university file is a research template. Complete and verify every row using public sources before claiming a final ranking. Do not invent missing data.

## Requirements
- Windows 10/11 or macOS/Linux
- Python 3.10 or newer (Python 3.11 recommended)
- Ollama
- For comfortable local use, 16 GB RAM is preferable. On an 8 GB laptop, close other applications and start with the 1.5B model. Performance depends on hardware.

## Setup on Windows
1. Install Python and Ollama.
2. Open Command Prompt in this folder.
3. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Download the language model:

```bash
ollama pull qwen2.5:1.5b
```

6. Start the application:

```bash
streamlit run app.py
```

7. Open the local address shown by Streamlit (normally http://localhost:8501).
8. Upload a public PDF of at least 40 pages and select **Process document**.

The first run of Sentence Transformers downloads the embedding model. After downloads are complete, inference and document processing are local. Keep Ollama running in the background.

## Part A: document choice
Use a public, relevant document with at least 40 pages. Check the actual page count and record:
- Exact document title and issuing organization
- Public source URL
- Download date
- PDF page count
- Whether pages contain selectable text or scanned images

For repeatable evaluation, save a copy as `data/source_document.pdf`.

## Part B: evaluation
1. Complete all 25 rows in `evaluation/test_questions.csv`.
2. Ground every reference answer and expected page in the selected PDF.
3. Run:

```bash
python evaluate.py
```

4. Open `evaluation/evaluation_results.csv`.
5. Manually fill `manual_correct` and `manual_hallucination` (1 or 0) in a copy of the results file.
6. Calculate:
   - Answer accuracy = correct answerable responses / answerable questions × 100
   - Abstention accuracy = correctly refused unanswerable questions / 5 × 100
   - Hallucination rate = unsupported answers among unanswerable questions / 5 × 100
   - Mean latency = average response_seconds
   - Memory = report process RAM and, separately, total system/model memory if measured
7. Change only one retrieval setting (for example top-k 3 to 5), rerun the same 25 questions, and compare results. Keep model, document and prompts fixed.

## Part C: university research
Use `university_data/universities.csv` as a collection sheet. Verify that each candidate qualifies as a private university under the assignment's intended definition. Do not mix deemed-to-be universities with state private universities without clearly labeling and justifying the scope.

Suggested score (100 points):
- Academic/institutional performance: 25
- AI and technology programmes: 20
- Research and innovation: 20
- Digital infrastructure: 15
- Industry collaboration: 10
- Public evidence of AI readiness: 10

For every score, record a source URL, publication year, evidence summary and scoring rationale. Scores are your own transparent assessment, not official rankings.

## Part D: demo and pitch
Use a real run of the app. Demonstrate:
1. Upload and process the selected PDF.
2. Ask a question with a clear answer in the PDF.
3. Show the answer and cited page.
4. Ask a question not answered by the PDF and show the refusal.
5. Explain that local inference reduces the need to send institutional documents to an external AI API. Do not promise absolute security.

## Suggested live pitch
"Universities work with extensive academic policies, quality reports and accreditation documents. Finding the right evidence across these documents takes time. Accredify AI is a local-first academic document assistant. Staff can ask questions in plain language and receive concise answers with traceable page references. When the uploaded source does not contain enough information, the assistant is designed to say so rather than invent an answer. Because the language model runs locally, institutions can reduce reliance on external AI services when handling internal documents. Accredify AI is a decision-support prototype; final accreditation judgments remain with authorized reviewers."

## Before publishing to GitHub
- Do not upload private institutional/student records.
- Do not commit virtual environments, model weights, secrets or private PDFs.
- Include only documents you are permitted to redistribute.
- Test the setup from a clean environment.
- Add screenshots of your actual running application.
- Ensure README instructions work on another machine.
