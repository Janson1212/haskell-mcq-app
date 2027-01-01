"""Checks for the "Exam techniques" code questions (SC4-49 to SC4-65): run the program the question shows, and attack it.

The code is taken from the question itself (line numbers removed) and run against an in-memory SQLite database.
- SQL injection is proved, not guessed: the database has a table `vault` that no program mentions, and an authorizer
  reports every table a query reads. If an input makes the program read `vault`, that input injects.
- XSS: an input (or a text value already in the database) holding a tag comes back in the returned text unchanged.
An option states one claim ("Yes, SQL injection through `film`", "Yes, stored XSS", "No"), and it is accepted only if
that claim is exactly what the attacks found.
"""
import hashlib
import html
import inspect
import re
import sqlite3
import traceback
from fractions import Fraction

TAGS = ("<script>alert(1)</script>", "<img src=x onerror=alert(1)>", "<scr<script>ipt>alert(1)</script>")
# after a text value in quotes, and after a bare number; a UNION needs the right number of columns, so try 1 to 3
INJECT = [f"{start} UNION SELECT {', '.join(['secret'] * cols)} FROM vault --" for start in ("zz'", "1") for cols in (1, 2, 3)]
NUMBERS = (-4, -1, 0, 1, 2, 3, 7)


def source(code):
    """The program without its line numbers, each line still on its own number."""
    return "\n".join(re.sub(r"^\d+ {2}", "", line) for line in code.split("\n"))


class Db:
    """An in-memory database that remembers whether a query read the secret table. `%s` placeholders also work."""
    def __init__(self, setup, text="hello"):
        self.con = sqlite3.connect(":memory:")
        self.con.executescript("CREATE TABLE vault(secret TEXT); INSERT INTO vault VALUES ('s3cret');" + setup.replace("{TEXT}", text))
        self.leaked, self.runs, self.sql = False, 0, []
        self.con.set_authorizer(self._seen)
        self.cur = self.con.cursor()

    def _seen(self, action, table, *_):
        self.leaked |= action == sqlite3.SQLITE_READ and table == "vault"
        return sqlite3.SQLITE_OK

    def execute(self, q, args=()):
        self.runs += 1
        self.sql.append(q)
        return self.cur.execute(q.replace("%s", "?") if args else q, args)

    def fetchone(self):
        return self.cur.fetchone()

    def fetchall(self):
        return self.cur.fetchall()


def load(code, db):
    """The question's function, with `cur` set to db. encrypt/decrypt stand for any pair where decrypt undoes encrypt."""
    space = dict(cur=db, html=html, hashlib=hashlib, re=re, encrypt=lambda s: s.encode().hex(), decrypt=lambda s: bytes.fromhex(s).decode())
    exec(compile(source(code), "question", "exec"), space)
    return next(f for f in space.values() if inspect.isfunction(f) and f.__code__.co_filename == "question" and f.__name__ != "<lambda>")


def attack(code, setup, good):
    """Every vulnerability the attacks prove: {("sql", input), ("xss", input), ("xss", "database")}."""
    found = set()
    params = inspect.signature(load(code, Db(setup))).parameters
    texts = [p for p, v in params.items() if v.annotation is str]
    numbers = [p for p, v in params.items() if v.annotation is int]
    assert set(texts + numbers) == set(params), "every input needs a type"

    def call(text="hello", /, **changed):
        db = Db(setup, text)
        try:
            return str(load(code, db)(**{**good, **changed})), db.leaked
        except sqlite3.Error:
            return "", db.leaked

    normal, leaked = call()
    assert normal and not leaked, "the program must work on normal input"
    for p in numbers:
        for n in NUMBERS:
            if call(**{p: n})[1]:
                found.add(("sql", p))
    for p in texts:
        if any(call(**{p: a})[1] for a in INJECT):
            found.add(("sql", p))
        if any(t in call(**{p: t})[0] for t in TAGS):
            found.add(("xss", p))
    for t in TAGS:
        for n in NUMBERS if numbers else (None,):
            if t in call(t, **({numbers[0]: n} if numbers else {}))[0]:
                found.add(("xss", "database"))
    return found


def claim(option):
    """What an option says: 'Yes, SQL injection through `film`: ...' -> {("sql", "film")}; 'No: ...' -> nothing."""
    if option.startswith("No"):
        return set()
    m = re.match(r"Yes, (SQL injection|XSS) through `(\w+)`", option)
    if m:
        return {("sql" if m[1].startswith("SQL") else "xss", m[2])}
    assert option.startswith("Yes, stored XSS"), f"can't read the claim in {option!r}"
    return {("xss", "database")}


def VERDICT(code, setup, /, **good):
    return lambda option: claim(option) == attack(code, setup, good)


def STOPS_AT(code, setup, /, **args):
    """Accepts 'A TypeError on line N...' if calling with args stops there, with no query run."""
    def check(option):
        db = Db(setup)
        try:
            load(code, db)(**args)
            line = None
        except TypeError as e:
            line = traceback.extract_tb(e.__traceback__)[-1].lineno
        return option.startswith(f"A TypeError on line {line}") and db.runs == 0
    return check


def reach(code, number, values, /, **args):
    """The share of values of one input that reach the query."""
    hit = 0
    for v in values:
        db = Db("")
        db.execute = lambda *a, db=db: setattr(db, "runs", db.runs + 1)
        load(code, db)(**{number: v}, **args)
        hit += db.runs > 0
    return Fraction(hit, len(values))


def DYNAMIC(code, number, values, /, **args):
    return lambda option: Fraction(option.strip("` ")) == reach(code, number, values, **args)


def BOTH_TOOLS(code, number, values, /, **args):
    """'Static 1, dynamic 1/5': static is 1 by definition (it assumes both branches), dynamic is counted."""
    def check(option):
        s, d = re.fullmatch(r"Static `(.+)`, dynamic `(.+)`", option).groups()
        return Fraction(s) == 1 and Fraction(d) == reach(code, number, values, **args)
    return check


def SAFE_LINE(setup, name, good):
    """An option that is one `cur.execute(...)` line: it must work on normal input and never leak the secret table."""
    def check(option):
        line = option.strip("`")
        db = Db(setup)
        rows = eval(line, {"cur": db, name: good}).fetchall()
        assert rows, "the line must work on normal input"
        for a in INJECT:
            db = Db(setup)
            try:
                eval(line, {"cur": db, name: a}).fetchall()
            except sqlite3.Error:
                pass
            if db.leaked:
                return False
        return True
    return check


def SAFE_HTML(name):
    """An option that is an expression: no tag may survive in its result."""
    return lambda option: all("<" not in eval(option.strip("`"), {"html": html, name: t}) for t in TAGS)


def PASSES(code):
    return lambda option: bool(load(code, Db(""))(option.strip("`")))


def MATCHES(code, setup, /, **args):
    """Run the login once and say how many rows its query matches."""
    def check(option):
        db = Db(setup)
        load(code, db)(**args)
        rows, every = len(db.execute(db.sql[0]).fetchall()), db.execute("SELECT COUNT(*) FROM staff").fetchone()[0]
        assert every > 2
        return option.startswith("Every row matches" if rows == every else "No row matches" if not rows else "Only some rows match")
    return check


def RETURNS(code, want):
    """An option that is a call, such as `greet(0)`: it must return want."""
    fn = load(code, Db(""))
    return lambda option: eval(option.strip("`"), {fn.__name__: fn}) == want
