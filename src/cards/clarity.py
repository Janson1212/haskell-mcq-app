"""Clarity check for the flashcard decks (added 2026-12-19, after cards such as "DAC vs RBAC?" were
found to be unreadable without the course in your head).

Cards come up in random order, so each one must stand on its own:
  1. The front is a real question: at least 6 words, so it says what kind of answer is wanted
     ("STRIDE?" and "DAC vs RBAC?" fail).
  2. The back is a real answer: at least 8 words, not a bare formula or fragment ("m1 ⊕ m2." fails).
  3. Every acronym on the card (2+ capitals, outside backticks) is spelled out on the SAME card,
     using GLOSS below. A capitalised word that is not in GLOSS must be in PLAIN (SQL keywords,
     emphasis, proper names), or the card fails, so a new acronym can never slip in unexplained.

GLOSS holds names only (what the letters stand for), never facts. The build lets a card use a
GLOSS expansion's words on top of its own source; every expansion is listed with the page that
confirms it in SOURCES.md ("Flashcard glossary").
"""
import re

GLOSS = {
    # Databases
    "DBMS": "Database Management System",
    "DBA": "Database Administrator", "ER": "Entity-Relationship",
    "UML": "Unified Modeling Language",
    "1NF": "First Normal Form", "2NF": "Second Normal Form", "3NF": "Third Normal Form",
    "BCNF": "Boyce-Codd Normal Form", "DDL": "Data Definition Language", "DML": "Data Manipulation Language",
    "ACID": "Atomicity Consistency Isolation Durability", "2PL": "two-phase locking",
    "TS": "timestamp", "RTS": "read timestamp", "WTS": "write timestamp",
    "RPO": "Recovery Point Objective", "RTO": "Recovery Time Objective",
    "RAID": "Redundant Array of Independent Disks", "XOR": "exclusive or",
    "CAP": "Consistency Availability Partition tolerance", "BASE": "Basically Available Soft state Eventual consistency",
    "CIA": "Confidentiality Integrity Availability",
    "DAC": "Discretionary Access Control", "MAC": "Mandatory Access Control", "RBAC": "Role-Based Access Control",
    # Software Development
    "RAD": "Rapid Application Development",
    "GUI": "Graphical User Interface", "UAT": "User Acceptance Testing", "TDD": "Test-Driven Development",
    "RMI": "Remote Method Invocation", "TCP": "Transmission Control Protocol",
    "UDP": "User Datagram Protocol",
    "BICEP": "Boundary Inverse Cross-check Error Performance",
    # Security
    "DES": "Data Encryption Standard", "AES": "Advanced Encryption Standard",
    "ECB": "Electronic Codebook", "CBC": "Cipher Block Chaining", "GCM": "Galois/Counter Mode",
    "IV": "initialisation vector", "CA": "certificate authority", "NSPK": "Needham-Schroeder Public Key",
    "OFMC": "Open-source Fixed-point Model Checker", "SDL": "Security Development Lifecycle",
    "CWE": "Common Weakness Enumeration", "CVE": "Common Vulnerabilities and Exposures",
    "CVSS": "Common Vulnerability Scoring System", "STRIDE": "Spoofing Tampering Repudiation Information disclosure Denial of service Elevation of privilege", "XSS": "cross-site scripting", "IDOR": "Insecure Direct Object Reference",
    "SSRF": "Server-Side Request Forgery", "SAST": "Static Application Security Testing",
    "DAST": "Dynamic Application Security Testing", "SCA": "Software Composition Analysis",
    "SBOM": "Software Bill of Materials",
    "OWASP": "Open Worldwide Application Security Project",
    # added 2026-12-29 with the term cards
    "SDLC": "Software Development Lifecycle", "JVM": "Java Virtual Machine", "AP": "available partition-tolerant",
    "PA": "permission assignment", "IP": "internet protocol", "UA": "user assignment", "RH": "role hierarchy",
    # added 2027-01-01 with the week-4 Security handouts (H07, H08)
    "CRL": "certificate revocation list", "PKI": "public key infrastructure", "RA": "registration authority",
    "LRC": "longitudinal redundancy check", "SHA": "Secure Hash Algorithm", "MD5": "message-digest algorithm",
    # Haskell
    "GHC": "Glasgow Haskell Compiler",
}

