# Ontology-Enhanced RAG Counselling Chatbot

Local student-support chatbot: Ollama (`gemma4:e4b`, `nomic-embed-text`), an RDF ontology (RDFLib) and Streamlit.
It gives preliminary information only. It is not a counsellor and does not diagnose.

## Run (Windows PowerShell)
    ollama pull gemma4:e4b
    ollama pull nomic-embed-text
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python ingest.py
    python calibrate.py     # choose MIN_SCORE
    streamlit run app.py

macOS/Linux: activate with `source .venv/bin/activate`.

## Test
    python evaluate.py      # results/results.csv and results/summary.txt

## Files
| File | Purpose |
|---|---|
| app.py | chat interface |
| bot.py | safety, ontology, retrieval, prompt, Ollama |
| rag.py | loading, chunking, embeddings, search |
| ontology_kb.py, ontology/counselling.ttl | ontology and its use |
| knowledge/ | knowledge base |
| test_queries.csv, evaluate.py | evaluation |

## Settings
See config.py. Put university facts in knowledge/university_services.md (files containing "[FILL" are not indexed).

## Acknowledgements
Developed with help from AI tools (Claude and GitHub Copilot). Libraries: Ollama, RDFLib, NumPy, Streamlit, Requests.
