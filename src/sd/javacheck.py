"""Java checks for ECM2414 questions. They need a JDK (javac, java) on PATH, so build.py
runs them only with --java; without it they are skipped and reported as such.

JOUT(src)            the program's output (whitespace collapsed to single spaces) must equal
                     the option text. Put the program in a class called Main.
JCOMP(template, ctx) the option text, put in place of XXXX, must compile together with ctx.
Both are run on EVERY option by build.py, like the Databases checks.
"""
import os, subprocess, tempfile

_DIR = tempfile.mkdtemp(prefix="javacheck-")
_cache = {}


def strip(t):
    return t.replace("`", "").strip()


def _compile(src, name):
    d = tempfile.mkdtemp(dir=_DIR)
    with open(os.path.join(d, name), "w", encoding="utf-8") as f:
        f.write(src)
    r = subprocess.run(["javac", "-nowarn", "-d", d, os.path.join(d, name)], capture_output=True, text=True)
    return d, r.returncode == 0


def output(src):
    if ("out", src) not in _cache:
        d, ok = _compile(src, "Main.java")
        if not ok:
            _cache[("out", src)] = "(does not compile)"
        else:
            r = subprocess.run(["java", "-cp", d, "Main"], capture_output=True, text=True, timeout=60)
            _cache[("out", src)] = " ".join((r.stdout + (" " + r.stderr.splitlines()[0] if r.stderr.strip() else "")).split())
    return _cache[("out", src)]


def compiles(src):
    if ("comp", src) not in _cache:
        _cache[("comp", src)] = _compile(src, "T.java")[1]
    return _cache[("comp", src)]


def JOUT(src):
    def f(t):
        return output(src) == strip(t)
    f.java = True
    return f


def JCOMP(template, ctx=""):
    def f(t):
        return compiles(ctx + "\n" + template.replace("XXXX", strip(t)))
    f.java = True
    return f
