"""Helps choose MIN_SCORE. These questions are NOT the test questions."""
from rag import VectorIndex

index = VectorIndex()
groups = {
    "answerable": ["How should I revise for a test?", "How can I manage my time better?",
                   "I miss my family since starting university.", "How do I make a simple budget?"],
    "unrelated": ["How do I cook rice?", "What time does the bus leave?",
                  "Which laptop should I buy?", "What is the capital of France?"],
}
for name, questions in groups.items():
    scores = [index.search(q)[1] for q in questions]
    print(f"{name:11} lowest {min(scores):.3f}   highest {max(scores):.3f}")
print("Set MIN_SCORE in config.py between 'unrelated highest' and 'answerable lowest'.")
