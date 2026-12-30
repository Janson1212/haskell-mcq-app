"""UML class diagrams for the design-pattern flashcards (added 2026-12-30).

The student has to draw these by hand in the ECM2414 exam (marked on the right classes, responsibilities and
relationships), so each diagram copies the slides' own generic diagram: the same class names, compartments,
methods and line styles. A card names one with C(..., uml="factory"); build.py packs the SVG made here and
holds every class name, method and label in it to the card's knowledge card with the word check.

Spec: classes (x, y, width, stereotype, abstract, attributes, operations as (text, abstract)) and edges
(kind, from, from side, to, to side). Kinds, as the slides draw them and Wikipedia's "Class diagram" page names them:
  ext    solid line, hollow triangle at the parent             (inheritance / generalization)
  real   dashed line, hollow triangle at the interface         (realization, <<realize>>)
  assoc  solid line, open arrowhead at the class it reaches    (association, navigable that way)
  dep    dashed line, open arrowhead at the supplier           (dependency)
  agg    solid line, hollow diamond at the whole               (aggregation, has-a)
Italic names are abstract (the slides put the abstract Creator and Product in italics).
"""
from html import escape

ROW, CW, FS = 15, 6.4, 11          # row height, a character's width at 11px (rough, for the fit check), font size
LEGEND = {
    "ext": "inheritance: extends (hollow triangle at the parent)",
    "real": "realization: implements (dashed, triangle at the interface)",
    "assoc": "association: refers to the class it points at",
    "dep": "dependency: uses or creates it (dashed)",
    "agg": "aggregation: has-a (hollow diamond at the whole)",
}

M = lambda t: (t, False)        # a concrete operation
A = lambda t: (t, True)         # an abstract operation, in italics

DIAGRAMS = {
    # Design Patterns1 s20
    "factory": dict(
        classes={
            "Product": dict(x=10, y=10, w=130, abstract=True),
            "Creator": dict(x=200, y=10, w=190, abstract=True, ops=[A("factoryMethod() : Product"), M("anotherMethod()")]),
            "ConcreteProduct": dict(x=10, y=150, w=130),
            "ConcreteCreator": dict(x=200, y=150, w=190, ops=[M("factoryMethod() : Product")]),
        },
        edges=[("ext", "ConcreteProduct", "t", "Product", "b"), ("ext", "ConcreteCreator", "t", "Creator", "b"),
               ("assoc", "ConcreteCreator", "l", "ConcreteProduct", "r")]),
    # Design Patterns2 s4 (the only slide that writes <<realize>> on its line, so only this diagram shows the word)
    "builder": dict(realize_label=True,
        classes={
            "Director": dict(x=10, y=10, w=130, ops=[M("construct()")]),
            "Builder": dict(x=230, y=10, w=130, st="interface", ops=[M("buildPart()")]),
            "Product": dict(x=10, y=150, w=130),
            "ConcreteBuilder": dict(x=230, y=150, w=130, ops=[M("buildPart()"), M("getPart()")]),
        },
        edges=[("agg", "Director", "r", "Builder", "l"), ("real", "ConcreteBuilder", "t", "Builder", "b"),
               ("dep", "ConcreteBuilder", "l", "Product", "r")]),
    # Design Patterns3 s11. The slide draws the lines to the <<interface>> solid; implementing an interface is a realization,
    # a dashed line with a hollow triangle (as the Builder slide draws it), so they are dashed here. Same for Command (s18).
    "decorator": dict(
        classes={
            "Component": dict(x=130, y=10, w=130, st="interface", abstract=True, ops=[A("methodA()"), A("methodB()")]),
            "ConcreteComponent1": dict(x=10, y=150, w=140, ops=[M("methodA()"), M("methodB()")]),
            "ConcreteComponent2": dict(x=10, y=260, w=140, ops=[M("methodA()"), M("methodB()")]),
            "Decorator": dict(x=230, y=150, w=130, abstract=True, ops=[M("methodA()"), M("methodB()")]),
            "ConcreteDecoratorA": dict(x=170, y=290, w=180, attrs=["wrappedObject : Component"], ops=[M("methodA()"), M("methodB()")]),
            "ConcreteDecoratorB": dict(x=370, y=290, w=180, attrs=["wrappedObject : Component"], ops=[M("methodA()"), M("methodB()")]),
        },
        edges=[("real", "ConcreteComponent1", "t", "Component", "b", .5, .2), ("real", "ConcreteComponent2", "r", "Component", "b", .3, .4),
               ("real", "Decorator", "t", "Component", "b", .3, .8), ("assoc", "Decorator", "r", "Component", "r", .2, .3, "HAS-A"),
               ("ext", "ConcreteDecoratorA", "t", "Decorator", "b", .5, .3), ("ext", "ConcreteDecoratorB", "t", "Decorator", "b", .5, .8)]),
    # Design Patterns3 s18
    "command": dict(
        classes={
            "Invoker": dict(x=10, y=10, w=130, ops=[M("setCommand()")]),
            "Command": dict(x=240, y=10, w=130, st="interface", ops=[M("execute()"), M("undo()")]),
            "Receiver": dict(x=130, y=160, w=110, ops=[M("action()")]),
            "ConcreteCommand": dict(x=270, y=160, w=130, ops=[M("execute()"), M("undo()")]),
            "Client": dict(x=10, y=250, w=90),
        },
        edges=[("assoc", "Invoker", "r", "Command", "l"), ("real", "ConcreteCommand", "t", "Command", "b", .7, .7),
               ("assoc", "ConcreteCommand", "l", "Receiver", "r"), ("assoc", "Client", "t", "Receiver", "l", .5, .7),
               ("assoc", "Client", "r", "ConcreteCommand", "b", .5, .4)]),
}


