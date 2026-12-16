"""Machine checks for the ECM2419 (Database Theory and Design) questions.

Every computable question in the db banks carries a `check`: a function that takes
one option's text and returns True if that option is correct. build.py runs it on
EVERY option and requires the set of options it calls correct to equal the set the
question marks as correct. So a wrong option that is secretly also right fails the
build, exactly like the GHC check on the Haskell papers.

The tools here:
  ra(db, text)          relational algebra evaluator (the notation the app shows)
  sql(fixture, query)   run SQL on an in-memory SQLite database
  closure / keys / nf   functional dependencies and normal forms
  precedence / serial   conflict serializability of a schedule
  recoverable           recoverability of a schedule
  two_phase             does a lock sequence follow 2PL
  deadlock_rule         wait-die / wound-wait decision
  to_run                basic timestamp ordering
  recover               REDO / UNDO lists from a log (deferred / immediate update)
  restore_chain         which backups to restore
  blp_read / blp_write  Bell-LaPadula
  parity / xor_bits     RAID parity
"""
import itertools, re, sqlite3

# --------------------------------------------------------------------------------------
# Relational algebra
# Notation (as shown in the app): π_{a, b}(E)  σ_{cond}(E)  ρ_{S}(E)
#   E ⋈ F (natural)   E ⋈_{cond} F (theta / equi)   E × F   E ∪ F   E ∩ F   E − F
# cond: comparisons (= <> ≠ < <= ≤ > >= ≥) joined with ∧ ∨ ¬ and brackets.
# Strings in 'single quotes'. Attributes may be qualified (R.a) after a product.
# A relation is (attrs tuple, set of value tuples): sets, so duplicates vanish (as taught).
# --------------------------------------------------------------------------------------
Rel = tuple


def rel(attrs, rows):
    attrs = tuple(a.strip() for a in attrs.split(",")) if isinstance(attrs, str) else tuple(attrs)
    return (attrs, set(tuple(r) for r in rows))


_TOK = re.compile(r"\s*(π|σ|ρ|⋈|×|∪|∩|−|-|_\{|\}|\(|\)|,|'[^']*'|[A-Za-z][A-Za-z0-9_.]*|\d+(?:\.\d+)?|<>|!=|≠|<=|>=|≤|≥|=|<|>|∧|∨|¬)")


def _tokens(s):
    s = s.replace("`", "").strip()
    out, i = [], 0
    while i < len(s):
        m = _TOK.match(s, i)
        if not m or m.end() == i:
            raise SyntaxError(f"bad RA text near {s[i:i+12]!r}")
        out.append(m.group(1)); i = m.end()
        while i < len(s) and s[i].isspace():
            i += 1
    return out


class _RA:
    """Recursive descent. Internally every attribute is qualified 'Rel.attr'."""
    def __init__(self, db, text):
        self.db, self.t, self.i = db, _tokens(text), 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self, want=None):
        tok = self.peek()
        if want is not None and tok != want:
            raise SyntaxError(f"expected {want!r}, got {tok!r}")
        self.i += 1
        return tok

    def sub(self):  # tokens inside _{ ... }
        self.take("_{")
        depth, out = 0, []
        while True:
            tok = self.take()
            if tok is None:
                raise SyntaxError("unclosed _{")
            if tok == "}" and depth == 0:
                return out
            depth += tok == "("; depth -= tok == ")"
            out.append(tok)

    def expr(self):
        left = self.term()
        while self.peek() in ("⋈", "×", "∪", "∩", "−", "-"):
            op = self.take()
            cond = self.sub() if op == "⋈" and self.peek() == "_{" else None
            right = self.term()
            left = _binop(op, left, right, cond)
        return left

    def term(self):
        tok = self.peek()
        if tok in ("π", "σ", "ρ"):
            self.take(); arg = self.sub(); self.take("(")
            e = self.expr(); self.take(")")
            if tok == "π":
                idx = [_attr_index(e[0], a) for a in arg if a != ","]
                return (tuple(e[0][k] for k in idx), {tuple(r[k] for k in idx) for r in e[1]})
            if tok == "σ":
                return (e[0], {r for r in e[1] if _cond(arg, e[0], r)})
            return (tuple(arg[0] + "." + _base(a) for a in e[0]), e[1])
        if tok == "(":
            self.take(); e = self.expr(); self.take(")"); return e
        name = self.take()
        if name not in self.db:
            raise NameError(f"unknown relation {name}")
        attrs, rows = self.db[name]
        return (tuple(name + "." + a for a in attrs), rows)


