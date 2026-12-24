"""Build the index and print the chunks (screenshot E3)."""
from rag import VectorIndex, load_documents

docs = load_documents()
index = VectorIndex(rebuild=True)
print(f"Documents indexed: {len(docs)}")
for d in docs:
    print(f"  {d['file']:28} {d['type']}")
print(f"Chunks: {len(index.chunks)}   Vector size: {index.vectors.shape[1]}")
for c in index.chunks[:4]:
    print(f"\n[{c['id']}] {c['text'][:200]}...")
