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


## Evaluation

The evaluation compares ontology-enhanced RAG with plain RAG using the same knowledge base, language model, embedding model and retrieval threshold.

Run the following commands:

```bash
python ingest.py
python calibrate.py
python evaluate.py
```

Evaluation outputs are stored in:

- `results/results.csv`
- `results/summary.txt`

The correctness, faithfulness and relevance columns are manually assessed using a scale from 0 to 2. Running the evaluation again overwrites the previous results, so scored results should be backed up before re-execution.

## Safety and Limitations

This application provides preliminary student-support information only. It does not provide psychological diagnosis, therapy or medication recommendations.

The application uses predefined crisis responses, structured referrals, medical-advice restrictions and evidence-based abstention. These safeguards are limited by keyword detection and the available knowledge base.

## Acknowledgements

The project uses Ollama, Gemma, Nomic Embed, Streamlit, RDFLib, NumPy and Requests. Additional dependencies are listed in `requirements.txt`.

Institutional support information is based on publicly available KDU resources. Other knowledge sources are acknowledged in the technical report and knowledge-base documents.

This project was developed for the CS32082 Natural Language Processing individual coursework at General Sir John Kotelawala Defence University.