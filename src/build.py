"""Build the quiz into ../docs (served by GitHub Pages).

python3 build.py           build only
python3 build.py --ghc     also re-verify every answer with GHC (needs ghc on PATH)
"""
import base64, json, os, random, re, subprocess, sys, tempfile, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "..", "docs")
sys.path.insert(0, HERE)
from bank import BANK  # noqa: E402
from basics import BASICS  # noqa: E402

KEY = "ch7-lady-claude"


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


def build():
    rng = random.Random(7)
    papers = []
    for pid, bank in (("ch7", BANK), ("basics", BASICS)):
        papers.append({"id": pid, "questions": [pack(q, rng) for q in bank]})
    payload = encode({"papers": papers})
    version = hashlib.sha1((payload + open(os.path.join(HERE, "template.html")).read()
                            + open(os.path.join(HERE, "sw.js")).read()).encode()).hexdigest()[:8]
    html = open(os.path.join(HERE, "template.html")).read()
    html = html.replace("__KEY__", KEY).replace("__BANK__", payload).replace("__VERSION__", version)
    os.makedirs(DIST, exist_ok=True)
    open(os.path.join(DIST, "index.html"), "w").write(html)
    sw = open(os.path.join(HERE, "sw.js")).read().replace("__VERSION__", version)
    open(os.path.join(DIST, "sw.js"), "w").write(sw)
    for fn in ("manifest.webmanifest",):
        open(os.path.join(DIST, fn), "w").write(open(os.path.join(HERE, fn)).read())
    print(f"  built docs/ version {version}")


if __name__ == "__main__":
    validate()
    print("  bank structure OK (25 questions, 5 options each, one answer, every wrong option has a why)")
    if "--ghc" in sys.argv:
        ghc_check()
        basics_check()
    build()
