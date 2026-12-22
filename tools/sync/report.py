"""Print the synced quiz progress in plain text: python tools/sync/report.py [--missed]

Reads the newest copy from each device in ~/.revision-quiz-sync and the question names from docs/index.html.
Rates are over every answer ever given; "to clear" is the app's own missed list (two right in a row clears one).
"""
import base64
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from server import data_dir  # noqa: E402

DOCS = Path(__file__).resolve().parents[2] / "docs" / "index.html"


def papers():
    key, bank = re.search(r'var K="([^"]+)", P="([^"]+)"', DOCS.read_text(encoding="utf-8")).groups()
    kb = key.encode()
    data = json.loads(bytes(b ^ kb[i % len(kb)] for i, b in enumerate(base64.b64decode(bank))))
    return {c["id"]: c["label"] for c in data["courses"]}, [p for p in data["papers"] if p["questions"]]


def line(label, qs, recs):
    rs = [recs[q["id"]] for q in qs if recs.get(q["id"], {}).get("seen")]
    seen, right = sum(r["seen"] for r in rs), sum(r["right"] for r in rs)
    done = sum(r["run"] >= 2 and not r["pending"] for r in rs)
    rate = f"{100 * right / seen:.0f}% right of {seen} answers" if seen else "not started"
    return f"{label}: seen {len(rs)}/{len(qs)}, mastered {done}, to clear {sum(bool(r['pending']) for r in rs)}, {rate}"


def report(show_missed=False):
    courses, ps = papers()
    files = sorted(data_dir().glob("*/latest.json"), key=lambda f: f.stat().st_mtime, reverse=True)
    if not files:
        return "Nothing synced yet."
    out = []
    for f in files:
        doc = json.loads(f.read_text(encoding="utf-8"))
        p = doc["progress"]
        recs, days = p["q"], p["days"]
        out.append(f"Device {f.parent.name}, last synced {doc['receivedAt']}. "
                   f"Last practised {days.get('last') or 'never'}, streak then {days.get('streak', 0)} day(s).")
        for paper in ps:
            qs = paper["questions"]
            out.append("  " + line(f"{courses[paper['course']]} / {paper['tab']}", qs, recs))
            e = p["exams"].get(paper["id"])
            if e:
                out.append(f"    mock sat {e['n']} time(s): best {e['best']}, last {e['last']}")
            for t in paper["topics"]:
                tq = [q for q in qs if q["topic"] == t[0]]
                if any(recs.get(q["id"], {}).get("seen") for q in tq):
                    out.append("    " + line(t[0], tq, recs))
            if show_missed:
                out += [f"      to clear: {q['name']} ({q['topic']}, wrong {recs[q['id']]['wrong']}x)"
                        for q in qs if recs.get(q["id"], {}).get("pending")]
    return "\n".join(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(report("--missed" in sys.argv))
