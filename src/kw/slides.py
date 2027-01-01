"""python build.py --slides: check every keyword against the lecture slides themselves.

Each entry's name, meaning, pros and cons may only use content words that appear in the slide pages it cites, in its
knowledge card, or in the full name of an acronym it uses (cards/clarity.py GLOSS). The "Picture it" line (*) is a
comparison, not course content, so it is left out. A "! word, word" line in the .txt file lists words that are not on the
slides but were read against them and say the same thing: each one is a decision someone made, so keep the lists short. The PDFs are not in this repo (course material), so this runs only
where they are: the folder above the repo's parent, or SLIDES_DIR. Needs PyMuPDF.
It is a word check, not a meaning check: a fact turned round with the slides' own words would pass.
Exam-method entries (steps or table rows) are not slide text, so only the slide pages they cite are looked up.
"""
import glob
import os
import re
import unicodedata

from cards.check import variants, words, STOP
from cards.clarity import GLOSS, acronyms

ROOT = os.environ.get("SLIDES_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..")
DB, SD, SEC = "data structure/2026_ECM2419_", "software dev/ECM2414_", "security/2026-ecm2426-handout"
DECKS = {f"L{n:02d}": f"{DB}L{n:02d}.pdf" for n in range(1, 22)}
DECKS.update({
    "SDLC": SD + "SDLC*", "Nested classes": SD + "21_Nested*", "Concurrency1": SD + "22_Conc*", "Concurrency2": SD + "Concurrency2*",
    "Concurrency3": SD + "Concurrency3*", "Testing": SD + "Testing*", "JUnit": SD + "JUnit*", "Test Suites": SD + "Test Suites*",
    "VC": SD + "VC*", "Events": SD + "Events*", "Design Patterns1": SD + "Design Patterns1*", "Design Patterns2": SD + "Design Patterns2*",
    "Design Patterns3": SD + "Design Patterns3*", "Generics": SD + "Generics*", "Collections": SD + "Collections*",
    "Reflection": SD + "Reflection*", "Sockets": SD + "Sockets*", "RMI": SD + "RMI.pdf", "RMI2": SD + "RMI2.pdf",
    "H03 part 1": SEC + "-03*part01*", "H03 part 2": SEC + "-03*part02*", "H04": SEC + "-04*", "H05": SEC + "-05*", "H06": SEC + "-06*", "H07": SEC + "-07*", "H08": SEC + "-08*",
    "H13": SEC + "-13*", "H14": SEC + "-14*", "H15-16": SEC + "-15*", "H17-18": SEC + "-17*", "H19": SEC + "-19*", "H20": SEC + "-20*",
    "Ch05": SEC + "_chapter-05*", "Ch06": SEC + "_chapter-06*"})

# Words that only join or rephrase, and carry no course fact. Words like "all", "only", "never", "not" are NOT here.
GLUE = set("""
just because instead therefore while during after before until every several another whose without within itself themselves
needs need lets let makes making made comes come goes going gone puts put keeps keep takes took gets got says call called calls
new old own real simple whole useful picture turns turn way ways good better best like such still even then again
person people someone anyone nobody everybody everything anything nothing something
""".split())

_cache = {}


def page(deck, n):
    import pymupdf
    if deck not in _cache:
        hit = glob.glob(os.path.join(ROOT, DECKS[deck]))
        assert hit, f"no PDF for {deck} ({DECKS[deck]})"
        _cache[deck] = [unicodedata.normalize("NFKC", p.get_text()) for p in pymupdf.open(sorted(hit)[0])]
    assert 1 <= n <= len(_cache[deck]), f"{deck} has no slide {n}"
    return _cache[deck][n - 1]


def pages(src):
    """'L17 s12-14, s18; H05 s7' -> the text of those slides."""
    out = []
    for ref in filter(None, (r.strip() for r in src.split(";"))):
        m = re.fullmatch(r"(.+?) (s\d[\d\s,s-]*)", ref)
        assert m and m[1] in DECKS, f"can't read the slide reference {ref!r}"
        for a, b in re.findall(r"s?(\d+)(?:-(\d+))?", m[2]):
            out += [page(m[1], n) for n in range(int(a), int(b or a) + 1)]
    return " ".join(out)


def card_refs(src):
    """The slide references of a knowledge card that name slides ("L17 s16-23; class test Q1" -> the first part only)."""
    keep = []
    for r in src.split(";"):
        m = re.match(r"\s*(.+?) (s\d[\d\s,s-]*)$", r)
        if m and m[1] in DECKS:
            keep.append(f"{m[1]} {m[2].strip()}")
    return "; ".join(keep)


def available():
    try:
        import pymupdf  # noqa: F401
    except ImportError:
        return False
    return all(glob.glob(os.path.join(ROOT, p)) for p in DECKS.values())


def unsupported(w, know):
    shown = " ".join([w["name"], w["what"]] + w["pros"] + w["cons"])
    source = " ".join([know[k]["body"] + " " + know[k]["title"] for k in w["know"]] + [pages(w["src"])] + [pages(card_refs(know[k]["src"])) for k in w["know"]] +
                      [GLOSS[a] for a in acronyms(shown) if a in GLOSS])
    have = set().union(*(variants(x) for x in words(source)))
    need = {x for x in words(shown) if len(x) >= 3 and not x.isdigit() and x not in STOP and x not in GLUE} - set(w["mine"])
    return sorted(x for x in need if not (variants(x) & have))


def check(mods, know):
    """Returns (keywords checked, problems, how many planted facts were caught, exam-method entries whose words were not checked)."""
    out, n, caught, methods = [], 0, 0, 0
    for _, ws in mods.values():
        for i, w in ws.items():
            if w["steps"] or w["rows"]:
                methods += 1
                try:
                    pages(w["src"])
                except AssertionError as e:
                    out.append(f"{i}: {e}")
                continue
            n += 1
            try:
                miss = unsupported(w, know)
            except AssertionError as e:
                out.append(f"{i}: {e}")
                continue
            if miss:
                out.append(f"{i} [{w['src'] or ','.join(w['know'])}]: not in its source: {', '.join(miss)}")
            caught += "quokka" in unsupported(dict(w, what=w["what"] + " It was first proposed by Quokka."), know)
    return n, out, caught, methods