def _rows(n):
    return n * ROW + 6 if n else 10


def box(c):
    """Height of each compartment: name (with its stereotype), attributes, operations."""
    name = (2 if c.get("st") else 1) * ROW + 6
    return name, _rows(len(c.get("attrs") or [])), _rows(len(c.get("ops") or []))


def height(c):
    return sum(box(c))


def port(c, side, f=.5):
    x, y, w, h = c["x"], c["y"], c["w"], height(c)
    return {"t": (x + w * f, y), "b": (x + w * f, y + h), "l": (x, y + h * f), "r": (x + w, y + h * f)}[side]


def route(p, sa, q, sb):
    """Straight when lined up, otherwise one or two right-angle bends."""
    (x1, y1), (x2, y2) = p, q
    va, vb = sa in "tb", sb in "tb"
    if va and vb:
        if abs(x1 - x2) < 1:
            return [p, q]
        my = (y1 + y2) / 2
        return [p, (x1, my), (x2, my), q]
    if not va and not vb:
        if abs(y1 - y2) < 1:
            return [p, q]
        if sa == sb:                                   # both on the right (the decorator's HAS-A loop)
            mx = max(x1, x2) + 22
            return [p, (mx, y1), (mx, y2), q]
        mx = (x1 + x2) / 2
        return [p, (mx, y1), (mx, y2), q]
    return [p, (x1, y2), q] if va else [p, (x2, y1), q]


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = (dx * dx + dy * dy) ** .5 or 1
    return dx / n, dy / n


def _head(kind, tip, frm):
    """The arrowhead at `tip`, coming from `frm`; returns (svg, where the line should stop)."""
    ux, uy = _unit(frm, tip)
    px, py = -uy, ux
    x, y = tip
    if kind in ("ext", "real"):
        L, W = 11, 6
        bx, by = x - ux * L, y - uy * L
        pts = f"{x:.1f},{y:.1f} {bx + px * W:.1f},{by + py * W:.1f} {bx - px * W:.1f},{by - py * W:.1f}"
        return f'<polygon class="hd" points="{pts}"/>', (bx, by)
    if kind in ("assoc", "dep"):
        L, W = 9, 5
        bx, by = x - ux * L, y - uy * L
        return (f'<polyline class="ln" points="{bx + px * W:.1f},{by + py * W:.1f} {x:.1f},{y:.1f} {bx - px * W:.1f},{by - py * W:.1f}"/>',
                (x, y))
    return "", (x, y)


def _diamond(at, toward):
    ux, uy = _unit(at, toward)
    px, py = -uy, ux
    x, y = at
    L, W = 15, 5
    mx, my, ex, ey = x + ux * L / 2, y + uy * L / 2, x + ux * L, y + uy * L
    pts = f"{x:.1f},{y:.1f} {mx + px * W:.1f},{my + py * W:.1f} {ex:.1f},{ey:.1f} {mx - px * W:.1f},{my - py * W:.1f}"
    return f'<polygon class="hd" points="{pts}"/>', (ex, ey)


def _text(x, y, s, cls="", anchor="start"):
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{c}>{escape(s)}</text>'


def _class(name, c):
    x, y, w = c["x"], c["y"], c["w"]
    hn, ha, ho = box(c)
    out = [f'<rect class="bx" x="{x}" y="{y}" width="{w}" height="{hn + ha + ho}"/>',
           f'<line class="ln" x1="{x}" y1="{y + hn}" x2="{x + w}" y2="{y + hn}"/>',
           f'<line class="ln" x1="{x}" y1="{y + hn + ha}" x2="{x + w}" y2="{y + hn + ha}"/>']
    ty = y + ROW
    if c.get("st"):
        out.append(_text(x + w / 2, ty, f"<<{c['st']}>>", "st", "middle"))
        ty += ROW
    out.append(_text(x + w / 2, ty, name, "nm" + (" it" if c.get("abstract") else ""), "middle"))
    for i, a in enumerate(c.get("attrs") or []):
        out.append(_text(x + 6, y + hn + ROW + i * ROW, a))
    for i, (o, ab) in enumerate(c.get("ops") or []):
        out.append(_text(x + 6, y + hn + ha + ROW + i * ROW, o, "it" if ab else ""))
    return out


