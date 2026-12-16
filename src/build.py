"""Build the Revision Quiz (COM2413 Haskell + ECM2419 Databases) into ../docs (served by GitHub Pages).

python build.py           validate, run every Databases check, build
python build.py --ghc     also re-verify every Haskell answer with GHC (needs ghc on PATH)
"""
import base64, json, os, random, re, subprocess, sys, tempfile, hashlib
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "..", "docs")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "db"))
from bank import BANK  # noqa: E402
from basics import BASICS  # noqa: E402
from weekly_a import WEEK_A  # noqa: E402
from weekly_b import WEEK_B  # noqa: E402
from mock import MOCK1, MOCK2  # noqa: E402
from know import KNOW  # noqa: E402

KEY = "ch7-lady-claude"
WEEKLY = WEEK_A + WEEK_B
DB_PAPERS = (("dbw", WEEKLY), ("dbm1", MOCK1), ("dbm2", MOCK2))

COURSES = [
    {"id": "hs", "label": "Haskell", "short": "COM2413", "sub": "COM2413 · Functional Programming"},
    {"id": "db", "label": "Databases", "short": "ECM2419", "sub": "ECM2419 · Database Theory and Design"},
]

# Haskell paper settings: copied unchanged from the template they used to live in.
HS_META = {
    "ch7": dict(course="hs", kind="practice", tab="Ch 7 types", tabsub="most general type",
                kicker="Paper · Chapter 7", title="Most general types",
                blurb="{n} questions on inferring types and type classes. Rounds of ten.",
                topics=[["7.1", "Topic 7.1", "Polymorphism and inference", "7.1 · Inference"],
                        ["7.2", "Topic 7.2", "Type classes and numerics", "7.2 · Type classes"]],
                results="COM2413 Ch 7 quiz", endsub="Ch 7 types", method="How to read it",
                weak=["Q04", "Q05", "Q06", "Q19", "Q20", "Q22"],
                steps=[
 "Anchor one variable (<code>x :: a</code>).",
 "Work outwards through generators: <code>x &lt;- ys</code> means <code>ys</code> is a <b>list of</b> <code>x</code>'s type.",
 "Note what each function takes in and gives out: in <code>A -&gt; B</code>, <code>A</code> goes in.",
 "Build the head (for a comprehension, the type of the expression before <code>|</code>).",
 "The result is a list of the head's type. It comes last.",
 "Join with <code>-&gt;</code> and put brackets round any argument that is itself a function.",
 "Constraints: <code>==</code>/<code>/=</code>/<code>elem</code>/<code>nub</code>/<code>lookup</code> need <code>Eq</code>. <code>&lt;</code>/<code>&gt;</code>/<code>max</code>/<code>sort</code> need <code>Ord</code>. <code>+</code>/<code>*</code>/literals need <code>Num</code>. <code>/</code> needs <code>Fractional</code>. <code>div</code>/<code>mod</code> need <code>Integral</code>. <code>round</code>/<code>floor</code> need <code>RealFrac</code>. Give the weakest class that covers the body.",
 "A tuple pattern on the left of <code>&lt;-</code> takes apart each element. A comma makes a pair, an arrow makes a function type."
                ]),
    "basics": dict(course="hs", kind="practice", tab="Basic functions", tabsub="what each one does",
                kicker="Paper · Basics", title="What each function does",
                blurb="{n} questions on the Prelude functions the Chapter 7 paper uses. Rounds of ten.",
                topics=[["B.1", "Lists and functions", "map, filter, head, zip, (.)", "B.1 · Lists"],
                        ["B.2", "Numbers and classes", "sum, div, round, Eq, Ord", "B.2 · Numbers"]],
                results="COM2413 Haskell basics quiz", endsub="Basic functions", method="How to read a type signature",
                weak=[],
                steps=[
 "Everything before <code>=&gt;</code> is a promise about the types (a constraint), not an argument.",
 "Each <code>-&gt;</code> separates one input from the next. The last type is what comes out.",
 "Brackets like <code>(a -&gt; b)</code> mean one argument that is itself a function.",
 "The same letter means the same type. Different letters may be different types, but don't have to be.",
 "<code>[a]</code> is a list of <code>a</code>. <code>(a, b)</code> is a pair. <code>String</code> is <code>[Char]</code>.",
 "Check yourself on a tiny example: <code>map (+1) [1, 2]</code> gives <code>[2,3]</code>, so <code>a</code> and <code>b</code> are both numbers."
                ]),
}