def _base(a):
    return a.split(".")[-1]


def _attr_index(attrs, a):
    if a in attrs:
        return attrs.index(a)
    hits = [k for k, x in enumerate(attrs) if _base(x) == a]
    if len(hits) != 1:
        raise NameError(f"attribute {a} is {'ambiguous' if hits else 'missing'} in {attrs}")
    return hits[0]


def _binop(op, L, R, cond):
    (la, lr), (rattrs, rr) = L, R
    if op in ("∪", "∩", "−", "-"):
        if [_base(a) for a in la] != [_base(a) for a in rattrs]:
            raise TypeError("not union-compatible")
        return (la, {"∪": lr | rr, "∩": lr & rr}.get(op, lr - rr))
    if op == "⋈" and cond is None:  # natural join on all common attribute names
        lb, rb = [_base(a) for a in la], [_base(a) for a in rattrs]
        common = [a for a in lb if a in rb]
        keep = [k for k, a in enumerate(rb) if a not in common]
        attrs = la + tuple(rattrs[k] for k in keep)
        rows = {l + tuple(r[k] for k in keep) for l in lr for r in rr
                if all(l[lb.index(a)] == r[rb.index(a)] for a in common)}
        return (attrs, rows)
    attrs = la + rattrs  # product / theta join keep every column
    rows = {l + r for l in lr for r in rr}
    if cond is not None:
        rows = {t for t in rows if _cond(cond, attrs, t)}
    return (attrs, rows)


def _cond(toks, attrs, row):
    """Evaluate a selection / join condition on one row."""
    py = []
    for tok in toks:
        if tok == "∧": py.append(" and ")
        elif tok == "∨": py.append(" or ")
        elif tok == "¬": py.append(" not ")
        elif tok in ("<>", "!=", "≠"): py.append("!=")
        elif tok == "=": py.append("==")
        elif tok == "≤": py.append("<=")
        elif tok == "≥": py.append(">=")
        elif tok in ("<", ">", "<=", ">=", "(", ")"): py.append(tok)
        elif tok.startswith("'"): py.append(repr(tok[1:-1]))
        elif re.fullmatch(r"\d+(\.\d+)?", tok): py.append(tok)
        else: py.append(repr(row[_attr_index(attrs, tok)]))
    return eval("".join(py), {"__builtins__": {}})


def ra(db, text):
    p = _RA(db, text)
    e = p.expr()
    if p.i != len(p.t):
        raise SyntaxError(f"unparsed tail {p.t[p.i:]}")
    return e


def ra_rows(db, text):
    """Rows of the result, or None if the expression is malformed / invalid."""
    try:
        return ra(db, text)[1]
    except Exception:  # noqa: BLE001
        return None


# --------------------------------------------------------------------------------------
# SQL on SQLite (syntax taught is MySQL; questions stick to the shared, standard subset)
# --------------------------------------------------------------------------------------
def sql(fixture, query, fk=True):
    con = sqlite3.connect(":memory:")
    if fk:
        con.execute("PRAGMA foreign_keys = ON")
    con.executescript(fixture)
    try:
        cur = con.execute(query.replace("`", ""))
        rows = cur.fetchall()
        con.commit()
        return rows
    finally:
        con.close()


def sql_try(fixture, query):
    try:
        return sql(fixture, query)
    except Exception as e:  # noqa: BLE001
        return ("ERROR", type(e).__name__)


def sql_after(fixture, statements, probe):
    """Run statements (may raise), then the probe query; returns rows or ERROR."""
    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(fixture)
    try:
        for s in statements:
            con.execute(s)
    except Exception as e:  # noqa: BLE001
        return ("ERROR", type(e).__name__)
    return con.execute(probe).fetchall()