def _edge(e, classes, realize_label=False):
    kind, a, sa, b, sb = e[:5]
    fa = e[5] if len(e) > 5 else .5
    fb = e[6] if len(e) > 6 else .5
    label = e[7] if len(e) > 7 else ""
    p, q = port(classes[a], sa, fa), port(classes[b], sb, fb)
    if len(e) <= 5 and {sa, sb} in ({"l", "r"}, {"t", "b"}):     # facing sides, no fractions given: one straight line
        ca, cb, k = classes[a], classes[b], 1 if sa in "lr" else 0
        lo = max(ca["y"] if k else ca["x"], cb["y"] if k else cb["x"])
        hi = min((ca["y"] + height(ca)) if k else (ca["x"] + ca["w"]), (cb["y"] + height(cb)) if k else (cb["x"] + cb["w"]))
        if hi - lo > 12:
            m = (lo + min(hi, lo + 40)) / 2 if k else (lo + hi) / 2   # sideways lines sit near the top, by the names
            p, q = ((p[0], m), (q[0], m)) if k else ((m, p[1]), (m, q[1]))
    pts = route(p, sa, q, sb)
    out = []
    head, end = _head(kind, pts[-1], pts[-2])
    pts = pts[:-1] + [end]
    if kind == "agg":
        dia, start = _diamond(pts[0], pts[1])
        out.append(dia)
        pts = [start] + pts[1:]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<polyline class="ln{" da" if kind in ("real", "dep") else ""}" points="{line}"/>')
    out.append(head)
    if kind == "real" and realize_label:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        out.append(_text(x2 - 4, (y1 + y2) / 2 + 4, "<<realize>>", "lb", "end"))
    if label:
        (x1, y1), (x2, y2) = pts[1], pts[2] if len(pts) > 2 else pts[1]
        out.append(_text(max(x1, x2) + 4, (y1 + y2) / 2 + 4, label, "lb"))
    return out


def svg(key):
    d = DIAGRAMS[key]
    classes = d["classes"]
    body = []
    for e in d["edges"]:
        body += _edge(e, classes, d.get("realize_label"))
    for n, c in classes.items():
        body += _class(n, c)
    W = max(c["x"] + c["w"] for c in classes.values()) + 34
    H = max(c["y"] + height(c) for c in classes.values()) + 16
    kinds = [k for k in LEGEND if any(e[0] == k for e in d["edges"])]
    for i, k in enumerate(kinds):                         # the key: one sample line per kind used in this diagram
        y = H + 6 + i * 18
        head, end = _head(k, (46, y), (10, y))
        start = (10, y)
        if k == "agg":
            head, start = _diamond((10, y), (46, y))
        body.append(f'<polyline class="ln{" da" if k in ("real", "dep") else ""}" points="{start[0]:.1f},{y} {end[0]:.1f},{y}"/>{head}')
        body.append(_text(54, y + 4, LEGEND[k], "lg"))
    H += 6 + len(kinds) * 18
    return (f'<svg class="uml-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" '
            f'role="img" aria-label="UML class diagram">' + "".join(body) + "</svg>")


def text(key):
    """Every word the diagram shows (not the key), for the word check against the knowledge card."""
    d = DIAGRAMS[key]
    out = []
    for n, c in d["classes"].items():
        out += [n, c.get("st") or ""] + list(c.get("attrs") or []) + [o for o, _ in c.get("ops") or []]
    out += [e[7] for e in d["edges"] if len(e) > 7]
    out += ["realize"] if d.get("realize_label") else []
    return " ".join(out)


def problems(key):
    """Layout faults a person would see: text spilling out of a box, overlapping boxes, an edge to a missing class."""
    d, out = DIAGRAMS[key], []
    cs = d["classes"]
    for n, c in cs.items():
        longest = max([len(n), len(f"<<{c['st']}>>") if c.get("st") else 0] +
                      [len(a) for a in c.get("attrs") or []] + [len(o) for o, _ in c.get("ops") or []])
        if longest * CW + 10 > c["w"]:
            out.append(f"{key}: text too wide for {n} ({longest} chars in {c['w']}px)")
    items = list(cs.items())
    for i, (n1, a) in enumerate(items):
        for n2, b in items[i + 1:]:
            if a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + height(b) and b["y"] < a["y"] + height(a):
                out.append(f"{key}: {n1} overlaps {n2}")
    for e in d["edges"]:
        assert e[0] in LEGEND, e
        for n in (e[1], e[3]):
            if n not in cs:
                out.append(f"{key}: edge to unknown class {n}")
    return out
