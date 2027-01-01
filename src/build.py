"""Build the Revision Quiz (COM2413 Haskell + ECM2419 Databases) into ../docs (served by GitHub Pages).

python build.py           validate, run every Databases check, build
python build.py --ghc     also re-verify every Haskell answer with GHC (needs ghc on PATH)
python build.py --slides  also check every Knowledge keyword against the slide pages it cites (needs the PDFs and PyMuPDF)
"""
import base64, json, os, random, re, subprocess, sys, tempfile, hashlib
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "..", "docs")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "db"))
from bank import BANK  # noqa: E402
from basics import BASICS  # noqa: E402
from chapters import CHAPTERS  # noqa: E402
import hscheck  # noqa: E402
from weekly_a import WEEK_A  # noqa: E402
from weekly_b import WEEK_B  # noqa: E402
from mock import MOCK1, MOCK2  # noqa: E402
from know import KNOW  # noqa: E402
from sd.weekly import SD_WEEKLY  # noqa: E402
from sd.mock import SD_MOCK1, SD_MOCK2  # noqa: E402
from sd.know import SD_KNOW  # noqa: E402
from sec.topics import SEC_BANK  # noqa: E402
from sec.know import SEC_KNOW  # noqa: E402
from cards.check import unsupported, number, reverse  # noqa: E402
from cards import uml as UML  # noqa: E402
from cards.clarity import problems as clarity, gloss_text  # noqa: E402
from cards.hs import HS_CARDS  # noqa: E402
from cards.db import DB_CARDS  # noqa: E402
from cards.sd import SD_CARDS  # noqa: E402
from cards.sec import SEC_CARDS  # noqa: E402
import kw  # noqa: E402
from kw import slides as kwslides  # noqa: E402

JAVA = "--java" in sys.argv  # run the ECM2414 Java checks (needs javac and java on PATH)

KEY = "ch7-lady-claude"
WEEKLY = WEEK_A + WEEK_B
DB_PAPERS = (("dbw", WEEKLY), ("dbm1", MOCK1), ("dbm2", MOCK2))