WEEKS = [  # topic code, button title, button line, chip
    ["W1", "Week 1", "L01–02 · Intro, DBMS", "W1 · Intro"],
    ["W2", "Week 2", "L03–04 · Architecture, ER", "W2 · Architecture, ER"],
    ["W3", "Week 3", "L05–06 · ER 2, EER", "W3 · ER, EER"],
    ["W4", "Week 4", "L07–08 · Relational model, mapping", "W4 · Relational model"],
    ["W5", "Week 5", "L09–10 · Normalisation, algebra", "W5 · Normalisation, RA"],
    ["W7", "Week 7", "L11–12 · SQL queries", "W7 · SQL queries"],
    ["W8", "Week 8", "L13–14 · SQL DDL, views", "W8 · DDL, views"],
    ["W9", "Week 9", "L15–16 · Physical design, transactions", "W9 · Physical, transactions"],
    ["W10", "Week 10", "L17–18 · Concurrency, recovery", "W10 · Concurrency, recovery"],
    ["W11", "Week 11", "L19–20 · Security, NoSQL", "W11 · Security, NoSQL"],
]
MOCK_BLURB = ("Section A format: {n} questions, 2 marks each. Some have more than one correct answer, and you need "
              "all of them for the marks. Answers, explanations and the knowledge you need come at the end.")
DB_META = {
    "dbw": dict(course="db", kind="practice", tab="Weekly", tabsub="by week", kicker="ECM2419 · Weekly practice",
                title="Week by week", blurb="{n} questions, two lectures a week. Rounds of ten.",
                topics=WEEKS, results="ECM2419 weekly quiz", endsub="Weekly"),
    "dbm1": dict(course="db", kind="exam", tab="Mock 1", tabsub="20 × 2 marks", kicker="ECM2419 · Mock paper",
                 title="Mock paper 1", blurb=MOCK_BLURB, topics=[["M1", "Mock 1", "", "Mock 1"]],
                 results="ECM2419 Mock 1 quiz", endsub="Mock 1"),
    "dbm2": dict(course="db", kind="exam", tab="Mock 2", tabsub="20 × 2 marks", kicker="ECM2419 · Mock paper",
                 title="Mock paper 2", blurb=MOCK_BLURB, topics=[["M2", "Mock 2", "", "Mock 2"]],
                 results="ECM2419 Mock 2 quiz", endsub="Mock 2"),
}
for m in DB_META.values():
    m.update(explainLabel="Explanation", tagsLabel="By topic", method="", steps=[], weak=[])


# ------------------------------------------------------------------ Haskell (unchanged)
def validate():
    ids = set()
    for q in BANK + BASICS:
        assert q["id"] not in ids, q["id"]
        ids.add(q["id"])
        assert q["topic"] in ("7.1", "7.2", "B.1", "B.2"), q["id"]
        if q["id"].startswith("B"):
            assert q.get("prompt") and q.get("ref") and q.get("check"), q["id"]
        assert len(q["options"]) == 5, q["id"]
        texts = [t for t, _ in q["options"]]
        assert len(set(texts)) == 5, f"duplicate option in {q['id']}"
        assert q["options"][0][1] is None, f"{q['id']}: first option must be the correct one"
        for t, w in q["options"][1:]:
            assert w, f"{q['id']}: wrong option without why: {t}"
        assert q["explain"], q["id"]
    assert len(BANK) == 25, len(BANK)
    assert len(BASICS) >= 30, len(BASICS)


# ------------------------------------------------------------------ Databases
def _strings(q):
    yield q["prompt"]; yield q["explain"]; yield q.get("code", "")
    for t, w in q["options"]:
        yield t; yield w


BOLD = re.compile(r"\*\*[^*]+\*\*")
ITAL = re.compile(r"(?<![\w*])\*[^*\s](?:[^*]*?[^*\s])?\*(?![\w*])")


def stray_star(s):
    """A '*' outside code must be **bold**, *italic* or escaped as \\*; anything else would be eaten as formatting."""
    for i, part in enumerate(s.split("`")):
        if i % 2 == 0 and "*" in ITAL.sub("", BOLD.sub("", part.replace("\\*", ""))):
            return True
    return False


