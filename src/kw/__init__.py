"""The Knowledge page: every keyword of a module on a flowchart, with its meaning, pros, cons and related keywords.

One text file per module (db.txt, sd.txt, sec.txt). The format, line by line:

  # topic-id | Title | Week 1 · L01-02 | link text to the next topic     a topic: one box on the module's main line
  = Part title                                                           a separate small flowchart inside the topic
  : a                                                                    one row of the chart: keywords, left to right
  : b < a : label | c < a, x : label                                     "b < a : label" = an arrow from a to b, with that label
  : [Box title] d, e, f < b : label                                      a box holding several keywords; the arrow goes to the box
  : g < ^ : label                                                        ^ = the box in the row above

  @ id | Name | knowledge-card keys | slide refs (instead of the card's own) | link (instead of the card's own)
  The meaning, one paragraph.
  > a numbered step                 | what you see | what it means        (exam-method entries only: steps, and rows of a table)
  + a pro          - a con          ~ related ids (db.fk for another module)          * an everyday or Minecraft picture
  ! words that are not on the slides, read against them and kept (only the --slides check uses this line)

Arrows only join neighbouring rows and never cross, so a chart stays readable on a phone. A keyword's tags are its
chart neighbours plus its ~ lines, both ways round, so they are never one-sided.

An entry with > or | lines is exam method, not slide text (2027-01-01, "Exam techniques"): the app says so above its
slide refs, and --slides checks only that the slides it cites exist, not its words.

Checks (build.py runs them): check() for the structure, and with --slides slides.py, which looks for every content
word of an entry in the slides it cites plus its knowledge card. That is a word check, not a meaning check.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MODS = ("db", "sd", "sec")
WORD_MAX = {1: 26, 2: 19, 3: 12, 4: 9}   # longest single word that fits a node when a row holds 1, 2, 3 or 4


def load(mod):
    topics, words, cur = [], {}, None
    for no, line in enumerate(open(os.path.join(HERE, mod + ".txt"), encoding="utf-8"), 1):
        line = line.strip()
        at = f"{mod}.txt:{no}"
        full = lambda i: i if "." in i or i == "^" else f"{mod}.{i}"   # noqa: E731
        if not line:
            continue
        mark, rest = line[0], line[1:].strip()
        if line[:2] == "# ":
            tid, title, sub, then = [x.strip() for x in (rest + " | " * 3).split("|")[:4]]
            topics.append(dict(id=f"{mod}/{tid}", title=title, sub=sub, then=then, parts=[]))
            cur = None
        elif line[:2] == "= ":
            topics[-1]["parts"].append(dict(title=rest, rows=[], edges=[]))
        elif line[:2] == ": ":
            t = topics[-1]
            if not t["parts"]:
                t["parts"].append(dict(title="", rows=[], edges=[]))
            row(t["parts"][-1], rest, full, at)
        elif line[:2] == "@ ":
            i, name, know, src, url = [x.strip() for x in (rest + " | " * 4).split("|")[:5]]
            assert full(i) not in words, f"{at}: {i} is defined twice"
            cur = words[full(i)] = dict(name=name, know=[k.strip() for k in know.split(",") if k.strip()], src=src, url=url,
                                        what="", steps=[], rows=[], pros=[], cons=[], rel=[], like="", mine=[], at=at)
        else:
            assert cur is not None, f"{at}: text outside a keyword"
            if line[:2] == "+ ":
                cur["pros"].append(rest)
            elif line[:2] == "- ":
                cur["cons"].append(rest)
            elif line[:2] == "> ":
                cur["steps"].append(rest)
            elif line[:2] == "| ":
                see, bar, means = rest.partition(" | ")
                assert bar and see.strip() and means.strip(), f"{at}: a table row needs two cells: | what you see | what it means"
                cur["rows"].append([see.strip(), means.strip()])
            elif line[:2] == "~ ":
                cur["rel"] += [full(x.strip()) for x in rest.split(",") if x.strip()]
            elif line[:2] == "! ":
                cur["mine"] += [x.strip() for x in rest.split(",")]
            elif line[:2] == "* ":
                cur["like"] = rest
            else:
                assert not cur["what"], f"{at}: a second paragraph (or a missing > | + - ~ * ! mark)"
                cur["what"] = line
    return topics, words


def row(part, text, full, at):
    """One ': ' line: a box, or keywords separated by |."""
    def split(s):   # "ids < parents : label"
        body, _, label = s.partition(" : ")
        ids, _, parents = body.partition("<")
        return ids.strip(), [x.strip() for x in parents.split(",") if x.strip()], label.strip()

    r, prev = len(part["rows"]), part["rows"][-1] if part["rows"] else None

    def link(parents, j):
        for q in parents:
            assert prev, f"{at}: an arrow into the first row"
            if q == "^":
                assert "box" in prev, f"{at}: ^ needs a box in the row above"
                part["edges"].append([r, -1, j])
            else:
                assert full(q) in prev["n"], f"{at}: {q} is not in the row above"
                assert "box" not in prev, f"{at}: {q} is inside a box, use ^"
                part["edges"].append([r, prev["n"].index(full(q)), j])

    if text.startswith("["):
        title, _, rest = text[1:].partition("]")
        ids, parents, label = split(rest)
        part["rows"].append(dict(box=title.strip(), n=[full(x.strip()) for x in ids.split(",")], l=[label]))
        link(parents, -1)
        return
    cells = [split(c) for c in text.split(" | ")]
    part["rows"].append(dict(n=[full(c[0]) for c in cells], l=[c[2] for c in cells]))
    for j, (_, parents, _) in enumerate(cells):
        link(parents, j)


def check(mods, know):
    """Structure. mods = {mod: (topics, words)}, know = every knowledge card. Returns a list of problems."""
    out, every = [], {i: w for _, ws in mods.values() for i, w in ws.items()}
    for mod, (topics, words) in mods.items():
        placed = {}
        for t in topics:
            if not t["parts"]:
                out.append(f"{t['id']}: no chart")
            for p in t["parts"]:
                for r, rw in enumerate(p["rows"]):
                    here = [e for e in p["edges"] if e[0] == r]
                    if "box" not in rw:
                        if len(rw["n"]) > 4:
                            out.append(f"{t['id']}: more than 4 keywords in a row: {rw['n']}")
                        if r and {e[2] for e in here} != set(range(len(rw["n"]))):
                            out.append(f"{t['id']}: a keyword with no arrow into it: {rw['n']}")
                        for i in rw["n"]:
                            for w in re.split(r"[\s-]+", every.get(i, {}).get("name", "")):
                                if len(w) > WORD_MAX.get(len(rw["n"]), 9):
                                    out.append(f"{i}: '{w}' is too long for a row of {len(rw['n'])}")
                    elif r and not here:
                        out.append(f"{t['id']}: box [{rw['box']}] has no arrow into it")
                    if any(a[1] < b[1] and a[2] > b[2] for a in here for b in here):
                        out.append(f"{t['id']}: arrows cross into {rw['n']}")
                    for i in rw["n"]:
                        if i in placed:
                            out.append(f"{i}: on the chart twice ({placed[i]}, {t['id']})")
                        placed[i] = t["id"]
        out += [f"{i}: on the chart but not explained" for i in placed if i not in words]
        out += [f"{i} ({w['at']}): explained but not on the chart" for i, w in words.items() if i not in placed]
        names = {}
        for i, w in words.items():
            texts = [w["name"], w["what"], w["like"]] + w["pros"] + w["cons"] + w["steps"] + [c for r in w["rows"] for c in r]
            if len(w["what"].split()) < 6:
                out.append(f"{i}: the meaning is a fragment")
            if len(w["what"]) > 520:
                out.append(f"{i}: the meaning is too long for the phone ({len(w['what'])})")
            if len(w["name"]) > 40 or any(len(x) > 150 for x in w["pros"] + w["cons"]):
                out.append(f"{i}: a name or a pro/con is too long")
            if any(len(x) > 320 for x in w["steps"]) or any(len(a) > 60 or len(b) > 220 for a, b in w["rows"]):
                out.append(f"{i}: a step or a table row is too long for the phone")
            if not w["know"] or any(k not in know for k in w["know"]):
                out.append(f"{i}: unknown knowledge card {w['know']}")
            if w["name"].lower() in names:
                out.append(f"{i}: same name as {names[w['name'].lower()]}")
            names[w["name"].lower()] = i
            for x in w["rel"]:
                if x not in every or x == i:
                    out.append(f"{i}: related to unknown keyword {x}")
            for x in texts:
                bare = re.sub(r"`[^`]*`", "", x)
                if x.count("`") % 2 or "``" in x or bare.count("**") % 2 or "*" in bare.replace("**", "").replace("\\*", ""):
                    out.append(f"{i}: unbalanced ` or * in {x[:50]!r}")
    return out


def method(w):
    """Exam method rather than slide text: an entry with steps or table rows."""
    return bool(w["steps"] or w["rows"])


def tags(mods):
    """Each keyword's related keywords: chart parents and children first, then the ~ lines, always both ways."""
    rel = {i: [] for _, ws in mods.values() for i in ws}

    def tie(a, b):
        if a != b:
            for x, y in ((a, b), (b, a)):
                if y not in rel[x]:
                    rel[x].append(y)
    for topics, _ in mods.values():
        for t in topics:
            for p in t["parts"]:
                for r, i, j in p["edges"]:
                    up, down = p["rows"][r - 1], p["rows"][r]
                    if i < 0 and j < 0:
                        continue                      # box to box: too loose to be a relation between two keywords
                    for a in up["n"] if i < 0 else [up["n"][i]]:
                        for b in down["n"] if j < 0 else [down["n"][j]]:
                            tie(a, b)
    for _, ws in mods.values():
        for i, w in ws.items():
            for x in w["rel"]:
                tie(i, x)
    return rel


def pack(mods, courses, know, site):
    """The payload: {mods: [{id, label, short, topics}], words: {id: {n, m, t, w, o, b, p, c, r, s, u, h, l}}}."""
    rel, words, out = tags(mods), {}, []
    for mod, (topics, ws) in mods.items():
        c = next(c for c in courses if c["id"] == mod)
        out.append(dict(id=mod, label=c["label"], short=c["short"], topics=topics))
        where = {i: t["id"] for t in topics for p in t["parts"] for r in p["rows"] for i in r["n"]}
        for i, w in ws.items():
            k = know[w["know"][0]]
            e = dict(n=w["name"], m=mod, t=where[i], w=w["what"], r=rel[i],
                     s=w["src"] or "; ".join(dict.fromkeys(know[x]["src"] for x in w["know"])), u=w["url"] or k["url"], h=site(w["url"] or k["url"]))
            for key, val in (("o", w["steps"]), ("b", w["rows"]), ("p", w["pros"]), ("c", w["cons"]), ("l", w["like"])):
                if val:
                    e[key] = val
            words[i] = e
    return dict(mods=out, words=words)