COURSES = [
    {"id": "hs", "label": "Haskell", "short": "COM2413", "sub": "COM2413 · Functional Programming"},
    {"id": "db", "label": "Databases", "short": "ECM2419", "sub": "ECM2419 · Database Theory and Design"},
    {"id": "sd", "label": "Software Dev", "short": "ECM2414", "sub": "ECM2414 · Software Development"},
    {"id": "sec", "label": "Security", "short": "ECM2426", "sub": "ECM2426 · Network and Computer Security"},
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

CH_TOPICS = [  # topic code, button title, button line, chip
    ["C1", "Ch 1", "Introduction", "Ch 1 · Intro"],
    ["C2", "Ch 2", "Basics", "Ch 2 · Basics"],
    ["C3", "Ch 3", "Lists", "Ch 3 · Lists"],
    ["C4", "Ch 4", "List comprehensions", "Ch 4 · Comprehensions"],
    ["C5", "Ch 5", "Tuples", "Ch 5 · Tuples"],
    ["C6", "Ch 6", "A design pattern", "Ch 6 · Design pattern"],
    ["C8", "Ch 8", "Higher-order functions", "Ch 8 · Higher-order"],
    ["C9", "Ch 9", "Conditionals", "Ch 9 · Conditionals"],
    ["C11", "Ch 11", "Data types", "Ch 11 · Data types"],
    ["C12", "Ch 12", "Type classes", "Ch 12 · Type classes"],
    ["C13", "Ch 13", "Arrays", "Ch 13 · Arrays"],
    ["C14", "Ch 14", "Lazy evaluation", "Ch 14 · Laziness"],
    ["C15", "Ch 15", "Monads", "Ch 15 · Monads"],
    ["C16", "Ch 16", "The IO monad", "Ch 16 · IO"],
    ["C17", "Ch 17", "Parallelism", "Ch 17 · Parallelism"],
    ["C18", "Ch 18", "Financial applications", "Ch 18 · Finance"],
]
HS_META["chapters"] = dict(course="hs", kind="practice", tab="Chapters", tabsub="Ch 1–18",
    kicker="Paper · Chapters", title="Chapter by chapter",
    blurb="{n} questions, one exam-style MCQ set per lecture (Ch 7 has its own paper). Rounds of ten.",
    topics=CH_TOPICS, results="COM2413 chapters quiz", endsub="Chapters", method="How to trace an expression",
    weak=[],
    steps=[
 "Find what is asked for: a value, a type, or the line that makes it work.",
 "Function application binds tightest: <code>f x + 1</code> is <code>(f x) + 1</code>.",
 "Unfold one step at a time: rewrite the call with the matching equation, then repeat.",
 "Patterns and guards are tried top to bottom; the first match wins.",
 "Lazy evaluation: only what the result needs is ever computed.",
 "For a fill-in, try each option in the gap and run the example by hand."
    ])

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

SD_WEEKS = [
    ["W1", "Week 1", "SDLC · nested classes", "W1 · SDLC, nested"],
    ["W2", "Week 2", "Concurrency I and II", "W2 · Threads"],
    ["W3", "Week 3", "Concurrency III · testing", "W3 · Data, testing"],
    ["W4", "Week 4", "JUnit · mocks · TDD", "W4 · Unit testing"],
    ["W5", "Week 5", "Version control · events", "W5 · VCS, events"],
    ["W7", "Week 7", "Patterns I and II", "W7 · Patterns I-II"],
    ["W8", "Week 8", "Patterns III · generics", "W8 · Patterns III, generics"],
    ["W9", "Week 9", "Collections · reflection", "W9 · Collections, reflection"],
    ["W10", "Week 10", "Sockets · RMI I", "W10 · Sockets, RMI"],
    ["W11", "Week 11", "RMI II", "W11 · RMI II"],
]
SD_MOCK_BLURB = ("2027 Section A format: {n} questions. Some have more than one correct answer, and you need all of them "
                 "for the marks. 4 marks each, as the class test says (not yet confirmed for the exam). Marked at the end.")
SD_META = {
    "sdw": dict(course="sd", kind="practice", tab="Weekly", tabsub="by week", kicker="ECM2414 · Weekly practice",
                title="Week by week", blurb="{n} questions, week by week, with real 2023/2024 exam questions mixed in. Rounds of ten.",
                topics=SD_WEEKS, results="ECM2414 weekly quiz", endsub="Weekly"),
    "sdm1": dict(course="sd", kind="exam", tab="Mock 1", tabsub="6 × 4 marks", kicker="ECM2414 · Mock paper",
                 title="Mock paper 1", blurb=SD_MOCK_BLURB, topics=[["SM1", "Mock 1", "", "Mock 1"]], marks=4,
                 results="ECM2414 Mock 1 quiz", endsub="Mock 1"),
    "sdm2": dict(course="sd", kind="exam", tab="Mock 2", tabsub="6 × 4 marks", kicker="ECM2414 · Mock paper",
                 title="Mock paper 2", blurb=SD_MOCK_BLURB, topics=[["SM2", "Mock 2", "", "Mock 2"]], marks=4,
                 results="ECM2414 Mock 2 quiz", endsub="Mock 2"),
}
for m in SD_META.values():
    m.update(explainLabel="Explanation", tagsLabel="By topic", method="", steps=[], weak=[])
SD_PAPERS = (("sdw", SD_WEEKLY), ("sdm1", SD_MOCK1), ("sdm2", SD_MOCK2))

SEC_META = {
    "sect": dict(course="sec", kind="practice", tab="Topics", tabsub="by exam question", kicker="ECM2426 · Recall drill",
                 title="Facts and calculations",
                 blurb="{n} questions on the facts, definitions and small calculations behind the written exam "
                       "(the real paper has no multiple choice). Rounds of ten.",
                 topics=[["Q1", "Q1", "Access control", "Q1 · Access control"],
                         ["Q2", "Q2", "Cryptography", "Q2 · Cryptography"],
                         ["Q3", "Q3", "Security protocols", "Q3 · Protocols"],
                         ["Q4A", "Q4 design", "SDL, principles, STRIDE", "Q4 · Secure design"],
                         ["Q4B", "Q4 flaws", "Injection, access control, OWASP", "Q4 · Vulnerabilities"],
                         ["Q4C", "Q4 testing", "SAST, DAST, supply chain, AI", "Q4 · Testing and beyond"]],
                 results="ECM2426 recall quiz", endsub="Topics"),
}
for m in SEC_META.values():
    m.update(explainLabel="Explanation", tagsLabel="By topic", method="", steps=[], weak=[])
SEC_PAPERS = (("sect", SEC_BANK),)

# ------------------------------------------------------------------ flashcard decks (one per course)
HS_CARD_TOPICS = CH_TOPICS[:6] + [["C7", "Ch 7", "Types and classes", "Ch 7 · Types"]] + CH_TOPICS[6:] + \
                 [["PB", "Prelude", "Basic functions", "Prelude"]]
CARD_BLURB = ("{n} flashcards, each cut from material the app has already checked{how}. "
              "Read the front, say the answer in your head, flip, then be honest.")
CARD_META = {
    "hsf": dict(course="hs", topics=HS_CARD_TOPICS, results="COM2413 flashcards", kicker="COM2413 · Flashcards",
                how=" (GHC-checked questions and their reference cards)"),
    "dbf": dict(course="db", topics=WEEKS, results="ECM2419 flashcards", kicker="ECM2419 · Flashcards",
                how=" (the knowledge cards, with slide refs)"),
    "sdf": dict(course="sd", topics=SD_WEEKS, results="ECM2414 flashcards", kicker="ECM2414 · Flashcards",
                how=" (the knowledge cards, with slide refs)"),
    "secf": dict(course="sec", topics=SEC_META["sect"]["topics"], results="ECM2426 flashcards", kicker="ECM2426 · Flashcards",
                 how=" (the knowledge cards, with handout refs)"),
}
for m in CARD_META.values():
    m.update(kind="cards", tab="Cards", tabsub="flip and recall", title="Flashcards", round=20,
             blurb=CARD_BLURB.replace("{how}", m.pop("how")), endsub="Cards", explainLabel="", tagsLabel="By topic",
             method="", steps=[], weak=[])
CARD_DECKS = (("hsf", number(HS_CARDS)), ("dbf", number(DB_CARDS)), ("sdf", number(SD_CARDS)), ("secf", number(SEC_CARDS)))

# Names decks (added 2026-12-29): the reverse of every term card. The front gives a meaning, you say the exact term.
# Built from the Cards decks, so they carry no fact of their own; only weeks/topics that have term cards get a button.
NAME_OF = {"dbf": "dbn", "sdf": "sdn", "secf": "secn"}
for pid, deck in list(CARD_DECKS):
    if pid not in NAME_OF:
        continue
    rev = reverse(deck)
    assert rev, f"{pid}: no term cards, so no Names deck"
    m = CARD_META[pid]
    used = {c["topic"] for c in rev}
    CARD_META[NAME_OF[pid]] = dict(m, tab="Names", tabsub="say the term", title="Name it",
        topics=[t for t in m["topics"] if t[0] in used], results=m["results"].replace("flashcards", "names"),
        kicker=m["kicker"].replace("Flashcards", "Names"),
        blurb=("{n} cards, the reverse of the term cards: the front says what something is or does, "
               "you say its exact name from the slides, then flip. Exams mark the name, so this is the drill for it."))
    CARD_DECKS += ((NAME_OF[pid], rev),)

# ------------------------------------------------------------------ "My weeks": questions and cards from the units you tick
# A set paper owns no questions. The app gathers them from `sources` (practice papers and the deck, never the mocks),
# so progress is shared with the other tabs. `unitOf` maps a source topic onto a unit (Ch 7 paper -> C7, basics -> Prelude).
SET_META = {
    "hss": dict(course="hs", topics=HS_CARD_TOPICS, sources=["chapters", "ch7", "basics", "hsf"],
                unitOf={"7.1": "C7", "7.2": "C7", "B.1": "PB", "B.2": "PB"}, tab="My chapters", unit="chapter",
                results="COM2413 chosen chapters", kicker="COM2413 · Your chapters"),
    "dbs": dict(course="db", topics=WEEKS, sources=["dbw", "dbf", "dbn"], unitOf={}, tab="My weeks", unit="week",
                results="ECM2419 chosen weeks", kicker="ECM2419 · Your weeks"),
    "sds": dict(course="sd", topics=SD_WEEKS, sources=["sdw", "sdf", "sdn"], unitOf={}, tab="My weeks", unit="week",
                results="ECM2414 chosen weeks", kicker="ECM2414 · Your weeks"),
    "secs": dict(course="sec", topics=SEC_META["sect"]["topics"], sources=["sect", "secf", "secn"], unitOf={}, tab="My topics",
                 unit="topic", results="ECM2426 chosen topics", kicker="ECM2426 · Your topics"),
}
for m in SET_META.values():
    m.update(kind="set", tabsub="questions + cards", title=f"Only the {m['unit']}s you've studied",
             blurb=f"Tick the {m['unit']}s you've covered, then practise questions, flashcards or both from those {m['unit']}s only. "
                   "Progress is shared with the other tabs; the mock papers stay in their own tabs.",
             endsub=m["tab"], explainLabel="", tagsLabel=f"By {m['unit']}", method="", steps=[], weak=[])


def validate_sets(papers):
    """Every source exists in the same course and is not a mock; every source item lands in a unit;
    every unit has something to practise. Returns {set id: (questions, cards)}."""
    by_id, out = {p["id"]: p for p in papers}, {}
    for sid, m in SET_META.items():
        units, used, nq, nc = {t[0] for t in m["topics"]}, set(), 0, 0
        for src in m["sources"]:
            p = by_id[src]
            assert p["course"] == m["course"] and p["kind"] in ("practice", "cards"), f"{sid}: bad source {src}"
            for q in p["questions"]:
                u = m["unitOf"].get(q["topic"], q["topic"])
                assert u in units, f"{sid}: {q['id']} topic {q['topic']} is not a unit"
                used.add(u)
                nc += p["kind"] == "cards"
                nq += p["kind"] != "cards"
        assert used == units, f"{sid}: units with nothing to practise: {sorted(units - used)}"
        out[sid] = (nq, nc)
    return out
COURSE_KNOW = {"db": KNOW, "sd": SD_KNOW, "sec": SEC_KNOW}
HS_BY_ID = {q["id"]: q for q in BANK + BASICS + CHAPTERS}
HS_STEPS = {"steps-" + k: m for k, m in HS_META.items()}
HS_PAPER_OF = {**{q["id"]: "Ch 7 paper" for q in BANK}, **{q["id"]: "Basic functions paper" for q in BASICS},
               **{q["id"]: "Chapters paper" for q in CHAPTERS}}


def card_source(course, src):
    """(source text the card must stay inside, label shown under the card, link or "")."""
    if course != "hs":
        k = COURSE_KNOW[course][src]
        return k["title"] + " " + k["body"], ("Slides: " if course != "sec" else "Handout: ") + k["src"], k["url"]
    if src in HS_STEPS:
        m = HS_STEPS[src]
        return re.sub(r"<[^>]+>", " ", " ".join(m["steps"])).replace("&gt;", ">").replace("&lt;", "<"), \
            m["tab"] + " paper · " + m["method"], ""
    q = HS_BY_ID[src]
    right = q["options"][0][0]
    text = " ".join([q.get("prompt", ""), q.get("code", ""), right, q["explain"], q.get("ref", ""), q.get("note", ""),
                     q["name"]] + [w for _, w in q["options"][1:]])
    checked = bool(q.get("check")) or src in {x["id"] for x in BANK}
    return text, f"{HS_PAPER_OF[src]}, question {src}" + (" · checked with GHC" if checked else " · from the slides"), ""


def validate_cards(ids):
    """Structure, coverage and the no-new-facts word check. Returns {deck: {topic: count}}."""
    counts, problems = {}, []
    for pid, deck in CARD_DECKS:
        m = CARD_META[pid]
        course, topics = m["course"], {t[0] for t in m["topics"]}
        counts[pid] = {}
        fronts = set()
        for c in deck:
            i = c["id"]
            assert i not in ids, f"duplicate id {i}"
            ids.add(i)
            assert c["topic"] in topics, (i, c["topic"])
            counts[pid][c["topic"]] = counts[pid].get(c["topic"], 0) + 1
            if course == "hs":
                assert c["src"] in HS_BY_ID or c["src"] in HS_STEPS, f"{i}: unknown source {c['src']}"
            else:
                assert c["src"] in COURSE_KNOW[course], f"{i}: unknown knowledge card {c['src']}"
            assert c["front"].strip() and c["back"].strip(), i
            if not (len(c["front"]) <= (260 if c.get("rev") else 200) and len(c["back"]) <= 420):   # a reverse front = label + meaning
                problems.append(f"{i}: too long for a flashcard ({len(c['front'])}/{len(c['back'])})")
            for t, e in c.get("terms") or []:
                if not (len(t) <= 60 and len(e) <= 170):
                    problems.append(f"{i}: term {t!r} or its meaning is too long for the phone ({len(t)}/{len(e)})")
            if c.get("terms"):
                names = [t for t, _ in c["terms"]]
                assert len(set(names)) == len(names) and len(names) >= 2, f"{i}: a term card needs 2+ different terms"
            if c.get("uml"):
                if c["uml"] not in UML.DIAGRAMS:
                    problems.append(f"{i}: unknown UML diagram {c['uml']!r}")
                else:
                    problems += [f"{i}: {p}" for p in UML.problems(c["uml"])]
            unclear = clarity(c)
            if unclear:
                problems.append(f"{i} {c['front'][:50]!r}: UNCLEAR: {'; '.join(unclear)}")
            if c["front"] in fronts:
                problems.append(f"{i}: duplicate front in {pid}")
            fronts.add(c["front"])
            for s in [c["front"], c["back"]] + [x for t in c.get("terms") or [] for x in t]:
                assert s.count("`") % 2 == 0 and "``" not in s, f"{i}: unbalanced or nested backticks"
                if course != "hs":
                    if stray_star(s):
                        problems.append(f"{i}: unescaped * outside code in {s[:60]!r}")
            miss = unsupported(c, card_source(course, c["src"])[0] + " " + gloss_text(c))   # + full names of its acronyms
            if miss:
                problems.append(f"{i} [{c['src']}] {c['front'][:50]!r}: not in its source: {', '.join(miss)}")
        if pid in NAME_OF.values():
            assert all(counts[pid].get(t[0], 0) >= 1 for t in m["topics"]), f"{pid}: an empty topic button: {counts[pid]}"
            continue
        assert all(counts[pid].get(t[0], 0) >= 3 for t in m["topics"]), f"{pid}: a topic has fewer than 3 cards: {counts[pid]}"
        if course != "hs":
            unused = set(COURSE_KNOW[course]) - {c["src"] for c in deck}
            assert not unused, f"{pid}: knowledge cards with no flashcard: {sorted(unused)}"
    if problems:
        sys.exit(f"Flashcard check FAILED ({len(problems)} problems: a card says something its source does not, or is unclear):\n  "
                 + "\n  ".join(problems))
    return counts


def self_test_cards():
    """Plant a fact from nowhere on every card: the word check must catch every one."""
    n, missed = 0, []
    for pid, deck in CARD_DECKS:
        course = CARD_META[pid]["course"]
        for c in deck:
            bad = dict(c, back=c["back"] + " It was first proposed in Zanzibar by Quokka.")
            n += 1
            if not unsupported(bad, card_source(course, c["src"])[0]):
                missed.append(c["id"])
            if c.get("terms"):
                planted = [list(t) for t in c["terms"]]
                planted[-1][1] += " It was first proposed in Zanzibar by Quokka."
                if not unsupported(dict(c, terms=planted), card_source(course, c["src"])[0]):
                    missed.append(c["id"] + " (meaning)")
    assert not missed, f"card self-test: the word check did NOT catch {missed}"
    # a diagram card (2026-12-30): a class and a method planted in its diagram must be caught too
    for pid, deck in CARD_DECKS:
        course = CARD_META[pid]["course"]
        for c in (c for c in deck if c.get("uml")):
            d = UML.DIAGRAMS[c["uml"]]
            keep = d["classes"]
            d["classes"] = dict(keep, ZanzibarQuokka=dict(x=0, y=0, w=10, ops=[("quokkaMethod()", False)]))
            try:
                if not unsupported(c, card_source(course, c["src"])[0]):
                    missed.append(c["id"] + " (diagram)")
            finally:
                d["classes"] = keep
            n += 1
    assert not missed, f"card self-test: the word check did NOT catch a planted diagram class in {missed}"
    # the clarity check: a bare label, a fragment answer and an unexplained acronym must each be caught on every card
    for _, deck in CARD_DECKS:
        for c in deck:
            fam = "terms" if c.get("terms") else "family" if c.get("family") else None
            short = dict(c, **{fam: [[t, "a fragment"] for t, _ in c[fam]]}) if fam else dict(c, back="m1 ⊕ m2.")
            for bad in (dict(c, front="STRIDE?"), short, dict(c, back=c["back"] + " See the QZX rules.")):
                if not clarity(bad):
                    missed.append(c["id"])
    assert not missed, f"card self-test: the clarity check did NOT catch {missed}"
    return n


def pack_card(c, course, chips):
    _, label, url = card_source(course, c["src"])
    name = re.sub(r"[`*]", "", c["front"])
    return {"id": c["id"], "card": True, "topic": c["topic"], "tags": [chips[c["topic"]]], "front": c["front"],
            "back": c["back"], "src": label, "url": url, "site": site(url) if url else "", "name": name if len(name) <= 60 else name[:57] + "...",
            "explain": "", "code": "", "options": [],
            "terms": c.get("terms") or c.get("family") or [], "pick": c.get("pick", -1), "rev": bool(c.get("rev")),
            "uml": UML.svg(c["uml"]) if c.get("uml") else ""}


# ------------------------------------------------------------------ Haskell (unchanged)
def validate():
    ids = set()
    chapter_topics = {t[0] for t in CH_TOPICS}
    for q in BANK + BASICS + CHAPTERS:
        assert q["id"] not in ids, q["id"]
        ids.add(q["id"])
        assert q["topic"] in ("7.1", "7.2", "B.1", "B.2") or (q["id"].startswith("H") and q["topic"] in chapter_topics), q["id"]
        if q["id"].startswith("B"):
            assert q.get("prompt") and q.get("ref") and q.get("check"), q["id"]
        if q["id"].startswith("H"):
            assert q.get("prompt") and q.get("ref") and "check" in q and q["tags"], q["id"]
            for s in [q["prompt"], q["explain"], q["ref"]] + [w for _, w in q["options"][1:]]:
                assert s.count("`") == 0, f"{q['id']}: no backticks in chapter prose (infix code would break the renderer)"
            if q.get("kind") == "text":
                assert all(t.count("`") == 0 for t, _ in q["options"]), q["id"]
        assert len(q["options"]) == 5, q["id"]
        texts = [t for t, _ in q["options"]]
        assert len(set(texts)) == 5, f"duplicate option in {q['id']}"
        assert q["options"][0][1] is None, f"{q['id']}: first option must be the correct one"
        for t, w in q["options"][1:]:
            assert w, f"{q['id']}: wrong option without why: {t}"
        assert q["explain"], q["id"]
    assert len(BANK) == 25, len(BANK)
    assert len(BASICS) >= 30, len(BASICS)
    per = {}
    for q in CHAPTERS:
        per[q["topic"]] = per.get(q["topic"], 0) + 1
    assert all(per.get(t[0], 0) >= 5 for t in CH_TOPICS), per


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
    ids = {q["id"] for q in BANK + BASICS + CHAPTERS}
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


def validate_mcq(papers, meta, know, ids, mock_size):
    """validate_db's rules for any later MCQ course. Returns {paper: {topic: count}}."""
    counts = {}
    for pid, bank in papers:
        m = meta[pid]
        topics = {t[0] for t in m["topics"]}
        counts[pid] = {}
        for q in bank:
            i = q["id"]
            assert i not in ids, f"duplicate id {i}"
            ids.add(i)
            assert q["topic"] in topics, (i, q["topic"])
            counts[pid][q["topic"]] = counts[pid].get(q["topic"], 0) + 1
            assert q["prompt"] and q["explain"] and q["src"] and q["name"] and q["tags"], i
            assert len(q["options"]) == 4, i
            assert len({t for t, _ in q["options"]}) == 4, f"{i}: duplicate option"
            assert all(w for _, w in q["options"]), f"{i}: option without a why"
            assert q["ans"] and sorted(set(q["ans"])) == sorted(q["ans"]) and all(0 <= a < 4 for a in q["ans"]), i
            assert len(q["ans"]) < 4, f"{i}: every option correct"
            assert q["know"] and all(k in know for k in q["know"]), f"{i}: unknown knowledge card {q['know']}"
            for x in _strings(q):
                assert x.count("`") % 2 == 0, f"{i}: unbalanced backticks in {x[:50]!r}"
                assert "``" not in x, f"{i}: nested or empty backticks"
            for x in [q["prompt"], q["explain"]] + [y for o in q["options"] for y in o]:
                assert not stray_star(x), f"{i}: unescaped * outside code in {x[:60]!r}"
            assert "\\*" not in q["name"] + q.get("code", ""), f"{i}: name and code are shown as typed"
            says_multi = "Select all that apply" in q["prompt"]
            if m["kind"] == "practice":
                assert says_multi == (len(q["ans"]) > 1), f"{i}: 'Select all that apply' must appear exactly on multi-answer questions"
            else:
                assert not says_multi, f"{i}: a mock question must not reveal how many answers are correct"
                assert len(bank) == mock_size, (pid, len(bank))
        if m["kind"] == "practice":
            assert all(counts[pid].get(t[0], 0) >= 5 for t in m["topics"]), counts[pid]
    for k, c in know.items():
        assert c["title"] and c["body"] and c["src"] and c["url"].startswith("https://"), k
        assert c["body"].replace("\\*", "").count("`") % 2 == 0, k
        assert not stray_star(c["body"]), f"knowledge card {k}: unescaped *"
    return counts


def run_checks(questions):
    """Run every check on every option. Returns (checked, read_only, problems)."""
    checked, read_only, problems = 0, [], []
    for q in questions:
        if not q.get("check"):
            read_only.append(q["id"]); continue
        if getattr(q["check"], "java", False) and not JAVA:
            SKIPPED.append(q["id"]); continue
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


SKIPPED = []  # Java-checked questions skipped because --java was not given


def self_test_keys(questions):
    """Every machine-checked question with a wrong answer key must be caught."""
    broken = [dict(q, id=q["id"] + "/key", ans=[(q["ans"][0] + 1) % 4]) for q in questions
              if q.get("check") and (JAVA or not getattr(q["check"], "java", False))]
    _, _, problems = run_checks(broken)
    caught = {p.split(":")[0].split(" option")[0] for p in problems}
    missed = [b["id"] for b in broken if b["id"] not in caught]
    assert not missed, f"self-test: the checker did NOT catch {missed}"
    return len(broken)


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


# ------------------------------------------------------------------ the Knowledge page (keyword flowcharts, src/kw/)
KEYWORDS = {m: kw.load(m) for m in kw.MODS}


def validate_keywords():
    know = {**KNOW, **SD_KNOW, **SEC_KNOW}
    problems = kw.check(KEYWORDS, know)
    problems += [f"{i}: relates to nothing" for i, r in kw.tags(KEYWORDS).items() if not r]
    if problems:
        sys.exit(f"Knowledge page check FAILED ({len(problems)} problems):\n  " + "\n  ".join(problems))
    print("  Knowledge page OK: " + "; ".join(f"{m} {len(w)} keywords in {len(t)} topics" for m, (t, w) in KEYWORDS.items()) +
          "; each one is on its flowchart once, explained, and related to another; no arrows cross")
    if "--slides" not in sys.argv:
        print("  Knowledge keywords NOT re-checked against the slides: add --slides")
        return
    if not kwslides.available():
        sys.exit("--slides needs PyMuPDF and the lecture PDFs (see src/kw/slides.py)")
    n, problems, caught, methods = kwslides.check(KEYWORDS, know)
    if problems:
        sys.exit(f"Knowledge slide check FAILED ({len(problems)} problems):\n  " + "\n  ".join(problems))
    assert caught == n, f"keyword self-test: only {caught} of {n} planted facts were caught"
    print(f"  all {n} keywords use only words from the slides they cite or their knowledge card; self-test: all {caught} planted facts were caught")
    print(f"  {methods} exam-method entries are not slide text: only the slides they cite were looked up")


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
    return {"en.wikipedia.org": "Wikipedia", "dev.mysql.com": "MySQL 8.0 manual", "docs.oracle.com": "Oracle Java docs",
            "refactoring.guru": "Refactoring.Guru", "junit.org": "JUnit", "git-scm.com": "Pro Git",
            "owasp.org": "OWASP", "cwe.mitre.org": "MITRE CWE"}.get(host, host)


def build():
    rng = random.Random(7)
    papers = []
    for pid, bank in (("ch7", BANK), ("basics", BASICS), ("chapters", CHAPTERS)):
        papers.append(dict(HS_META[pid], id=pid, questions=[pack(q, rng) for q in bank]))
    for pid, bank in DB_PAPERS:
        papers.append(dict(DB_META[pid], id=pid, questions=[pack_db(q) for q in bank]))
    for pid, bank in SD_PAPERS:
        papers.append(dict(SD_META[pid], id=pid, questions=[pack_db(q) for q in bank]))
    for pid, bank in SEC_PAPERS:
        papers.append(dict(SEC_META[pid], id=pid, questions=[pack_db(q) for q in bank]))
    for pid, deck in CARD_DECKS:  # appended last, so Cards is the last tab of each course
        m = CARD_META[pid]
        chips = {t[0]: t[3] for t in m["topics"]}
        papers.append(dict(m, id=pid, questions=[pack_card(c, m["course"], chips) for c in deck]))
    set_counts = validate_sets(papers)
    for sid, m in SET_META.items():  # after the decks, so "My weeks" is the last tab of each course
        papers.append(dict(m, id=sid, questions=[]))
    print("  My-weeks tabs OK: " + "; ".join(f"{sid} {q} questions + {c} cards" for sid, (q, c) in set_counts.items()) +
          "; every item lands in a unit, every unit has something to practise")
    assert not (set(KNOW) & set(SD_KNOW) or set(KNOW) & set(SEC_KNOW) or set(SD_KNOW) & set(SEC_KNOW)), \
        "knowledge card keys must be unique across courses"
    know = {k: dict(c, site=site(c["url"])) for k, c in {**KNOW, **SD_KNOW, **SEC_KNOW}.items()}
    payload = encode({"courses": COURSES, "papers": papers, "know": know, "kw": kw.pack(KEYWORDS, COURSES, know, site)})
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
    print("  Haskell bank structure OK (25 + %d + %d questions, 5 options each, one answer, every wrong option has a why)" % (len(BASICS), len(CHAPTERS)))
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
    ids = {q["id"] for _, b in DB_PAPERS for q in b} | {q["id"] for q in BANK + BASICS + CHAPTERS}
    sd_counts = validate_mcq(SD_PAPERS, SD_META, SD_KNOW, ids, mock_size=6)
    print("  ECM2414 structure OK: %d weekly (%s) + 6 + 6 mock, %d knowledge cards"
          % (len(SD_WEEKLY), ", ".join(f"{w} {n}" for w, n in sd_counts["sdw"].items()), len(SD_KNOW)))
    all_sd = SD_WEEKLY + SD_MOCK1 + SD_MOCK2
    SKIPPED.clear()
    checked, read_only, problems = run_checks(all_sd)
    if problems:
        sys.exit("ECM2414 check FAILED:\n  " + "\n  ".join(problems))
    print(f"  {checked} ECM2414 questions machine-checked on every option ({'Java checks ran' if JAVA else str(len(SKIPPED)) + ' Java checks SKIPPED: add --java'}); "
          f"{len(read_only)} checked by reading the slides")
    print(f"  ECM2414 checker self-test: all {self_test_keys(all_sd)} deliberately broken keys were caught")
    sec_counts = validate_mcq(SEC_PAPERS, SEC_META, SEC_KNOW, ids, mock_size=0)
    print("  ECM2426 structure OK: %d questions (%s), %d knowledge cards"
          % (len(SEC_BANK), ", ".join(f"{t} {n}" for t, n in sec_counts["sect"].items()), len(SEC_KNOW)))
    checked, read_only, problems = run_checks(SEC_BANK)
    if problems:
        sys.exit("ECM2426 check FAILED:\n  " + "\n  ".join(problems))
    print(f"  {checked} ECM2426 questions machine-checked on every option; {len(read_only)} checked by reading the handouts")
    print(f"  ECM2426 checker self-test: all {self_test_keys(SEC_BANK)} deliberately broken keys were caught")
    card_counts = validate_cards(ids)
    print("  Flashcards OK: " + "; ".join(f"{pid} {sum(c.values())} ({len(c)} topics)" for pid, c in card_counts.items()) +
          f"; every knowledge card has a flashcard; every card's words are in its source; every card is clear "
          "(a real question, a full answer, every acronym spelled out)")
    print(f"  flashcard self-test: all {self_test_cards()} cards with a planted fact, a bare label, a fragment answer "
          "and an unexplained acronym were caught")
    validate_keywords()
    if "--ghc" in sys.argv:
        ghc_check()
        basics_check()
        checked, read_only, bad = hscheck.run(CHAPTERS)
        if bad:
            sys.exit(f"{len(bad)} chapters question(s) failed the GHC check: {bad}")
        print(f"  {checked} chapters questions verified with GHC on every option; {len(read_only)} checked by reading the slides")
        n, missed = hscheck.self_test(CHAPTERS)
        assert not missed, f"chapters self-test: the checker did NOT catch {missed}"
        print(f"  chapters checker self-test: all {n} deliberately broken questions were caught")
    build()