def validate_db():
    ids = {q["id"] for q in BANK + BASICS}
    for pid, bank in DB_PAPERS:
        topics = {t[0] for t in DB_META[pid]["topics"]}
        for q in bank:
            i = q["id"]
            assert i not in ids, f"duplicate id {i}"
            ids.add(i)
            assert q["topic"] in topics, (i, q["topic"])
            assert q["prompt"] and q["explain"] and q["src"] and q["name"] and q["tags"], i
            assert len(q["options"]) == 4, i
            assert len({t for t, _ in q["options"]}) == 4, f"{i}: duplicate option"
            assert all(w for _, w in q["options"]), f"{i}: option without a why"
            assert q["ans"] and sorted(set(q["ans"])) == sorted(q["ans"]) and all(0 <= a < 4 for a in q["ans"]), i
            assert len(q["ans"]) < 4, f"{i}: every option correct"
            assert q["know"] and all(k in KNOW for k in q["know"]), f"{i}: unknown knowledge card {q['know']}"
            for s in _strings(q):
                assert s.count("`") % 2 == 0, f"{i}: unbalanced backticks in {s[:50]!r}"
                assert "``" not in s, f"{i}: nested or empty backticks"
            for s in [q["prompt"], q["explain"]] + [x for o in q["options"] for x in o]:
                assert not stray_star(s), f"{i}: unescaped * outside code in {s[:60]!r}"
            assert "\\*" not in q["name"] + q.get("code", ""), f"{i}: name and code are shown as typed, so no \\* there"
            says_multi = "Select all that apply" in q["prompt"]
            if pid == "dbw":
                assert says_multi == (len(q["ans"]) > 1), f"{i}: 'Select all that apply' must appear exactly on multi-answer questions"
            else:
                assert not says_multi, f"{i}: a mock question must not reveal how many answers are correct"
    for k, c in KNOW.items():
        assert c["title"] and c["body"] and c["src"] and c["url"].startswith("https://"), k
        assert c["body"].replace("\\*", "").count("`") % 2 == 0, k
        assert not stray_star(c["body"]), f"knowledge card {k}: unescaped *"
    assert len(MOCK1) == 20 and len(MOCK2) == 20
    weeks = {}
    for q in WEEKLY:
        weeks[q["topic"]] = weeks.get(q["topic"], 0) + 1
    assert all(weeks.get(w[0], 0) >= 5 for w in WEEKS), weeks
    return weeks


def run_checks(questions):
    """Run every check on every option. Returns (checked, read_only, problems)."""
    checked, read_only, problems = 0, [], []
    for q in questions:
        if not q.get("check"):
            read_only.append(q["id"]); continue
        checked += 1
        got = []
        for k, (t, _) in enumerate(q["options"]):
            try:
                if q["check"](t):
                    got.append(k)
            except Exception as e:  # noqa: BLE001
                problems.append(f"{q['id']} option {k}: check raised {e!r}")
        if got != sorted(q["ans"]):
            problems.append(f"{q['id']}: check accepts options {got}, answer key says {sorted(q['ans'])}")
    return checked, read_only, problems


def self_test():
    """The checker must catch deliberately broken questions."""
    by_id = {q["id"]: q for _, b in DB_PAPERS for q in b}
    broken = []
    # 1) a wrong answer key, for every machine-checked question
    for q in by_id.values():
        if q.get("check"):
            broken.append(dict(q, id=q["id"] + "/key", ans=[(q["ans"][0] + 1) % 4]))
    # 2) a wrong option quietly made correct too (the answer key no longer tells the whole truth)
    def swap(i, k, text):
        q = by_id[i]
        opts = list(q["options"]); opts[k] = (text, opts[k][1])
        return dict(q, id=f"{i}/opt{k}", options=opts)
    broken += [
        swap("D7-02", 2, "`SELECT CustomerName FROM Customers WHERE NOT (Address IS NOT NULL);`"),
        swap("D5-11", 2, "`π_{name}(σ_{position≠'Professor'}(Lecturer))`"),
        swap("M1-10", 3, "`π_{hotelName}(σ_{type='Double'}(σ_{city='Exeter'}(Hotel) ⋈ Room))`"),
        swap("M2-18", 3, "R1(A) R1(B) W2(A) W2(B)"),
        swap("M1-08", 1, "{E, D, C, B, A}"),
        swap("D10-04", 1, "T1 waits"),
        swap("D11-06", 1, "10110010"),
    ]
    _, _, problems = run_checks(broken)
    caught = {p.split(":")[0].split(" option")[0] for p in problems}
    missed = [b["id"] for b in broken if b["id"] not in caught]
    assert not missed, f"self-test: the checker did NOT catch {missed}"
    return len(broken)