# --------------------------------------------------------------------------------------
# Functional dependencies and normal forms
# fds: list of (lhs set/str, rhs set/str), attrs written "a, b" or as sets
# --------------------------------------------------------------------------------------
def _s(x):
    return frozenset(a.strip() for a in x.split(",")) if isinstance(x, str) else frozenset(x)


def fdset(spec):
    """'a, b -> c; c -> d' -> [(frozenset, frozenset)]"""
    out = []
    for part in spec.split(";"):
        if part.strip():
            l, r = part.split("->")
            out.append((_s(l), _s(r)))
    return out


def closure(xs, fds):
    c = set(_s(xs)) if isinstance(xs, str) else set(xs)
    changed = True
    while changed:
        changed = False
        for l, r in fds:
            if l <= c and not r <= c:
                c |= r; changed = True
    return frozenset(c)


def keys(R, fds):
    R = _s(R)
    ks = []
    for n in range(1, len(R) + 1):
        for combo in itertools.combinations(sorted(R), n):
            s = frozenset(combo)
            if closure(s, fds) >= R and not any(k <= s for k in ks):
                ks.append(s)
    return ks


def nf(R, fds):
    """Highest of 1NF/2NF/3NF/BCNF (1NF assumed), using all candidate keys."""
    R = _s(R)
    ks = keys(R, fds)
    prime = frozenset().union(*ks)
    fds1 = [(l, frozenset([a])) for l, r in fds for a in r if a not in l]
    two = True
    for k in ks:
        for n in range(1, len(k)):
            for sub in itertools.combinations(sorted(k), n):
                if any(a not in prime for a in closure(frozenset(sub), fds) - frozenset(sub)):
                    two = False
    if not two:
        return "1NF"
    sk = lambda x: closure(x, fds) >= R
    if not all(sk(l) or r <= prime for l, r in fds1):
        return "2NF"
    if not all(sk(l) for l, r in fds1):
        return "3NF"
    return "BCNF"


def implies(fds, l, r):
    return _s(r) <= closure(_s(l), fds)


# --------------------------------------------------------------------------------------
# Schedules: "R1(X) W2(X) C1"  (R/W/C/A, transaction number, item)
# --------------------------------------------------------------------------------------
def ops(s):
    out = []
    for tok in s.replace(",", " ").replace(";", " ").split():
        m = re.fullmatch(r"([RWCAa-z])(\d+)(?:\((\w+)\))?", tok, re.I)
        if not m:
            raise SyntaxError(tok)
        out.append((m.group(1).upper(), int(m.group(2)), m.group(3)))
    return out


def precedence(s):
    o = ops(s)
    edges = set()
    for i, (a, ti, x) in enumerate(o):
        for b, tj, y in o[i + 1:]:
            if ti != tj and x and x == y and "W" in (a, b) and a in "RW" and b in "RW":
                edges.add((ti, tj))
    return edges


def _cyclic(nodes, edges):
    adj = {n: [b for a, b in edges if a == n] for n in nodes}
    state = {}

    def dfs(n):
        state[n] = 1
        for m in adj[n]:
            if state.get(m) == 1 or (m not in state and dfs(m)):
                return True
        state[n] = 2
        return False
    return any(n not in state and dfs(n) for n in nodes)


def serializable(s):
    o = ops(s)
    nodes = sorted({t for _, t, _ in o})
    return not _cyclic(nodes, precedence(s))


def serial_orders(s):
    """All serial orders conflict-equivalent to s (empty if not serializable)."""
    o = ops(s)
    nodes = sorted({t for _, t, _ in o})
    e = precedence(s)
    return [p for p in itertools.permutations(nodes)
            if all(p.index(a) < p.index(b) for a, b in e)]


