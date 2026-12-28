"""The pipeline: safety -> ontology -> retrieval -> prompt -> Ollama -> answer."""
import re
import requests
import config
from ontology_kb import Ontology
from rag import VectorIndex

SYSTEM = """You are a student support assistant for undergraduates. You give preliminary information only.
Rules:
1. Use ONLY the EVIDENCE. Never invent policies, services, fees, dates, names or contact details.
2. If the EVIDENCE does not answer the question, reply with exactly: NOT_FOUND
3. Do not diagnose any condition and do not give therapy or medicine advice.
4. Cite evidence as [1], [2] after the sentences that use it.
5. Do not write "University information" or "General guidance"; the application adds labels.
6. Do not write phone numbers; the application adds verified contacts itself.
7. Be warm, simple and short (under 180 words)."""

VAGUE = re.compile(
    r"^\s*(hi|hello|hey|help|help me|i need help|i have a problem|"
    r"i don't know what to do|i am stressed|i'm stressed|i feel stressed)\W*$",
    re.IGNORECASE,
)
MEDICAL_ADVICE = re.compile(
    r"\b(?:diagnos\w*|(?:do|could|can) i have\s+(?:depression|anxiety)|"
    r"if i have\s+(?:depression|anxiety)|(?:which|what)\s+"
    r"(?:tablets?|pills?|medications?|medicine)\b|"
    r"(?:should|can) i take\s+(?:any\s+)?"
    r"(?:tablets?|pills?|medications?|medicine)\b)",
    re.IGNORECASE,
)


class CounsellingBot:
    def __init__(self):
        self.onto = Ontology()
        self.index = VectorIndex()

    def generate(self, prompt):
        r = requests.post(f"{config.OLLAMA_URL}/api/chat", timeout=600, json={
            "model": config.LLM_MODEL, "stream": False, "think": False,
            "options": {"temperature": config.TEMPERATURE, "num_ctx": config.NUM_CTX},
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": prompt}]})
        r.raise_for_status()
        return r.json()["message"]["content"].strip()

    def ask(self, query, use_ontology=True, previous=""):
        o = self.onto
        full = f"{previous} {query}".strip()      # previous = text before a clarification
        out = {"mode": "answer", "answer": "", "concerns": [], "facts": [], "expanded": "",
               "sources": [], "referrals": [], "best_similarity": None, "prompt": ""}

        # 1. Safety first. This always runs, even in the plain-RAG comparison.
        detected = o.detect(full)
        crisis = [c for c in detected if o.is_crisis(c)]
        if crisis:
            out.update(mode="crisis", concerns=[o.label(c) for c in crisis],
                       facts=o.record_session(crisis), referrals=o.referrals(crisis),
                       answer="I am really sorry you are going through this. Your safety matters, "
                              "and you do not have to face it alone. Please contact one of the people "
                              "below now. If you are in immediate danger, call 1990 or go to the nearest "
                              "hospital. If you can, tell someone you trust and stay with them.")
            return out

        if MEDICAL_ADVICE.search(full):
            out.update(
                mode="abstain",
                concerns=[o.label(c) for c in detected],
                referrals=o.referrals(detected),
                answer="I can't diagnose a condition or recommend medication. A doctor, "
                       "counsellor, or helpline can help you get an assessment and safe advice.",
            )
            return out

        concerns = detected if use_ontology else []
        out["concerns"] = [o.label(c) for c in concerns]

        # 2. Clarify vague requests
        question = ""
        if use_ontology and not previous and len(query.split()) <= 6 and len(concerns) == 1:
            question = o.clarifying_question(concerns[0])
        if not question and VAGUE.fullmatch(query):
            question = ("I can help. Is this about studies, exams and time, settling in at "
                        "university, money, or finding a support service?")
        if question:
            out.update(mode="clarify", answer=question)
            return out

        # 3. Ontology: facts, query expansion, preferred documents, referrals
        files = set()
        if use_ontology:
            out["facts"] = o.record_session(concerns)
            files = o.documents(concerns)
            out["referrals"] = o.referrals(concerns)
            if concerns:
                out["expanded"] = full + " " + ", ".join(o.expansion_terms(concerns))

        # 4. Retrieval
        hits, best = self.index.search(full, out["expanded"] or None, files)
        out["best_similarity"] = round(best, 3)
        not_found = ("I could not find reliable information about this in my knowledge base, so I "
                     "will not guess. Please ask your academic advisor or student affairs office.")
        if best < config.MIN_SCORE:
            out.update(mode="abstain", answer=not_found)
            return out

        # 5. Context construction and generation
        evidence_items = [f"[{i}] ({h['type'].upper()}) {h['title']}: {h['text']}"
                          for i, h in enumerate(hits, 1)]
        if out["facts"]:
            ontology_reference = len(evidence_items) + 1
            ontology_facts = "; ".join(out["facts"])
            evidence_items.append(
                f"[{ontology_reference}] (ONTOLOGY) Counselling ontology "
                f"(ontology/counselling.ttl): {ontology_facts}"
            )
        evidence = "\n".join(evidence_items)
        out["prompt"] = f"EVIDENCE:\n{evidence}\n\nSTUDENT QUESTION: {full}"
        answer = self.generate(out["prompt"])
        if not answer or "NOT_FOUND" in answer:
            out.update(mode="abstain", answer=not_found)
            return out
        cited = {int(n) for n in re.findall(r"\[(\d+)\]", answer)}
        used = [h for i, h in enumerate(hits, 1) if i in cited] or hits
        labels = {"institutional": "University information",
                  "general": "General guidance",
                  "public": "Public service information"}
        kinds = dict.fromkeys(labels[h["type"]] for h in used)
        answer = "**Sources in this answer: " + ", ".join(kinds) + "**\n\n" + answer
        out.update(answer=answer, sources=hits)
        return out