# ------------------------------------------------------------------ GHC checks (Haskell)
HS_HDR = """module T where
import Prelude hiding (length, sum)
import qualified Prelude as P
length :: [a] -> Int
length = P.length
sum :: Num a => [a] -> a
sum = P.sum
"""


def ghc_check():
    """Each correct option must typecheck as the signature AND be exactly as general as
    the inferred type (checked both ways: annotated version accepted, and the inferred
    function usable at the given signature and vice versa)."""
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "T.hs")
        for q in BANK:
            if q.get("kind") == "text":
                continue
            name, code, sig = q["name"], q["code"], q["options"][0][0]
            # 1) annotated with the claimed type compiles
            # 2) un-annotated (inferred) copy can be used at the claimed type: inferred >= claimed
            # 3) claimed-type copy can be used at the inferred type: claimed >= inferred
            renamed = re.sub(r"\b%s\b" % re.escape(name), name + "'", code)
            src = (HS_HDR + f"{name} :: {sig}\n{code}\n\n{renamed}\n\n"
                   f"useInf :: {sig}\nuseInf = {name}'\n")
            open(f, "w").write(src)
            r1 = subprocess.run(["ghc", "-fno-code", "-v0", f], capture_output=True, text=True, cwd=d)
            inferred = subprocess.run(["ghci", "-v0", f], input=f":t {name}'\n", capture_output=True,
                                      text=True, cwd=d).stdout.strip().split("::", 1)[-1].strip()
            src2 = HS_HDR + f"{name} :: {sig}\n{code}\n\nuseClaim :: {inferred}\nuseClaim = {name}\n"
            open(f, "w").write(src2)
            r2 = subprocess.run(["ghc", "-fno-code", "-v0", f], capture_output=True, text=True, cwd=d)
            ok = r1.returncode == 0 and r2.returncode == 0
            bad += not ok
            print(f"  {'OK ' if ok else 'BAD'} {q['id']} {name:12} {sig}   [ghc: {inferred}]")
            if not ok:
                print(r1.stderr[-600:], r2.stderr[-600:])
    if bad:
        sys.exit(f"{bad} answer(s) failed the GHC check")
    print("  all code answers verified with GHC")


def _ghci(lines, d):
    r = subprocess.run(["ghci", "-v0"], input=":m + Data.List\n" + "\n".join(lines) + "\n",
                       capture_output=True, text=True, cwd=d, timeout=120)
    return r.stdout.strip(), r.stderr.strip()


def _compiles(src, d):
    f = os.path.join(d, "T.hs")
    open(f, "w").write("module T where\nimport Data.List\n" + src + "\n")
    return subprocess.run(["ghc", "-fno-code", "-v0", f], capture_output=True, text=True, cwd=d).returncode == 0


def _strip(t):
    return t.replace("`", "")


def basics_check():
    """Verify every basics question against GHC, and make sure no wrong option is also right."""
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        for q in BASICS:
            c, opts = q["check"], q["options"]
            right, wrongs = opts[0][0], [t for t, _ in opts[1:]]
            kind, note = c[0], ""
            if kind == "eval":
                out, err = _ghci([c[1]], d)
                want = c[2] if len(c) > 2 else right
                ok = out == want and not err
                if len(c) == 2:  # option texts are GHCi values: no wrong option may print the same
                    ok = ok and all(w != out for w in wrongs)
                note = f"ghci: {out or err[:80]}"
            elif kind == "type":
                name = c[1]
                inferred = _ghci([f":t {name}"], d)[0].split("::", 1)[-1].strip()
                same = lambda sig: (_compiles(f"x :: {sig}\nx = {name}", d) and
                                    _compiles(f"x :: {sig}\nx = {name}\ny :: {inferred}\ny = x", d))
                ok = same(right) and not any(same(w) for w in wrongs)
                note = f"ghci: {inferred}"
            elif kind == "crash":
                out, err = _ghci([c[1]], d)
                ok = "Exception" in err or "empty list" in err
                note = "crashes: " + (err.splitlines()[0][:70] if err else "NO")
            elif kind == "typeerror":
                ok = not _compiles(f"x = {c[1]}", d) and all(_compiles(f"x = {e}", d) for e in c[2])
                ok = ok and _strip(right) == c[1] and sorted(map(_strip, wrongs)) == sorted(c[2])
                note = "only the marked line fails to compile" if ok else "MISMATCH"
            elif kind == "ghci":
                res = [(_ghci([cmd], d)[0], want) for cmd, want in c[1]]
                ok = all(got == want for got, want in res)
                note = "; ".join(got for got, _ in res)[:90]
            else:
                ok, note = False, "unknown check"
            bad += not ok
            print(f"  {'OK ' if ok else 'BAD'} {q['id']} {q['name']:15} {note}")
    if bad:
        sys.exit(f"{bad} basics question(s) failed the GHC check")
    print("  all basics questions verified with GHC")


