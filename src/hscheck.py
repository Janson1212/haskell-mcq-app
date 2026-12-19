"""GHC checks for the COM2413 chapters paper (chapters.py). Used by build.py --ghc.

Every module gets HDR first: list-only versions of the Foldable functions (as the
course teaches them), plus Data.List, Data.Array, Data.Char and par/pseq.
Results are cached by source, so the self-test (which re-checks deliberately broken
copies of every question) costs almost nothing extra.
"""
import os, subprocess, tempfile

LISTFNS = "length, sum, product, foldr, elem, notElem, maximum, minimum, null, concat, concatMap, and, or, any, all"
HDR = f"""module T where
import Prelude hiding ({LISTFNS})
import qualified Prelude as P
import Data.List hiding ({LISTFNS}, insert)
import Data.Array
import Data.Char
import GHC.Conc (par, pseq)
length :: [a] -> Int
length = P.length
sum :: Num a => [a] -> a
sum = P.sum
product :: Num a => [a] -> a
product = P.product
foldr :: (a -> b -> b) -> b -> [a] -> b
foldr = P.foldr
elem :: Eq a => a -> [a] -> Bool
elem = P.elem
notElem :: Eq a => a -> [a] -> Bool
notElem = P.notElem
maximum :: Ord a => [a] -> a
maximum = P.maximum
minimum :: Ord a => [a] -> a
minimum = P.minimum
null :: [a] -> Bool
null = P.null
concat :: [[a]] -> [a]
concat = P.concat
concatMap :: (a -> [b]) -> [a] -> [b]
concatMap = P.concatMap
and :: [Bool] -> Bool
and = P.and
or :: [Bool] -> Bool
or = P.or
any :: (a -> Bool) -> [a] -> Bool
any = P.any
all :: (a -> Bool) -> [a] -> Bool
all = P.all
"""

_DIR = tempfile.mkdtemp(prefix="hscheck-")
_cache = {}


def _write(src):
    f = os.path.join(_DIR, "T.hs")
    with open(f, "w", encoding="utf-8", newline="\n") as h:
        h.write(src)
    return f


def ghci(defs, expr):
    """(stdout, stderr) of evaluating expr with defs loaded."""
    key = ("ghci", defs, expr)
    if key not in _cache:
        f = _write(HDR + defs + "\n")
        r = subprocess.run(["ghci", "-v0", "-ignore-dot-ghci", f], input=expr + "\n", capture_output=True,
                           text=True, encoding="utf-8", errors="replace", cwd=_DIR, timeout=300)
        _cache[key] = (r.stdout.strip(), r.stderr.strip())
    return _cache[key]


def compile_err(defs):
    """'' if defs compile, otherwise GHC's error text."""
    key = ("ghc", defs)
    if key not in _cache:
        f = _write(HDR + defs + "\n")
        r = subprocess.run(["ghc", "-fno-code", "-v0", f], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", cwd=_DIR, timeout=300)
        _cache[key] = "" if r.returncode == 0 else (r.stderr.strip() or "failed")
    return _cache[key]


def compiles(defs):
    return compile_err(defs) == ""


def check(q):
    """(ok, note) for one question."""
    c = q["check"]
    opts = [t for t, _ in q["options"]]
    right, wrongs = opts[0], opts[1:]
    kind = c[0]
    if kind == "eval":
        defs, expr = c[1], c[2]
        out, err = ghci(defs, expr)
        want = c[3] if len(c) > 3 else right
        ok = out == want and "rror" not in err and "xception" not in err
        if len(c) == 3:  # options are GHCi values: no wrong option may print the same
            ok = ok and all(w != out for w in wrongs)
        return ok, f"ghci: {out or err[:100]}"
    if kind == "type":
        defs, expr = c[1], c[2]
        inferred = " ".join(ghci(defs, f":t {expr}")[0].split()).split(" :: ", 1)[-1]
        def same(sig):
            return compiles(f"{defs}\nchkA :: {sig}\nchkA = {expr}\nchkB :: {inferred}\nchkB = chkA\n")
        ok = bool(inferred) and same(right) and not any(same(w) for w in wrongs)
        return ok, f"ghci: {inferred}"
    if kind == "fill":
        template, expr, want = c[1], c[2], c[3]
        outs = [ghci(template.replace("XXXX", t), expr)[0] for t in opts]
        ok = outs[0] == want and all(o != want for o in outs[1:])
        return ok, "outputs: " + " | ".join(o or "(no output)" for o in outs)
    if kind == "only":
        template = c[1]
        res = [compiles(template.replace("XXXX", t)) for t in opts]
        ok = res[0] and not any(res[1:])
        return ok, "compiles: " + " ".join("Y" if r else "n" for r in res)
    if kind == "crash":
        out, err = ghci(c[1], c[2])
        ok = "xception" in err
        return ok, "crashes: " + (err.splitlines()[0][:90] if err else f"NO (printed {out!r})")
    if kind == "err":
        defs, expr, text = c[1], c[2], c[3]
        e = compile_err(f"{defs}\nchkErr = {expr}\n")
        ok = text in e
        return ok, "error: " + (text if ok else (e[:90] or "it compiled"))
    return False, f"unknown check {kind!r}"


def run(bank, verbose=True):
    """Check every question with a check. Returns (checked, read_only_ids, bad_ids)."""
    checked, read_only, bad = 0, [], []
    for q in bank:
        if not q.get("check"):
            read_only.append(q["id"]); continue
        checked += 1
        ok, note = check(q)
        if not ok:
            bad.append(q["id"])
        if verbose or not ok:
            print(f"  {'OK ' if ok else 'BAD'} {q['id']:7} {q['name'][:22]:22} {note[:110]}")
    return checked, read_only, bad


def self_test(bank):
    """Break every checked question on purpose; the checker must reject each one."""
    broken = []
    for q in bank:
        c = q.get("check")
        if not c:
            continue
        if c[0] in ("crash", "err"):
            broken.append(dict(q, id=q["id"] + "/x", check=(c[0], c[1], "0") + tuple(c[3:])))
        else:  # mark a wrong option as the answer: swap options 0 and 1
            o = list(q["options"])
            o[0], o[1] = (o[1][0], None), (o[0][0], o[1][1])
            if c[0] == "eval" and len(c) > 3:  # prose options: break the expected value instead
                broken.append(dict(q, id=q["id"] + "/x", check=(c[0], c[1], c[2], c[3] + " ")))
            else:
                broken.append(dict(q, id=q["id"] + "/x", options=o))
    missed = [b["id"] for b in broken if check(b)[0]]
    return len(broken), missed
