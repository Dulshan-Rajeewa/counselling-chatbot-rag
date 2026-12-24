"""Document loading, chunking, embeddings, vector index and retrieval."""
import hashlib, json
import re
from pathlib import Path
import numpy as np
import requests
import config

ROOT = Path(__file__).parent
KB_DIR = ROOT / "knowledge"
INDEX = ROOT / "results" / "index.json"
LEXICAL_BOOST = 0.18
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "can",
    "could", "do", "does", "for", "from", "have", "how", "i", "if", "in",
    "is", "it", "me", "my", "of", "on", "or", "should", "the", "this", "to",
    "was", "what", "when", "where", "which", "who", "why", "with", "would",
}


def _lexical_overlap(query, text):
    query_terms = {term for term in re.findall(r"[a-z0-9]+", query.lower())
                   if term not in STOP_WORDS}
    if not query_terms:
        return 0.0
    document_terms = set(re.findall(r"[a-z0-9]+", text.lower()))
    return len(query_terms & document_terms) / len(query_terms)


def load_documents():
    docs = []
    for f in sorted(KB_DIR.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        if "[FILL" in text:          # never index an unfinished template
            continue
        head, body = text.split("\n---\n", 1)
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        docs.append({"file": f.name, "title": meta["Title"], "type": meta["Type"],
                     "source": meta["Source"], "body": body})
    return docs


def chunk_documents(docs):
    chunks = []
    step = config.CHUNK_WORDS - config.CHUNK_OVERLAP
    for d in docs:
        for section in d["body"].split("\n## "):
            words = section.replace("## ", "").split()
            for i in range(0, max(len(words) - config.CHUNK_OVERLAP, 1), step):
                piece = " ".join(words[i:i + config.CHUNK_WORDS])
                if piece:
                    chunks.append({k: d[k] for k in ("file", "title", "type", "source")}
                                  | {"id": f"{d['file']}#{len(chunks)}", "text": piece})
    return chunks


def embed(texts):
    r = requests.post(f"{config.OLLAMA_URL}/api/embed",
                      json={"model": config.EMBED_MODEL, "input": texts}, timeout=600)
    r.raise_for_status()
    v = np.array(r.json()["embeddings"], dtype=float)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


class VectorIndex:
    def __init__(self, rebuild=False):
        self.chunks = chunk_documents(load_documents())
        key = hashlib.sha256((config.EMBED_MODEL + json.dumps(self.chunks)).encode()).hexdigest()
        saved = json.loads(INDEX.read_text()) if INDEX.exists() else {}
        if not rebuild and saved.get("key") == key:
            self.vectors = np.array(saved["vectors"])
        else:
            self.vectors = embed([f"search_document: {c['title']}. {c['text']}" for c in self.chunks])
            INDEX.parent.mkdir(exist_ok=True)
            INDEX.write_text(json.dumps({"key": key, "chunks": self.chunks,
                                         "vectors": self.vectors.tolist()}))

    def search(self, query, expanded=None, boost_files=()):
        """Return (top chunks, best similarity of the student's own words)."""
        texts = [f"search_query: {query}"]
        if expanded:
            texts.append(f"search_query: {expanded}")
        q = embed(texts)
        raw = self.vectors @ q[0]
        sim = self.vectors @ q[-1]
        final = [s + LEXICAL_BOOST * _lexical_overlap(
                     query, f"{c['title']} {c['text']}")
                 + (config.ONTOLOGY_BOOST if c["file"] in boost_files else 0)
                 for s, c in zip(sim, self.chunks)]
        order = np.argsort(final)[::-1][:config.TOP_K]
        hits = [self.chunks[i] | {"similarity": round(float(sim[i]), 3),
                                  "score": round(float(final[i]), 3)} for i in order]
        return hits, float(raw.max())
