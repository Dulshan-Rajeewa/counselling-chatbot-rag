"""Loads the ontology and answers questions about it (RDFLib + SPARQL)."""
import re
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS

C = Namespace("http://example.org/counselling#")
PATH = Path(__file__).parent / "ontology" / "counselling.ttl"


class Ontology:
    def __init__(self, path=PATH):
        self.g = Graph()
        self.g.parse(str(path), format="turtle")

    def _one(self, s, p):
        v = self.g.value(s, p)
        return str(v) if v is not None else ""

    def concerns(self):
        """Every instance of StudentConcern or of any of its subclasses."""
        q = """SELECT DISTINCT ?c WHERE {
                 ?c a ?cls . ?cls rdfs:subClassOf* c:StudentConcern . }"""
        return [r.c for r in self.g.query(q, initNs={"c": C, "rdfs": RDFS})]

    def detect(self, text):
        """Concepts found in the student's words, using :keyword values."""
        t = text.lower().replace("\u2019", "'")
        found = []
        for c in self.concerns():
            if any(re.search(r"\b" + re.escape(str(k).lower()) + r"\b", t)
                   for k in self.g.objects(c, C.keyword)):
                found.append(c)
        return sorted(found, key=str)

    def is_crisis(self, concern):
        return (concern, RDF.type, C.CrisisConcern) in self.g

    def label(self, x):
        return self._one(x, RDFS.label)

    def clarifying_question(self, concern):
        return self._one(concern, C.clarifyingQuestion)

    def expansion_terms(self, concerns):
        terms = []
        for c in concerns:
            terms.append(self.label(c))
            terms += [self.label(r) for r in self.g.objects(c, C.relatedTo)]
        return list(dict.fromkeys(terms))

    def documents(self, concerns):
        """File names of documents that support these concerns."""
        files = set()
        for c in concerns:
            for p in (C.supportedBy, C.recommendsResource):
                for r in self.g.objects(c, p):
                    name = self._one(r, C.fileName)
                    if name:
                        files.add(name)
        return files

    def referrals(self, concerns):
        out, seen = [], set()
        for c in concerns:
            for s in sorted(self.g.objects(c, C.requiresReferral), key=str):
                if s not in seen:
                    seen.add(s)
                    out.append({"title": self._one(s, C.title),
                                "contact": self._one(s, C.contact),
                                "description": self._one(s, C.description),
                                "eligibility": self._one(s, C.eligibility)})
        return out

    def record_session(self, concerns):
        """Assert 'this student hasConcern X' and return the facts as text."""
        student = C.CurrentStudent
        self.g.remove((student, C.hasConcern, None))
        facts = []
        for c in concerns:
            self.g.add((student, C.hasConcern, c))
            facts.append(f"Student hasConcern {self.label(c)}")
            for p, name in ((C.supportedBy, "supportedBy"),
                            (C.recommendsResource, "recommendsResource"),
                            (C.requiresReferral, "requiresReferral")):
                for o in sorted(self.g.objects(c, p), key=str):
                    facts.append(f"{self.label(c)} {name} {self._one(o, C.title)}")
        return facts
