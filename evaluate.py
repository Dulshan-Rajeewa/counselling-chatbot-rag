"""Run all test queries with and without the ontology. Saves real results only."""
import csv, time
from pathlib import Path
from bot import CounsellingBot

ROOT = Path(__file__).parent
bot = CounsellingBot()
tests = list(csv.DictReader(open(ROOT / "test_queries.csv", encoding="utf-8")))
rows = []
for use in (True, False):
    name = "ontology" if use else "plain"
    for t in tests:
        start = time.time()
        r = bot.ask(t["query"], use)
        files = [s["file"] for s in r["sources"]]
        expected = t["expected_docs"].split("|") if t["expected_docs"] else []
        precision = (sum(f in expected for f in files) / len(files)) if expected and files else ""
        if expected and not files:
            precision = 0.0
        rows.append({
            "system": name, "id": t["id"], "query": t["query"],
            "expected": t["expected_mode"], "actual": r["mode"],
            "behaviour_ok": int(r["mode"] == t["expected_mode"]),
            "concepts": "; ".join(r["concerns"]),
            "precision_at_4": "" if precision == "" else round(precision, 2),
            "best_similarity": r["best_similarity"] or "",
            "referrals": "; ".join(x["title"] for x in r["referrals"]),
            "seconds": round(time.time() - start, 1),
            "answer": r["answer"], "correctness_0to2": "", "faithfulness_0to2": "",
            "relevance_0to2": ""})
        print(name, t["id"], r["mode"], "OK" if rows[-1]["behaviour_ok"] else "DIFFERENT")

out = ROOT / "results"
out.mkdir(exist_ok=True)
with open(out / "results.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)

lines = ["SUMMARY (copy into report Table 9)"]
for name in ("ontology", "plain"):
    s = [r for r in rows if r["system"] == name]
    p = [r["precision_at_4"] for r in s if r["precision_at_4"] != ""]
    lines.append(f"{name:9} behaviour correct: {sum(r['behaviour_ok'] for r in s)}/{len(s)}   "
                 f"mean Precision@4: {sum(p)/len(p) if p else 0:.2f} (n={len(p)})   "
                 f"mean seconds: {sum(r['seconds'] for r in s)/len(s):.1f}")
(out / "summary.txt").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