def recoverable(s):
    o = ops(s)
    commit = {t: i for i, (a, t, _) in enumerate(o) if a == "C"}
    for i, (a, tj, x) in enumerate(o):
        if a != "R":
            continue
        writer = None
        for b, ti, y in o[:i]:
            if b == "W" and y == x:
                writer = ti
        if writer is not None and writer != tj and tj in commit:
            if writer not in commit or commit[writer] > commit[tj]:
                return False
    return True


def wait_for_cycle(edges):
    nodes = sorted({n for e in edges for n in e})
    return _cyclic(nodes, set(edges))


# --------------------------------------------------------------------------------------
# Locking
# --------------------------------------------------------------------------------------
def two_phase(seq):
    """seq: list like ['lock(X)', 'lock(Y)', 'unlock(X)', ...] for ONE transaction."""
    unlocked = False
    for step in seq:
        if step.lower().startswith("unlock"):
            unlocked = True
        elif "lock" in step.lower() and unlocked:
            return False
    return True


def compatible(held, req):
    return held == "S" and req == "S"


def deadlock_rule(scheme, ts_requester, ts_holder):
    """Smaller timestamp = older. Returns 'wait', 'requester aborts' or 'holder aborts'."""
    older = ts_requester < ts_holder
    if scheme == "wait-die":
        return "wait" if older else "requester aborts"
    if scheme == "wound-wait":
        return "holder aborts" if older else "wait"
    raise ValueError(scheme)


def to_run(steps):
    """Basic timestamp ordering. steps: [(ts, 'R'|'W', item)]. Returns index of first
    rejected step (that transaction aborts) or None."""
    rts, wts = {}, {}
    for i, (ts, op, x) in enumerate(steps):
        if op == "R":
            if ts < wts.get(x, 0):
                return i
            rts[x] = max(rts.get(x, 0), ts)
        else:
            if ts < rts.get(x, 0) or ts < wts.get(x, 0):
                return i
            wts[x] = ts
    return None


# --------------------------------------------------------------------------------------
# Recovery (rules as on L18 slides 18-21)
# log lines: "T1 start", "T1 X 100 150", "T1 commit", "checkpoint T2 T3", "crash" (optional)
# --------------------------------------------------------------------------------------
def recover(log, scheme):
    lines = [l.split() for l in log.strip().splitlines() if l.strip()]
    cp = max((i for i, l in enumerate(lines) if l[0] == "checkpoint"), default=-1)
    committed_after = [l[0] for i, l in enumerate(lines) if i > cp and len(l) == 2 and l[1] == "commit"]
    started = [l[0] for l in lines if len(l) == 2 and l[1] == "start"]
    committed = {l[0] for l in lines if len(l) == 2 and l[1] == "commit"}
    redo = committed_after
    undo = [t for t in started if t not in committed] if scheme == "immediate" else []
    return redo, undo


# --------------------------------------------------------------------------------------
# Backups: list of (time, kind) with kind in full/diff/incr, sorted by time.
# --------------------------------------------------------------------------------------
def restore_chain(backups, fail_time):
    bs = [b for b in backups if b[0] < fail_time]
    last_full = max(i for i, b in enumerate(bs) if b[1] == "full")
    chain = [bs[last_full]]
    after = bs[last_full + 1:]
    diffs = [i for i, b in enumerate(after) if b[1] == "diff"]
    if diffs:
        d = diffs[-1]
        chain.append(after[d])
        chain += [b for b in after[d + 1:] if b[1] == "incr"]
    else:
        chain += [b for b in after if b[1] == "incr"]
    return chain


# --------------------------------------------------------------------------------------
# Security and RAID
# --------------------------------------------------------------------------------------
LEVEL = {"U": 0, "C": 1, "S": 2, "TS": 3}


def blp_read(subj, obj):
    return LEVEL[subj] >= LEVEL[obj]


def blp_write(subj, obj):
    return LEVEL[subj] <= LEVEL[obj]


def parity(bits, kind):
    ones = bits.count("1")
    bit = ones % 2 if kind == "even" else 1 - ones % 2
    return bits + str(bit)


def xor_bits(*xs):
    n = len(xs[0])
    v = 0
    for x in xs:
        v ^= int(x, 2)
    return format(v, f"0{n}b")
