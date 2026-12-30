"""Checks for the flashcard decks.

Every card restates one source the app already has and has already checked:
  - a "knowledge you need" card (Databases, Software Dev, Security): slide refs + an opened link
  - a Haskell question (GHC-checked or read-checked), or a paper's method steps
A card may not bring in a new fact. The machine check for that: every content word on the
card (front and back) must appear in its source. Words that only phrase a question
("what", "called", "which"...) are allowed. A card that fails lists the words to look at.
Words that carry facts ("not", "only", "all", "first", "same", "more") are checked too.
This is a word check, not a meaning check: it cannot see a fact turned round with words
the source also uses, so every card is also read against its source by hand.

C(...) makes one card. ids are stable: F-<source>-<n>, n counting cards from that source in
file order, so progress stays attached to the card.
"""
import re

STOP = set("""
a an the and or of to in on at by for with from as is are be been was were it its this that these those
but if then than so such can may will would should could do does did done has have had
into onto over under about also each any one
what which who whom whose when where why how name named called term mean means meaning give gives given
example examples e g i.e eg ie say says said yes use used uses using way ways kind kinds
thing things something part parts here there they them their you your we our
difference differences between versus vs compare compared other another
main key idea ideas happen happens happened case cases
describe describes described define defines defined definition fact facts show shows shown
stands stand type types complete
""".split())
# Added 2026-12-19 with the clarity rewrite: words that only frame a question or name its subject area
# ("In Java, ...", "What are the steps, in order?", "...and what is the trade-off?"). They carry no fact.
# Fact-carrying words (not, only, all, same, both, every, never, must...) are still checked.
STOP |= set("""
java haskell sql pattern patterns step steps order benefit benefits drawback drawbacks advantage disadvantage
trade off strength weakness mechanism checklist differ compute written refer require requires instead
course lecture slides card exactly actually really
database databases model models modelling diagram relational algebra operator clause rule condition column
commands planning problem matter many system systems levels properties
arithmetic list lists function functions code terms much form declaration gets comprehension
two three four five six seven eight nine ten category categories approach approaches technique techniques handling
cover covers teach offer provide make take level levels operation operations term goal goals letters property properties
number numbers computes
""".split())
# The numbers and family words above were added 2026-12-29 with the term cards: a front like "Which three ... ?" is
# checked by the list of terms itself, not by the word "three".


def words(s):
    s = s.replace("\\*", " ").replace("**", " ").replace("_{", " ").lower()
    return re.findall(r"[a-z0-9]+", s)


SUFFIXES = ("ings", "ing", "ies", "ied", "es", "ed", "ly", "s", "d")


def variants(w):
    """The word and its plausible stems: guarantee / guarantees / guaranteed all share 'guarante'."""
    out = {w}
    for suf in SUFFIXES:
        if len(w) > len(suf) + 2 and w.endswith(suf):
            out.add(w[: -len(suf)])
    if len(w) > 4 and w.endswith("ies"):
        out.add(w[:-3] + "y")                                     # boundaries / boundary
    out |= {v[:-1] for v in out if len(v) > 4 and v.endswith("e")}
    return out


def content(s):
    return {w for w in words(s) if len(w) >= 3 and w not in STOP and not w.isdigit()}


def card_text(card):
    """Everything a card can show: front, back, and for a term card its context line and every term with its meaning."""
    parts = [card["front"], card["back"], card.get("ctx") or ""]
    if card.get("uml"):                      # a diagram card (2026-12-30): every class, method and label in the diagram
        from cards.uml import text
        parts.append(text(card["uml"]))
    for t, e in card.get("terms") or []:
        parts += [t, e]
    return " ".join(parts)


def unsupported(card, source_text):
    """Content words on the card that its source does not contain (in any of their forms)."""
    have = set().union(*(variants(w) for w in words(source_text)))
    need = content(card_text(card))
    return sorted(w for w in need if not (variants(w) & have))


def bold(t):
    """A term in bold, unless it is code (backticks), which already stands out and can't sit inside ** in the renderer."""
    return t if "`" in t else f"**{t}**"


def C(topic, src, front, back=None, terms=None, ctx=None, ask="What is it called?", uml=None):
    """One card. A term card (added 2026-12-29) gives `terms`, a list of (exact term, one-line meaning):
    its back is the names only, and "More detail" shows each name with its meaning. `ctx` names the family
    ("Thread lifecycle state") and `ask` ends the reverse card ("Which state is this?"); every term also
    becomes a reverse card in the course's Names deck: the meaning on the front, the term on the back."""
    if terms:
        assert ctx, f"term card {front[:40]!r} needs ctx"
        terms = [list(t) for t in terms]
        if back is None:
            back = " · ".join(bold(t) for t, _ in terms)
        return dict(topic=topic, src=src, front=front, back=back, terms=terms, ctx=ctx, ask=ask)
    assert back, f"card {front[:40]!r} needs a back"
    if uml:   # a UML class diagram card (2026-12-30): the back says what to draw, the diagram (cards/uml.py) shows it
        return dict(topic=topic, src=src, front=front, back=back, uml=uml)
    return dict(topic=topic, src=src, front=front, back=back)


def reverse(deck):
    """The Names deck: one card per term of every term card, meaning on the front, the exact term on the back.
    id = <term card's id>.<k>, so it stays put as long as terms are only ever added at the end of a list."""
    out = []
    for c in deck:
        for k, (t, e) in enumerate(c.get("terms") or [], 1):
            out.append(dict(topic=c["topic"], src=c["src"], id=f"{c['id']}.{k}", rev=True, ctx=c["ctx"],
                            front=f"**{c['ctx']}.** {e} {c['ask']}", back=bold(t), family=c["terms"], pick=k - 1))
    return out


def number(cards):
    """Give each card its stable id: F-<src>-<n>."""
    seen = {}
    for c in cards:
        n = seen[c["src"]] = seen.get(c["src"], 0) + 1
        c["id"] = f"F-{c['src']}-{n}"
    return cards