# ------------------------------------------------------------------ packing
def encode(data):
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    kb = KEY.encode()
    x = bytes(b ^ kb[i % len(kb)] for i, b in enumerate(raw))
    return base64.b64encode(x).decode()


def pack(q, rng):
    opts = [{"t": t, "w": w, "c": True} if w is None else {"t": t, "w": w} for t, w in q["options"]]
    rng.shuffle(opts)  # stored order carries no hint either
    item = {k: q[k] for k in ("id", "name", "topic", "tags", "code", "explain")}
    for k in ("prompt", "kind", "note", "ref"):
        if q.get(k):
            item[k] = q[k]
    item["options"] = opts
    return item


def pack_db(q):
    opts = [dict({"t": t, "w": w}, **({"c": True} if k in q["ans"] else {})) for k, (t, w) in enumerate(q["options"])]
    random.Random(q["id"]).shuffle(opts)  # authored right-answer-first; stored order carries no hint
    item = {k: q[k] for k in ("id", "name", "topic", "tags", "explain", "prompt", "know", "src")}
    item["code"] = q.get("code", "")
    item["kind"] = "text"
    item["options"] = opts
    return item


def site(url):
    host = urlparse(url).netloc
    return {"en.wikipedia.org": "Wikipedia", "dev.mysql.com": "MySQL 8.0 manual"}.get(host, host)


def build():
    rng = random.Random(7)
    papers = []
    for pid, bank in (("ch7", BANK), ("basics", BASICS)):
        papers.append(dict(HS_META[pid], id=pid, questions=[pack(q, rng) for q in bank]))
    for pid, bank in DB_PAPERS:
        papers.append(dict(DB_META[pid], id=pid, questions=[pack_db(q) for q in bank]))
    know = {k: dict(c, site=site(c["url"])) for k, c in KNOW.items()}
    payload = encode({"courses": COURSES, "papers": papers, "know": know})
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    swt = open(os.path.join(HERE, "sw.js"), encoding="utf-8").read()
    version = hashlib.sha1((payload + tpl + swt).encode()).hexdigest()[:8]
    html = tpl.replace("__KEY__", KEY).replace("__BANK__", payload).replace("__VERSION__", version)
    os.makedirs(DIST, exist_ok=True)
    open(os.path.join(DIST, "index.html"), "w", encoding="utf-8", newline="\n").write(html)
    open(os.path.join(DIST, "sw.js"), "w", encoding="utf-8", newline="\n").write(swt.replace("__VERSION__", version))
    for fn in ("manifest.webmanifest",):
        open(os.path.join(DIST, fn), "w", encoding="utf-8", newline="\n").write(
            open(os.path.join(HERE, fn), encoding="utf-8").read())
    print(f"  built docs/ version {version}")


if __name__ == "__main__":
    validate()
    print("  Haskell bank structure OK (25 + %d questions, 5 options each, one answer, every wrong option has a why)" % len(BASICS))
    weeks = validate_db()
    print("  Databases structure OK: %d weekly (%s) + 20 + 20 mock, %d knowledge cards"
          % (len(WEEKLY), ", ".join(f"{w} {n}" for w, n in weeks.items()), len(KNOW)))
    all_db = WEEKLY + MOCK1 + MOCK2
    checked, read_only, problems = run_checks(all_db)
    if problems:
        sys.exit("Databases check FAILED:\n  " + "\n  ".join(problems))
    print(f"  {checked} Databases questions machine-checked on every option: all agree with the answer key")
    print(f"  {len(read_only)} checked by reading the slides (listed in SOURCES.md)")
    print(f"  checker self-test: all {self_test()} deliberately broken questions were caught")
    if "--ghc" in sys.argv:
        ghc_check()
        basics_check()
    build()
