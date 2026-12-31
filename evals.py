"""Retrieval, routing and grounding evaluation. Routing and grounding need an API key."""
import json, math, re, time
from pathlib import Path
from app.config import settings
from app.graph import supervisor
from app.llm import answer, ask, stats
from app.search import client, search

cases = json.loads(Path("eval/questions.json").read_text())
docs = [p.payload for p in client().scroll(settings.collection, limit=5000)[0]]
match = lambda case, d: bool(re.search(rf"\b(?:{case['pattern']})", f"{d['question']} {d['answer']}", re.I))
report = {}
for name, rerank in (("hybrid", False), ("hybrid+rerank", True)):
    rows = []
    for case in cases:
        total = sum(match(case, d) for d in docs)
        if not total:
            continue
        rel = [match(case, d) for d in search(case["q"], 4, rerank)]
        rows.append((any(rel), sum(rel) / min(total, 4), next((1 / (i + 1) for i, r in enumerate(rel) if r), 0)))
    report[name] = {"cases": len(rows), **{k: round(sum(c) / len(rows), 3)
                    for k, c in zip(("hit@4", "recall@4", "mrr"), zip(*rows))}}
routes = [(t.format(x), r) for x in ("printer", "VPN", "email", "laptop", "wifi", "monitor", "software", "mouse")
          for t, r in (("How do I fix my {}?", "knowledge"), ("Please create a ticket about my {}", "new_ticket"))]
routes += [("Show my tickets", "tickets"), ("What is the status of my requests?", "tickets"),
           ("Reset my password", "reset_password"), ("I am locked out, reset my login password", "reset_password")]
used = {"tokens": 0, "failures": 0}
stats.set(used)
if settings.llm_api_key:
    right = []
    for text, route in routes:
        before = used["failures"]
        got = supervisor({"question": text})["route"]
        if used["failures"] == before:  # do not score model errors
            right.append(got == route)
        time.sleep(3)
    report["routing"] = {"cases": len(right), "accuracy": round(sum(right) / len(right), 3) if right else None}
    grounded = []
    for case in cases[:8]:
        sources = search(case["q"])
        reply = answer(case["q"], sources)
        verdict = ask("Is every fact in the answer supported by the sources? Reply only yes or no.",
                      json.dumps({"sources": [s["answer"] for s in sources], "answer": reply}))
        if verdict and reply != sources[0]["answer"]:
            grounded.append(verdict.strip().lower().startswith("yes"))
        time.sleep(6)
    report["grounding"] = {"cases": len(grounded), "score": round(sum(grounded) / len(grounded), 3) if grounded else None}
    report["model_failures"] = used["failures"]
print(json.dumps(report, indent=2))
Path("eval_report.json").write_text(json.dumps(report, indent=2))
client().close()
