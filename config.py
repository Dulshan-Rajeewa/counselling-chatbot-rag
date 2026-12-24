"""All settings in one place."""
OLLAMA_URL = "http://localhost:11434"
LLM_MODEL = "gemma4:e4b"
EMBED_MODEL = "nomic-embed-text"
TOP_K = 4                 # chunks given to the model
MIN_SCORE = 0.55          # below this similarity = "not enough evidence"
ONTOLOGY_BOOST = 0.05     # extra score for documents linked by the ontology
CHUNK_WORDS = 120
CHUNK_OVERLAP = 30
TEMPERATURE = 0.2
NUM_CTX = 4096