# A second full name for the same letters. A card passes if it spells out either one (2027-01-01: in ECM2426, MAC is
# mandatory access control in Q1 and message authentication code in Q2).
ALSO = {"MAC": "message authentication code"}

PLAIN = set("""
SQL SELECT FROM WHERE GROUP BY HAVING ORDER DISTINCT ASC DESC INSERT UPDATE DELETE CREATE ALTER DROP GRANT REVOKE
NULL NULLS NOT UNIQUE PRIMARY KEY CHECK CASCADE SET RESTRICT NO ACTION ON IN EXISTS LEFT JOIN LIKE BETWEEN AND OR
COUNT AVG VIRTUAL STORED COMMIT ROLLBACK TABLE VIEW WITH OPTION ADD COLUMN MODIFY INTO VALUES UNDO REDO
ONE ALL DIFFERENT LAST WHAT HOW NEVER ONLY
II III
USERS ROLES PERMISSIONS
HAS-A HAS
LISP ML IO
ANSI-SPARC SPARC ANSI
RSA HTTP HTTPS AI ID IDS
CLASSPATH JSON FULL OUTER INNER NATURAL RIGHT TCP/IP OS
""".split())

MIN_FRONT, MIN_BACK = 6, 8


def _outside_code(s):
    return " ".join(p for i, p in enumerate(s.split("`")) if i % 2 == 0)


def _words(s):
    return re.findall(r"[A-Za-z0-9]+", s.replace("\\*", " "))


def acronyms(s):
    """Capitalised tokens outside backticks: 2+ capitals (digits allowed), e.g. DAC, 3NF, ANSI-SPARC, SQLi."""
    out = set()
    for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9-]*", _outside_code(s)):
        whole = t.upper() in GLOSS or t.upper() in PLAIN          # ANSI-SPARC is one name; CWE-22 is CWE + a number
        for part in [t] if whole else t.split("-"):
            if sum(ch.isupper() for ch in part) >= 2 and not any(ch.islower() for ch in part.rstrip("is")):
                out.add(part.upper())
    return out


def expansion_words(name):
    return {w.lower() for w in _words(name) if len(w) >= 3}


def visible(card):
    """All the text a card can show: front, back, and for term or reverse cards the names and meanings behind "More detail"."""
    parts = [card["front"], card["back"], card.get("ctx") or ""]
    for t, e in (card.get("terms") or card.get("family") or []):
        parts += [t, e]
    return " ".join(parts)


MIN_MEANING = 5


def problems(card):
    """Why a card is unclear (empty list = clear).
    A term card's back is the names only, and a reverse card's back is one term: that is the point of them
    (2026-12-29), so they skip the back-length rule; instead every meaning must be a real phrase."""
    front, back, out = card["front"], card["back"], []
    named = bool(card.get("terms") or card.get("rev"))
    if len(_words(front)) < MIN_FRONT and "___" not in front:
        out.append(f"front too short to say what is asked ({len(_words(front))} words)")
    if not named and len(_words(back)) < MIN_BACK:
        out.append(f"back is a fragment, not an answer ({len(_words(back))} words)")
    for t, e in card.get("terms") or card.get("family") or []:
        if len(_words(e)) < MIN_MEANING:
            out.append(f"meaning of {t!r} too short to explain it ({len(_words(e))} words)")
    shown = visible(card)
    text = {w.lower() for w in _words(shown)}
    for a in sorted(acronyms(shown)):
        if a in PLAIN:
            continue
        if a not in GLOSS:
            out.append(f"{a}: unknown capitalised term (add it to GLOSS with its full name, or to PLAIN)")
        elif not any(expansion_words(n) <= text for n in (GLOSS[a], ALSO.get(a)) if n):
            out.append(f"{a} is not spelled out on the card ({GLOSS[a]})")
    return out


def gloss_text(card):
    """Extra words a card may use: the full names of the acronyms it contains."""
    return " ".join(GLOSS[a] for a in acronyms(visible(card)) if a in GLOSS)
