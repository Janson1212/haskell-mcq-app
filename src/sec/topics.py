"""ECM2426 Network and Computer Security: recall and calculation drill.

The real exam is written (4 questions × 25 marks, no MCQs). This bank drills the facts,
definitions and small calculations those answers are built from, in the ECM2419 format
(4 options, `ans` = indices of the correct ones; practice prompts with several correct
answers say "Select all that apply"; every option has a why).
Topics follow the exam questions: Q1 access control, Q2 cryptography, Q3 protocols,
Q4 software security (split into design / vulnerabilities / testing and beyond).
`check` = a function run on every option by build.py (Python only).
"""
from fractions import Fraction

from sec.codecheck import (BOTH_TOOLS, DYNAMIC, MATCHES, PASSES, RETURNS, SAFE_HTML, SAFE_LINE,
                           STOPS_AT, VERDICT)


def Q(**kw):
    kw.setdefault("check", None)
    kw.setdefault("code", "")
    return kw


SA = " Select all that apply."


def strip(t):
    return t.replace("`", "").strip()


def VAL(v):
    return lambda t: strip(t) == str(v)


def FRAC(v):
    return lambda t: Fraction(strip(t)) == v


def XOR(a, b):
    return "".join("1" if x != y else "0" for x, y in zip(a, b))


def pairs(t):
    """'(alice, read)' -> ('alice', 'read')"""
    return tuple(x.strip() for x in strip(t).strip("()").split(","))


def compose(*rels):
    """compose(UA, RH, PA): {(u, p) | (u, r) in UA, (r, r') in RH, (r', p) in PA}"""
    out = set(rels[0])
    for rel in rels[1:]:
        out = {(a, c) for a, b in out for b2, c in rel if b == b2}
    return out


LEVEL = {"Unclassified": 0, "Confidential": 1, "Secret": 2, "Top Secret": 3}


def label(t):
    """'(Secret, {A, B})' -> (2, {'A','B'})"""
    s = strip(t).strip("()")
    lvl, comp = s.split(",", 1)
    return LEVEL[lvl.strip()], {c.strip() for c in comp.strip().strip("{}").split(",") if c.strip()}


def dominates(a, b):
    return a[0] >= b[0] and a[1] >= b[1]


UA = {("alice", "doctor"), ("bob", "nurse")}
PA = {("doctor", "prescribe"), ("doctor", "read"), ("nurse", "read")}
UA2 = {("alice", "doctor"), ("bob", "nurse")}
RH2 = {("doctor", "doctor"), ("nurse", "nurse"), ("doctor", "nurse")}
PA2 = {("nurse", "read"), ("doctor", "prescribe")}
SUBJ = (2, {"A"})  # (Secret, {A})


def blp_ok(t):
    op, obj = strip(t).split(" ", 1)
    o = label(obj)
    return dominates(SUBJ, o) if op == "read" else dominates(o, SUBJ)


def rsa_val(t):
    return int(strip(t))


# ---- the programs of the exam-technique questions (SC4-49 on). Shown as typed, line numbers included, and run by codecheck.py
REVIEW = "All inputs come from the user, `cur` is a database cursor, and the returned text goes into a web page. Is this program vulnerable?"
CINEMA = """1  def find_seat(screen: int, film: str):
2      q = "SELECT seat FROM seats WHERE screen=" + str(screen)
3      q = q + " AND film='" + film + "'"
4      row = cur.execute(q).fetchone()
5      return "Seat found" if row else "No seat\""""
LOANS = """1  def loans(member: int, note: str):
2      q = "SELECT COUNT(*) FROM loans WHERE member=" + str(member)
3      row = cur.execute(q).fetchone()
4      return "Books on loan: " + str(row[0])"""
RECIPES = """1  def search(word: str):
2      cur.execute("SELECT id FROM recipes WHERE title = ?", (word,))
3      if cur.fetchone() is None:
4          return "No recipe called " + word
5      return "Recipe found\""""
PLAYER = """1  def profile(pid: int):
2      cur.execute("SELECT bio FROM players WHERE id = ?", (pid,))
3      row = cur.fetchone()
4      if row is None:
5          return "No such player"
6      return "<p>" + row[0] + "</p>\""""
TICKET = """1  def check_in(code: str):
2      cur.execute("SELECT guest FROM tickets WHERE code = ?", (code,))
3      msg = cur.fetchone()
4      if msg is None:
5          msg = "Unknown ticket"
6      else:
7          msg = "Ticket accepted"
8      return msg"""
NOTE = """1  def save_note(owner: int, note: str):
2      box = encrypt(note)
3      cur.execute("INSERT INTO notes VALUES (?, ?)", (owner, box))
4      return "Saved: " + decrypt(box)"""
FINGERPRINT = """1  def fingerprint(text: str):
2      h = hashlib.sha256(text.encode()).hexdigest()
3      return "Fingerprint: " + h"""
NEWS = """1  def news(n: int):
2      if n < 1:
3          return "Bad number"
4      cur.execute("SELECT title FROM news WHERE id=" + str(n))
5      return "Done\""""
EXPORT = """1  def export(n: int, tag: str):
2      if n % 256:
3          cur.execute("SELECT line FROM logs WHERE tag='" + tag + "'")"""
LEVELS = """1  def unlock(level: int, who: str):
2      if level == 2 or level == 5:
3          cur.execute("SELECT door FROM doors WHERE who='" + who + "'")"""
NICK = """1  def allowed(nick: str):
2      return re.match(r"^[a-z0-9]+", nick)"""
LOGIN = """1  def login(name: str, pw: str):
2      q = "SELECT id FROM staff WHERE name='" + name
3      q = q + "' AND pw='" + pw + "'"
4      return cur.execute(q).fetchone()"""
GREET = """1  def greet(n: int):
2      out = "nobody"
3      for i in range(0, n):
4          out = "Hello"
5      return out"""


SEC_BANK = [
# =============================== Q1 Access control ===============================
Q(id="SC1-01", topic="Q1", name="integrity", tags=["access-control"],
  prompt="A student changes their own exam marks in the university system without being detected. Which security property is broken?",
  options=[("Integrity", "Right: unauthorised modification that is not detected."),
           ("Confidentiality", "Nothing secret is disclosed to a new party."),
           ("Availability", "The system keeps working for everyone."),
           ("Non-repudiation", "The issue is the unauthorised change, not denying an action.")],
  ans=[0], explain="Integrity: data is not modified without authorisation, or the modification is detected.",
  know=["sec-cia"], src="H01"),

Q(id="SC1-02", topic="Q1", name="lockout", tags=["access-control"],
  prompt="An online bank locks an account permanently after three wrong passwords. Which statements are correct?" + SA,
  options=[("An attacker can lock any customer out by guessing wrongly on purpose.", "Right: the control for confidentiality is abused."),
           ("This becomes an attack on availability.", "Right: legitimate users can no longer get in."),
           ("It shows that C, I and A can conflict.", "Right: a control for one property harms another."),
           ("A permanent lock is the recommended fix for unlimited guessing.", "Wrong: rate limiting or increasing delays stop guessing without handing attackers a DoS.")],
  ans=[0, 1, 2], explain="The examiners want the conflict said explicitly, plus a mitigation that doesn't give up the other property.",
  know=["sec-cia"], src="H01; Jan 2023 Q1"),

Q(id="SC1-03", topic="Q1", name="authentication", tags=["access-control"],
  prompt="Which term means verifying a claimed identity?",
  options=[("Authentication", "Right."), ("Identification", "That is associating an identity with a subject (claiming it)."),
           ("Authorisation", "That is granting or denying a right."), ("Accountability", "That is tracing actions to who performed them.")],
  ans=[0], explain="Identification → authentication → authorisation → access control on each access.",
  know=["sec-cia"], src="H03 part 1"),

Q(id="SC1-04", topic="Q1", name="two-factor", tags=["access-control"],
  prompt="Which of these are genuinely two-factor authentication?" + SA,
  options=[("Password plus a one-time code from an authenticator app", "Right: something you know plus something you have."),
           ("Bank card plus PIN", "Right: have plus know."),
           ("Password plus a PIN", "Wrong: two things you know are one factor used twice."),
           ("Password plus a security question", "Wrong: both are something you know.")],
  ans=[0, 1], explain="Two-factor means two DIFFERENT categories: know, have, are (and context).",
  know=["sec-cia"], src="H03 part 1"),

Q(id="SC1-05", topic="Q1", name="biometrics", tags=["access-control"],
  prompt="Which are weaknesses of biometric authentication?" + SA,
  options=[("A leaked fingerprint cannot be revoked or changed.", "Right."),
           ("Biometrics are not secret: fingerprints are left on glasses.", "Right."),
           ("They can be spoofed.", "Right."),
           ("Users have to memorise them.", "Wrong: no memorisation is one of their advantages.")],
  ans=[0, 1, 2], explain="Advantages: nothing to memorise, hard to share, not guessable. Weaknesses: irrevocable, not secret, spoofable, false accepts.",
  know=["sec-cia"], src="H03 part 1"),

Q(id="SC1-06", topic="Q1", name="PIN guesses", tags=["calculation"],
  prompt="A 4-digit PIN (0000-9999) is chosen uniformly at random. An attacker makes 3 different guesses before the card is retained. What is the probability of success?",
  options=[("`3/10000`", "Right: distinct guesses against a fixed code, without replacement: k / N."),
           ("`1/10000`", "That is one guess."),
           ("`3/9999`", "All 10,000 PINs are possible; distinct guesses give k / N."),
           ("`1/3`", "There are 10,000 possible PINs.")],
  ans=[0], explain="State the assumptions (uniform PIN, distinct guesses), then k / N = 3 / 10,000.",
  know=["sec-cia"], src="H03 part 1; Jan 2024 Q1", check=FRAC(Fraction(3, 10000))),

Q(id="SC1-07", topic="Q1", name="at least one success", tags=["calculation"],
  prompt="Each independent attempt succeeds with probability 1/10. What is the probability of at least one success in 2 attempts?",
  options=[("`19/100`", "Right: 1 − (9/10)² = 1 − 81/100."),
           ("`2/10`", "Adding the probabilities double-counts the case where both succeed."),
           ("`1/100`", "That is both succeeding."),
           ("`81/100`", "That is both failing.")],
  ans=[0], explain="At least one success in k independent attempts = 1 − (1 − p)^k.",
  know=["sec-cia"], src="H03 part 1", check=FRAC(1 - Fraction(9, 10) ** 2)),

Q(id="SC1-08", topic="Q1", name="Unix permissions", tags=["access-control"],
  code="-rwxr-x---  report.sh",
  prompt="Which statements about these permissions are correct?" + SA,
  options=[("The owner can write the file.", "Right: rwx."),
           ("Members of the group can read and execute it.", "Right: r-x."),
           ("Members of the group can write it.", "Wrong: the group's w is -."),
           ("Everyone else can read it.", "Wrong: others have ---.")],
  ans=[0, 1], explain="Three triples after the file type: owner, group, others. The owner can change them (DAC).",
  know=["sec-ac"], src="H03 part 2"),

Q(id="SC1-09", topic="Q1", name="DAC", tags=["access-control"],
  prompt="What characterises discretionary access control (DAC)?",
  options=[("The owner of an object decides who may access it.", "Right: e.g. chmod."),
           ("A system-wide policy decides, and users cannot pass on rights.", "That is MAC."),
           ("Permissions are given to roles, and users are assigned to roles.", "That is RBAC."),
           ("Access is decided by security labels and dominance.", "That is MAC / Bell-LaPadula.")],
  ans=[0], explain="DAC: the owner decides. MAC: the system decides.",
  know=["sec-ac"], src="H03 part 2"),

Q(id="SC1-10", topic="Q1", name="flat RBAC", tags=["access-control", "calculation"],
  code="UA = {(alice, doctor), (bob, nurse)}\nPA = {(doctor, prescribe), (doctor, read), (nurse, read)}",
  prompt="Which pairs are in AC = PA ∘ UA?" + SA,
  options=[("`(alice, prescribe)`", "Right: alice → doctor → prescribe."),
           ("`(bob, read)`", "Right: bob → nurse → read."),
           ("`(bob, prescribe)`", "Wrong: nurses can't prescribe."),
           ("`(alice, write)`", "Wrong: no role has write.")],
  ans=[0, 1], explain="AC = {(u, p) | ∃r. (u, r) ∈ UA ∧ (r, p) ∈ PA}.",
  know=["sec-ac"], src="H03 part 2", check=lambda t: pairs(t) in compose(UA, PA)),

Q(id="SC1-11", topic="Q1", name="hierarchical RBAC", tags=["access-control", "calculation"],
  code="UA = {(alice, doctor), (bob, nurse)}\nRH = {(doctor, doctor), (nurse, nurse), (doctor, nurse)}\nPA = {(nurse, read), (doctor, prescribe)}",
  prompt="Which pairs are in AC = PA ∘ RH ∘ UA?" + SA,
  options=[("`(alice, read)`", "Right: the doctor inherits the nurse's read through (doctor, nurse)."),
           ("`(alice, prescribe)`", "Right: through (doctor, doctor)."),
           ("`(bob, read)`", "Right: through (nurse, nurse)."),
           ("`(bob, prescribe)`", "Wrong: RH has no (nurse, doctor): juniors don't inherit seniors' permissions.")],
  ans=[0, 1, 2], explain="RH pairs are (senior, junior). Because RH is applied once, it must be reflexive (and transitively closed).",
  know=["sec-ac"], src="H03 part 2; Jan 2023 Q1", check=lambda t: pairs(t) in compose(UA2, RH2, PA2)),

Q(id="SC1-12", topic="Q1", name="RH direction", tags=["access-control"],
  prompt="In hierarchical RBAC, what does a pair (r1, r2) in RH mean?",
  options=[("r1 is senior to r2 and inherits r2's permissions.", "Right: (senior, junior)."),
           ("r2 is senior to r1.", "The senior comes first."),
           ("r1 and r2 must never be held by the same user.", "That is a separation-of-duty constraint."),
           ("A user may hold r1 or r2, but not both.", "That is also a constraint, not the hierarchy.")],
  ans=[0], explain="AC = PA ∘ RH ∘ UA: a user's role reaches every junior role through RH.",
  know=["sec-ac"], src="H03 part 2"),

Q(id="SC1-13", topic="Q1", name="dominance", tags=["access-control", "calculation"],
  prompt="Which labels does (Secret, {A, B}) dominate?" + SA,
  options=[("`(Confidential, {A})`", "Right: Secret ≥ Confidential and {A, B} ⊇ {A}."),
           ("`(Secret, {B})`", "Right: same level, and {A, B} ⊇ {B}."),
           ("`(Top Secret, {A})`", "Wrong: the level is lower than Top Secret."),
           ("`(Confidential, {A, C})`", "Wrong: {A, B} does not contain C.")],
  ans=[0, 1], explain="(l1, c1) dominates (l2, c2) iff l1 ≥ l2 and c1 ⊇ c2.",
  know=["sec-blp"], src="H03 part 2", check=lambda t: dominates((2, {"A", "B"}), label(t))),

Q(id="SC1-14", topic="Q1", name="BLP access", tags=["access-control", "calculation"],
  prompt="Under Bell-LaPadula, which accesses are allowed for a subject labelled (Secret, {A})?" + SA,
  options=[("`read (Confidential, {A})`", "Right: the subject dominates the object (no read UP is broken)."),
           ("`write (Top Secret, {A})`", "Right: writing up is allowed; the object dominates the subject."),
           ("`read (Top Secret, {A})`", "Wrong: no read up."),
           ("`write (Confidential, {A})`", "Wrong: no write down.")],
  ans=[0, 1], explain="Read only if subject dominates object; write only if object dominates subject.",
  know=["sec-blp"], src="H03 part 2", check=blp_ok),

Q(id="SC1-15", topic="Q1", name="why no write down", tags=["access-control"],
  prompt="Why does Bell-LaPadula forbid writing down?",
  options=[("So that a Trojan horse running with a high label cannot copy secret data into a low-labelled file.", "Right."),
           ("So that low-cleared users cannot modify high-integrity data.", "That is an integrity model (Biba), not BLP."),
           ("To make the system faster.", "It is about information flow, not speed."),
           ("Because high-cleared users are not trusted to read.", "Reading down is allowed.")],
  ans=[0], explain="BLP protects confidentiality: information may flow up, never down (unless a trusted subject downgrades it).",
  know=["sec-blp"], src="H03 part 2"),

Q(id="SC1-16", topic="Q1", name="privacy", tags=["access-control"],
  prompt="A 'sign in with ...' provider learns every service you log in to, and when. What kind of harm is this?",
  options=[("A privacy harm: tracking and profiling you", "Right: privacy is not the same as confidentiality."),
           ("A confidentiality breach of your password", "Your password is not revealed to the services."),
           ("An integrity attack", "Nothing is modified."),
           ("An availability attack", "Nothing stops working.")],
  ans=[0], explain="The examiners distinguish privacy (linking, tracking, profiling a person) from confidentiality.",
  know=["sec-cia"], src="H01; H03 part 1"),

Q(id="SC1-17", topic="Q1", name="break-glass", tags=["access-control"],
  prompt="What is 'break-glass' access?",
  options=[("An emergency override of the normal access policy, logged and reviewed afterwards", "Right."),
           ("Breaking a password by brute force", "That is an attack, not a control."),
           ("Revoking every permission at once", "It grants access, in emergencies."),
           ("A physical lock on the server room", "It is a policy mechanism.")],
  ans=[0], explain="For example, a doctor in an emergency opens a record they normally may not, and the access is audited.",
  know=["sec-blp"], src="H03 part 2"),

Q(id="SC1-18", topic="Q1", name="MAC vs DAC", tags=["access-control"],
  prompt="Which statements about mandatory access control (MAC) are correct?" + SA,
  options=[("The policy is system-wide.", "Right."),
           ("Subjects cannot pass on their rights to others.", "Right."),
           ("Owners decide who may read their files.", "Wrong: that is DAC."),
           ("It is mainly expressed with Unix chmod.", "Wrong: chmod is DAC.")],
  ans=[0, 1], explain="Legitimate downward flows in MAC need trusted subjects or temporary downgrading.",
  know=["sec-blp"], src="H03 part 2"),

# =============================== Q2 Cryptography ===============================
Q(id="SC2-01", topic="Q2", name="OTP conditions", tags=["crypto"],
  prompt="Which conditions does the one-time pad need for perfect secrecy?" + SA,
  options=[("The key is truly random.", "Right."),
           ("The key is as long as the message.", "Right."),
           ("The key is used only once.", "Right."),
           ("A short key is repeated to cover the message.", "Wrong: that is a Vigenère-style weakness.")],
  ans=[0, 1, 2], explain="Then every plaintext of that length is equally likely given the ciphertext.",
  know=["sec-classical"], src="H04"),

Q(id="SC2-02", topic="Q2", name="OTP XOR", tags=["crypto", "calculation"],
  prompt="With the one-time pad c = m ⊕ k, what is c for m = `1011` and k = `0110`?",
  options=[("`1101`", "Right: 1⊕0, 0⊕1, 1⊕1, 1⊕0."),
           ("`1111`", "1 ⊕ 1 is 0 in the third bit."),
           ("`0010`", "That is AND, not XOR."),
           ("`0110`", "That is just the key.")],
  ans=[0], explain="XOR is 1 when the bits differ.",
  know=["sec-classical"], src="H04", check=VAL(XOR("1011", "0110"))),

Q(id="SC2-03", topic="Q2", name="key reuse", tags=["crypto"],
  prompt="Two messages are encrypted with the same one-time pad key: c1 = m1 ⊕ k, c2 = m2 ⊕ k. What does an eavesdropper get from c1 ⊕ c2?",
  options=[("m1 ⊕ m2: the key cancels out", "Right: known or guessable parts of one message reveal the other."),
           ("The key k", "k cancels; it is not revealed directly."),
           ("Nothing useful, the pad is still perfectly secure", "Perfect secrecy needs the key to be used ONCE."),
           ("m1 alone", "Only the XOR of the two messages.")],
  ans=[0], explain="(m1 ⊕ k) ⊕ (m2 ⊕ k) = m1 ⊕ m2.",
  know=["sec-classical"], src="H04"),

Q(id="SC2-04", topic="Q2", name="OTP integrity", tags=["crypto"],
  prompt="What happens if an attacker flips one bit of a one-time-pad ciphertext?",
  options=[("The same bit of the decrypted plaintext flips, and the receiver can't tell.", "Right: the OTP is malleable and gives no integrity."),
           ("Decryption fails with an error.", "XOR decryption always gives some result."),
           ("The whole plaintext becomes random.", "Only that one bit changes."),
           ("The key is revealed.", "No.")],
  ans=[0], explain="Confidentiality is not integrity: add a MAC or use authenticated encryption.",
  know=["sec-classical"], src="H04"),

Q(id="SC2-05", topic="Q2", name="Vigenère key", tags=["crypto", "calculation"],
  prompt="A Vigenère cipher (A = 0, ..., Z = 25, c = p + k mod 26) turns the plaintext HI into the ciphertext OK. What is the key?",
  options=[("`HC`", "Right: O − H = 14 − 7 = 7 (H); K − I = 10 − 8 = 2 (C)."),
           ("`TY`", "That is p − c; the key is c − p."),
           ("`OK`", "That is the ciphertext."),
           ("`VS`", "That is p + c.")],
  ans=[0], explain="Known plaintext reveals the key directly: k = c − p mod 26.",
  know=["sec-classical"], src="H04",
  check=VAL("".join(chr((ord(c) - ord(p)) % 26 + 65) for p, c in zip("HI", "OK")))),

Q(id="SC2-06", topic="Q2", name="transposition", tags=["crypto"],
  prompt="A ciphertext has exactly the same letter frequencies as normal English. What does that suggest?",
  options=[("A transposition cipher: the letters are rearranged, not replaced.", "Right."),
           ("A one-time pad.", "OTP ciphertext looks uniformly random."),
           ("A mono-alphabetic substitution.", "That keeps the frequency PROFILE but moves it to other letters."),
           ("AES in ECB mode.", "Block cipher output does not look like English.")],
  ans=[0], explain="Transposition keeps letter frequencies; substitution then transposition gives a product cipher.",
  know=["sec-classical"], src="H04"),

Q(id="SC2-07", topic="Q2", name="Feistel round", tags=["crypto", "calculation"],
  prompt="One Feistel round with L0 = `1010`, R0 = `0110`, K = `1100` and F(R, K) = R ⊕ K. What is (L1, R1)?",
  options=[("`(0110, 0000)`", "Right: L1 = R0 = 0110; R1 = L0 ⊕ F(R0, K) = 1010 ⊕ 1010 = 0000."),
           ("`(1010, 0000)`", "L1 is the old RIGHT half."),
           ("`(0110, 1010)`", "R1 is L0 ⊕ F(R0, K), not F alone."),
           ("`(0000, 0110)`", "The halves are swapped the other way.")],
  ans=[0], explain="L(i+1) = R(i); R(i+1) = L(i) ⊕ F(R(i), K(i)).",
  know=["sec-block"], src="H05",
  check=VAL("(" + "0110" + ", " + XOR("1010", XOR("0110", "1100")) + ")")),

Q(id="SC2-08", topic="Q2", name="DES and AES", tags=["crypto"],
  prompt="Which statements about DES and AES are correct?" + SA,
  options=[("DES has a 56-bit key.", "Right."),
           ("AES has a 128-bit block.", "Right (with 128/192/256-bit keys)."),
           ("Feistel decryption works even if F is not invertible.", "Right: the same structure with the keys reversed."),
           ("AES is a Feistel cipher.", "Wrong: AES is a substitution-permutation network; DES is Feistel.")],
  ans=[0, 1, 2], explain="DES: 64-bit block, 16 rounds, key too short today (3DES as a stopgap).",
  know=["sec-block"], src="H05"),

Q(id="SC2-09", topic="Q2", name="ECB", tags=["crypto"],
  prompt="Why is ECB mode insecure for images or structured data?",
  options=[("Identical plaintext blocks give identical ciphertext blocks, so patterns show.", "Right."),
           ("It needs a key as long as the message.", "That is the OTP."),
           ("It cannot be decrypted.", "It can."),
           ("It uses a random IV that leaks the key.", "ECB uses no IV; CBC does.")],
  ans=[0], explain="CBC chains blocks with a random IV; neither ECB nor CBC gives integrity (GCM does).",
  know=["sec-block"], src="H05"),

Q(id="SC2-10", topic="Q2", name="symmetric keys", tags=["crypto", "calculation"],
  prompt="10 users each want a separate symmetric key with every other user. How many keys are needed?",
  options=[("`45`", "Right: n(n−1)/2 = 10 × 9 / 2."),
           ("`90`", "Each key is shared by a pair; don't count it twice."),
           ("`10`", "That would be one key per user (public-key style)."),
           ("`100`", "That counts every ordered pair, including users with themselves.")],
  ans=[0], explain="One of symmetric cryptography's limits: n(n−1)/2 keys, plus how to establish them.",
  know=["sec-block"], src="H05", check=VAL(10 * 9 // 2)),

Q(id="SC2-11", topic="Q2", name="RSA d", tags=["crypto", "calculation"],
  prompt="RSA with p = 5, q = 11 and e = 3. What is the private exponent d?",
  options=[("`27`", "Right: φ = 40 and 3 × 27 = 81 = 2 × 40 + 1."),
           ("`13`", "3 × 13 = 39, not 1 mod 40."),
           ("`37`", "3 × 37 = 111 = 31 mod 40."),
           ("`17`", "3 × 17 = 51 = 11 mod 40.")],
  ans=[0], explain="n = 55, φ = (5−1)(11−1) = 40, d = e⁻¹ mod φ.",
  know=["sec-rsa"], src="H06", check=lambda t: rsa_val(t) == pow(3, -1, 40)),

Q(id="SC2-12", topic="Q2", name="RSA encrypt", tags=["crypto", "calculation"],
  prompt="With the public key (n, e) = (55, 3), what is the encryption of m = 2?",
  options=[("`8`", "Right: 2³ = 8 mod 55."),
           ("`6`", "That is 2 × 3; RSA raises to the power e."),
           ("`2`", "Encryption changes the message."),
           ("`27`", "27 is d, not the ciphertext.")],
  ans=[0], explain="c = m^e mod n.",
  know=["sec-rsa"], src="H06", check=lambda t: rsa_val(t) == pow(2, 3, 55)),

Q(id="SC2-13", topic="Q2", name="RSA decrypt", tags=["crypto", "calculation"],
  prompt="With n = 55 and d = 27, what does the ciphertext c = 8 decrypt to?",
  options=[("`2`", "Right: 8^27 mod 55 = 2."),
           ("`8`", "Decryption changes it back."),
           ("`27`", "That is d."),
           ("`3`", "That is e.")],
  ans=[0], explain="m = c^d mod n. Check: 2³ = 8.",
  know=["sec-rsa"], src="H06", check=lambda t: rsa_val(t) == pow(8, 27, 55)),

Q(id="SC2-14", topic="Q2", name="encrypt for Bob", tags=["crypto"],
  prompt="Alice wants to send Bob a message only Bob can read using RSA. Which key does she use?",
  options=[("Bob's public key", "Right: only Bob's private key can decrypt it."),
           ("Alice's private key", "That signs; anyone with Alice's public key could read it."),
           ("Bob's private key", "Alice doesn't have it."),
           ("Alice's public key", "Then only Alice could decrypt it.")],
  ans=[0], explain="Encrypt with the RECIPIENT's public key. The examiners take marks if you don't say which key first.",
  know=["sec-rsa"], src="H06"),

Q(id="SC2-15", topic="Q2", name="sign", tags=["crypto"],
  prompt="Alice wants to sign a message so anyone can check it came from her. Which key does she use?",
  options=[("Alice's private key", "Right: s = m^d mod n; anyone checks with her public key."),
           ("Alice's public key", "Anyone has it, so it proves nothing."),
           ("The recipient's public key", "That encrypts."),
           ("A shared symmetric key", "Then the recipient could forge it: no non-repudiation.")],
  ans=[0], explain="Signatures give integrity, authenticity and non-repudiation, not confidentiality.",
  know=["sec-rsa", "sec-hash-pki"], src="H06"),

Q(id="SC2-16", topic="Q2", name="RSA homomorphic", tags=["crypto", "calculation"],
  prompt="Textbook RSA with (n, e) = (55, 3): E(m) = m³ mod 55. E(2) · E(3) mod 55 equals which ciphertext?",
  options=[("`E(6)`", "Right: m1^e · m2^e = (m1 m2)^e, so RSA is multiplicatively homomorphic."),
           ("`E(5)`", "Multiplying ciphertexts multiplies plaintexts; it doesn't add them."),
           ("`E(8)`", "8 is E(2) itself."),
           ("`E(1)`", "No.")],
  ans=[0], explain="8 × 27 = 216 = 51 mod 55 = 6³ mod 55. Useful (computing on encrypted data) but also malleable.",
  know=["sec-rsa"], src="H06; Jan 2024 Q2",
  check=lambda t: pow(int(strip(t)[2:-1]), 3, 55) == (pow(2, 3, 55) * pow(3, 3, 55)) % 55),

Q(id="SC2-17", topic="Q2", name="collision resistance", tags=["crypto"],
  prompt="Which property means it is infeasible to find ANY two different inputs with the same hash?",
  options=[("Collision resistance", "Right."),
           ("Second-preimage resistance", "That fixes one input x and asks for another with the same hash."),
           ("Preimage resistance", "That asks for an input with a GIVEN hash value."),
           ("Compression", "That is about output length.")],
  ans=[0], explain="Collision resistance implies second-preimage resistance, not the reverse.",
  know=["sec-hash-pki"], src="Jan 2023/2024 papers"),

Q(id="SC2-18", topic="Q2", name="password storage", tags=["crypto"],
  prompt="Which are good ways to store user passwords?" + SA,
  options=[("Argon2id with a per-user salt", "Right: slow, salted, adaptive."),
           ("bcrypt", "Right."),
           ("Unsalted SHA-256", "Wrong: fast to guess, rainbow tables, equal passwords give equal hashes."),
           ("Encrypted with AES under a server key", "Wrong: reversible; whoever gets the key gets every password.")],
  ans=[0, 1], explain="Passwords should be hashed with a slow, salted function, never encrypted.",
  know=["sec-hash-pki"], src="Jan 2023 paper; H15-16"),

Q(id="SC2-19", topic="Q2", name="HTTPS padlock", tags=["crypto"],
  prompt="What does the HTTPS padlock give the user?" + SA,
  options=[("Some assurance that the key belongs to whoever controls the domain name in the URL", "Right, as checked by a trusted CA."),
           ("A confidential and integrity-protected channel", "Right."),
           ("Assurance that the website is honest", "Wrong: a phishing site can have a valid certificate."),
           ("Assurance to the server of who the client is", "Wrong: the server learns nothing unless client certificates or a login are used.")],
  ans=[0, 1], explain="A certificate binds a public key to a domain name; it chains to a root CA in the browser's trust store.",
  know=["sec-hash-pki"], src="Jan 2024 paper"),

Q(id="SC2-20", topic="Q2", name="certificate", tags=["crypto"],
  prompt="What is a certificate?",
  options=[("A CA's signature binding a public key to an identity for a validity period", "Right."),
           ("An encrypted copy of a private key", "Private keys are never in certificates."),
           ("A password hash stored by the browser", "No."),
           ("A symmetric session key", "Session keys are agreed in the protocol, not certified.")],
  ans=[0], explain="Revocation (CRL/OCSP) is slow and often soft-fail; short-lived certificates help.",
  know=["sec-hash-pki"], src="Jan 2023/2024 papers"),

Q(id="SC2-21", topic="Q2", name="substitution", tags=["crypto"],
  prompt="A mono-alphabetic substitution cipher has 26! keys. Why is it still weak?",
  options=[("Frequency analysis reveals the mapping, letter by letter.", "Right."),
           ("26! is a small number.", "26! is about 4 × 10²⁶: brute force is not the problem."),
           ("The key must be sent in clear.", "Not the reason."),
           ("It cannot encrypt spaces.", "Not the reason.")],
  ans=[0], explain="With known plaintext, each known letter pair fixes part of the permutation directly.",
  know=["sec-classical"], src="H04"),

# ---- from the week-4 handouts H07 and H08 (added 2027-01-01)
Q(id="SC2-22", topic="Q2", name="what a MAC gives", tags=["crypto"],
  prompt="Two companies share a secret key and add a message authentication code (MAC) to every order. What does the MAC give them?" + SA,
  options=[("If an order is changed on the way, the other company notices.", "Right: data integrity."),
           ("Each company knows that an order was made by someone who has the shared key.", "Right: data-origin authentication."),
           ("They can prove to a judge which of the two companies wrote an order.", "Wrong: both hold the key, so either could have made the tag. That needs a signature."),
           ("Anyone on the internet can check an order.", "Wrong: checking needs the secret key. A signature can be checked by everybody.")],
  ans=[0, 1], explain="A MAC convinces someone who knows the key. It gives no non-repudiation and no public verification.",
  know=["sec-integrity"], src="H07 s5, s15"),

Q(id="SC2-23", topic="Q2", name="hash on the same page", tags=["crypto"],
  prompt="A download page shows a file and its SHA-256 hash. An attacker who controls the page replaces the file. What does checking the hash show?",
  options=[("Nothing useful: the attacker can replace the hash as well, so the check still passes.", "Right: a hash uses no key, so anyone can compute it."),
           ("That the file was changed, because hashes can't be copied.", "Anyone can compute the hash of the new file and put it there."),
           ("Who created the file.", "A hash alone says nothing about who made the data."),
           ("That the file is encrypted.", "A hash doesn't encrypt anything.")],
  ans=[0], explain="A hash detects a change only if the hash itself is trustworthy. To show who made the file, sign it.",
  know=["sec-integrity"], src="H07 s5, s14"),

Q(id="SC2-24", topic="Q2", name="sign the hash", tags=["crypto"],
  prompt="Why does a signer sign the hash of a message instead of the message itself?",
  options=[("The digest is short, so signing is efficient, and it still covers the whole message.", "Right, as long as the hash function is secure."),
           ("The hash keeps the message secret.", "The message is usually sent along in the open; signatures give no confidentiality."),
           ("The verifier then needs no public key.", "The verifier still needs the signer's public key."),
           ("A hash can be reversed to get the message back.", "A hash is one-way.")],
  ans=[0], explain="If the hash function is not collision resistant, one signature could fit two different messages.",
  know=["sec-integrity"], src="H07 s16"),

Q(id="SC2-25", topic="Q2", name="RSA signature", tags=["crypto", "calculation"],
  prompt="RSA with public key (n, e) = (33, 3) and private key d = 7. The hash of the message is h(m) = 5. What is the signature?",
  options=[("`14`", "Right: 5^7 mod 33 = 14."),
           ("`26`", "That is 5^3 mod 33: it uses the public key. You sign with the private one."),
           ("`2`", "That is 5 × 7 mod 33. RSA raises to a power."),
           ("`5`", "That is the hash itself, not yet signed.")],
  ans=[0], explain="s = h(m)^d mod n. 5² = 25, 5⁴ = 625 = 31, and 31 × 25 × 5 = 14 mod 33. The verifier checks 14³ mod 33 = 5.",
  know=["sec-integrity", "sec-rsa"], src="H07 s18-19", check=lambda t: rsa_val(t) == pow(5, 7, 33)),

Q(id="SC2-26", topic="Q2", name="hybrid encryption", tags=["crypto"],
  prompt="Alice sends Bob a 2 GB file with hybrid encryption. What does she do?",
  options=[("She encrypts the file with a random symmetric key, and that key with Bob's public key.", "Right: fast for the big file, and no key has to be shared in advance."),
           ("She encrypts the whole file with Bob's public key.", "Public-key encryption is for small pieces of data, such as a key."),
           ("She encrypts the file with a random symmetric key, and that key with her own private key.", "Then anyone with Alice's public key could get the key and read the file."),
           ("She encrypts the file with a symmetric key and sends the key along unprotected.", "Then anyone listening can decrypt the file.")],
  ans=[0], explain="Each part does what it is good at: symmetric for bulk data, public-key to protect one small key.",
  know=["sec-integrity"], src="H07 s3"),

Q(id="SC2-27", topic="Q2", name="broken hash functions", tags=["crypto"],
  prompt="Which hash functions should be treated as broken for collision resistance?" + SA,
  options=[("MD5", "Right."), ("SHA-1", "Right."), ("SHA-256", "No: it is part of SHA-2 and still fine."), ("SHA-3", "No: it is the newer standard.")],
  ans=[0, 1], explain="Use SHA-256 or SHA-3. For passwords, use a slow password hash such as Argon2id instead.",
  know=["sec-hashfn"], src="H07 s8"),

Q(id="SC2-28", topic="Q2", name="LRC", tags=["crypto", "calculation"],
  prompt="The blocks `1100` and `1010` are sent with their LRC, the XOR of the blocks: `0110`. An attacker changes the blocks. Which change does the LRC NOT detect?",
  options=[("`0100`, `0010`", "Right: the first bit is flipped in both blocks, so the XOR is still 0110."),
           ("`0100`, `1010`", "One flipped bit: the XOR becomes 1110, so it is detected."),
           ("`1101`, `1010`", "One flipped bit: the XOR becomes 0111, so it is detected."),
           ("`1100`, `1000`", "One flipped bit: the XOR becomes 0100, so it is detected.")],
  ans=[0], explain="An even number of flips in the same bit position cancels out. That is why an LRC is not cryptographic.",
  know=["sec-hashfn"], src="H07 s7",
  check=lambda t: XOR(*[strip(x) for x in t.split(",")]) == "0110"),

Q(id="SC2-29", topic="Q2", name="browser checks", tags=["crypto"],
  prompt="What does a browser check before it accepts a website's certificate?" + SA,
  options=[("Whether the certificate chain leads to a trusted root", "Right."),
           ("Whether it is valid for the requested domain name", "Right."),
           ("Whether it is within its validity period and has not been revoked", "Right: these are two of the four checks."),
           ("Whether the organisation behind the site is honest", "Wrong: no certificate can tell you that.")],
  ans=[0, 1, 2], explain="Four checks: chain, domain name, validity period, revocation.",
  know=["sec-pki"], src="H08 s10"),

Q(id="SC2-30", topic="Q2", name="certificate chain", tags=["crypto"],
  prompt="A server certificate is signed by an intermediate CA that the browser does not know. When can the browser still trust it?",
  options=[("If the intermediate CA's own certificate is signed by a root CA the browser trusts", "Right: trust is passed on through signatures."),
           ("Never: every CA must be built into the browser.", "Only the root CAs are trusted in advance."),
           ("If the server signs the intermediate CA's certificate", "It is the other way round."),
           ("If the certificate has not expired, whoever signed it", "The validity period is only one of the checks.")],
  ans=[0], explain="Root CA → intermediate CA → server certificate. The browser checks the signatures from the server back to the root.",
  know=["sec-pki"], src="H08 s7"),

Q(id="SC2-31", topic="Q2", name="reasons to revoke", tags=["crypto"],
  prompt="For which reasons is a certificate put on a certificate revocation list (CRL)?" + SA,
  options=[("Its private key has been stolen.", "Right: key compromise."),
           ("The CA that issued it has been compromised.", "Right."),
           ("The certification has been terminated.", "Right."),
           ("It has reached the end of its validity period.", "Wrong: then it has expired, and browsers reject it without any list.")],
  ans=[0, 1, 2], explain="Revoking is for certificates that must stop working BEFORE they expire.",
  know=["sec-pki"], src="H08 s9"),

Q(id="SC2-32", topic="Q2", name="short certificate lifetime", tags=["crypto"],
  prompt="Why do certificates with a lifetime of 3 months keep the certificate revocation list (CRL) short?",
  options=[("A revoked certificate can leave the list once it has expired, which happens soon.", "Right (Jan 2023 official answer)."),
           ("Certificates with a short lifetime can't be revoked.", "They can, if the key is stolen for example."),
           ("Browsers don't check short-lived certificates.", "They check every certificate."),
           ("The private keys are shorter.", "The lifetime has nothing to do with the key length.")],
  ans=[0], explain="A shorter list is quicker to download and to check, so pages load faster. Asked in 2020 and 2023.",
  know=["sec-pki"], src="Jan 2023 paper; H08 s9"),

Q(id="SC2-33", topic="Q2", name="extra key bits", tags=["crypto", "calculation"],
  prompt="Searching all keys of a cipher takes an attacker 1 hour on average. The key is made 3 bits longer. How long does it take now?",
  options=[("`8 hours`", "Right: every extra bit doubles the keyspace, 2 × 2 × 2 = 8."),
           ("`3 hours`", "Each bit multiplies the time by 2; it doesn't add an hour."),
           ("`4 hours`", "That would be 2 extra bits."),
           ("`6 hours`", "Doubling three times is 2 × 2 × 2, not 2 × 3.")],
  ans=[0], explain="A k-bit key has 2^k values, so 3 more bits mean 2³ = 8 times as many keys.",
  know=["sec-keysearch"], src="H08 s13-15", check=lambda t: strip(t) == f"{2 ** 3} hours"),

Q(id="SC2-34", topic="Q2", name="average search time", tags=["crypto", "calculation"],
  prompt="An attacker tests 10^12 keys per second. About how long does it take ON AVERAGE to find a 56-bit key?",
  options=[("`10 hours`", "Right: 2^55 / 10^12 = 36,000 seconds."),
           ("`20 hours`", "That is the worst case, 2^56 / 10^12: trying every key."),
           ("`5 hours`", "That is a quarter of the keys. On average you need half of them."),
           ("`40 hours`", "That is twice the worst case.")],
  ans=[0], explain="Average time = 2^(k−1) / r. This is why the 56-bit key of DES is too short today.",
  know=["sec-keysearch"], src="H08 s15",
  check=lambda t: abs(float(strip(t).split()[0]) - 2 ** 55 / 1e12 / 3600) < 0.5),

# =============================== Q3 Protocols ===============================
Q(id="SC3-01", topic="Q3", name="intruder", tags=["protocols"],
  prompt="Which are standard assumptions about the intruder in protocol design?" + SA,
  options=[("They can read every message on the network.", "Right."),
           ("They can intercept messages and send messages under any name.", "Right."),
           ("They may be a legitimate user of the system.", "Right."),
           ("They cannot know any old session key.", "Wrong: assume they know sufficiently old session keys.")],
  ans=[0, 1, 2], explain="Honest agents 'do not think': they accept anything in the expected format.",
  know=["sec-protocols"], src="Ch05"),

Q(id="SC3-02", topic="Q3", name="nonce", tags=["protocols"],
  prompt="What is a nonce for in a protocol?",
  options=[("Freshness: proving a message belongs to this run (challenge-response)", "Right."),
           ("Encrypting the session key", "Keys do that."),
           ("Naming the principals", "Names are bound separately."),
           ("Compressing messages", "No.")],
  ans=[0], explain="A fresh random number the other side must return inside protected content.",
  know=["sec-protocols"], src="Ch05"),

Q(id="SC3-03", topic="Q3", name="Lowe's fix", tags=["protocols"],
  prompt="Which message is Lowe's fix for the Needham-Schroeder public-key protocol (NSPK)?",
  options=[("`B -> A: {NA, NB, B}pk(A)`", "Right: the responder's name inside the encryption."),
           ("`B -> A: {NA, NB}pk(A), B`", "B's name outside the encryption is not bound to it."),
           ("`B -> A: {NA, NB, A}pk(B)`", "Wrong key and wrong name."),
           ("`B -> A: NA, NB`", "Sending nonces in clear destroys their secrecy.")],
  ans=[0], explain="Binding the name stops the intruder relaying B's reply as if it came from himself.",
  know=["sec-protocols"], src="Ch05"),

Q(id="SC3-04", topic="Q3", name="Denning-Sacco", tags=["protocols"],
  prompt="What is the Denning-Sacco attack on Needham-Schroeder shared-key (NSCK)?",
  options=[("Replaying an old ticket with a compromised old session key in message 3", "Right: B has no freshness for that message."),
           ("Reflecting B's nonce back to B", "That is reflection."),
           ("Lowe's man-in-the-middle with two sessions", "That attacks the PUBLIC-key protocol."),
           ("Guessing the server's long-term key", "The attack needs no guessing.")],
  ans=[0], explain="Fix: timestamps or B's own nonce inside the ticket.",
  know=["sec-protocols"], src="Ch05"),

Q(id="SC3-05", topic="Q3", name="AnB goals", tags=["protocols"],
  prompt="In AnB, which goals are written correctly?" + SA,
  options=[("`A *->* B: M` means M is sent securely (authentic and confidential).", "Right."),
           ("`A *-> B: M` means M is sent authentically.", "Right."),
           ("`A ->* B: M` means M is sent confidentially.", "Right."),
           ("`A -> B: M` means M is secret.", "Wrong: that is an action, not a goal; secrecy goals use the bullet marks or 'secret'.")],
  ans=[0, 1, 2], explain="A bullet on the sender's side = authentic from A; on the receiver's side = only B can read it.",
  know=["sec-formal"], src="Ch06"),

Q(id="SC3-06", topic="Q3", name="minimal knowledge", tags=["protocols"],
  prompt="What happens if a role in an AnB specification is given more initial knowledge than it really has?",
  options=[("False attacks: the intruder, playing that role, can do more than is possible in reality.", "Right."),
           ("An insecure protocol may be reported as secure.", "Extra knowledge adds attacks; it doesn't hide them."),
           ("Nothing: knowledge is ignored by OFMC.", "Knowledge decides what each role can decrypt."),
           ("The protocol cannot be run.", "It runs, with wrong results.")],
  ans=[0], explain="Knowledge must be minimal.",
  know=["sec-formal"], src="Ch06"),

Q(id="SC3-07", topic="Q3", name="DecSym", tags=["protocols"],
  prompt="The intruder knows {|m|}k and k. Which Dolev-Yao rule gives m?",
  options=[("DecSym", "Right: symmetric decryption with the derived key."),
           ("DecAsym", "That is for {m}k with inv(k)."),
           ("OpenSig", "That opens signed content {m}inv(k)."),
           ("Proj", "That takes a component of a pair.")],
  ans=[0], explain="Name every rule, and never decrypt before deriving the key.",
  know=["sec-formal"], src="Ch06"),

Q(id="SC3-08", topic="Q3", name="OpenSig", tags=["protocols"],
  prompt="Which statements about the intruder's Dolev-Yao abilities are correct?" + SA,
  options=[("From {m}inv(k), the intruder gets m (OpenSig): signed content is readable.", "Right."),
           ("The intruder can apply any public function to terms it knows (Composition).", "Right."),
           ("The intruder can compute inv(k) from k.", "Wrong: inv is not a public function."),
           ("The intruder can apply private functions it doesn't know.", "Wrong.")],
  ans=[0, 1], explain="Rules: Axiom, Composition, Proj, DecSym, DecAsym, OpenSig, Algebra.",
  know=["sec-formal"], src="Ch06"),

Q(id="SC3-09", topic="Q3", name="OFMC results", tags=["protocols"],
  prompt="Which statements about OFMC results are correct?" + SA,
  options=[("If OFMC finds an attack, the attack is real (in the model).", "Right."),
           ("If OFMC finds no attack, that is not a proof of security.", "Right: it is a semi-decision procedure, maybe bounded."),
           ("If OFMC finds no attack, the protocol is proven secure for any number of sessions.", "Wrong: that needs e.g. an interactive proof."),
           ("OFMC decides security for every protocol.", "Wrong: verification is undecidable in general.")],
  ans=[0, 1], explain="Semi-decision: 'attack' answers are trustworthy; 'no attack found' is not a proof.",
  know=["sec-formal"], src="Ch06"),

Q(id="SC3-10", topic="Q3", name="reflection", tags=["protocols"],
  prompt="An intruder sends a challenge back to the agent who issued it, so that agent answers its own challenge. What attack is this?",
  options=[("Reflection", "Right."), ("Replay", "Replay reuses an old message in a new run."),
           ("Type flaw", "That reads a field as another type."), ("Binding", "That uses a message in a context it was not meant for.")],
  ans=[0], explain="Fix: put the sender's name (or a direction marker) inside the protected message.",
  know=["sec-protocols"], src="Ch05"),

Q(id="SC3-11", topic="Q3", name="type flaw", tags=["protocols"],
  prompt="In Otway-Rees, the fields M, A, B can be accepted as the key KAB when their lengths match. What kind of attack is this?",
  options=[("A type flaw attack", "Right."), ("A reflection attack", "Nothing is sent back to its sender."),
           ("A Denning-Sacco attack", "That replays an old key."), ("A denial of service", "The agent accepts a wrong key; service continues.")],
  ans=[0], explain="A field is parsed as a different type. Fix: typed messages / tags.",
  know=["sec-protocols"], src="Ch05"),

Q(id="SC3-12", topic="Q3", name="Diffie-Hellman", tags=["protocols"],
  prompt="Unauthenticated Diffie-Hellman is open to a man-in-the-middle. What fixes it?",
  options=[("Authenticating the half-keys, e.g. signing them", "Right."),
           ("Using larger primes", "The attack is not about breaking the maths."),
           ("Sending the half-keys twice", "The intruder can replace both copies."),
           ("Encrypting the half-keys with the agreed key", "The key doesn't exist yet.")],
  ans=[0], explain="The intruder runs one DH exchange with each side; only authentication can stop that.",
  know=["sec-protocols"], src="Ch05"),

Q(id="SC3-13", topic="Q3", name="Rice", tags=["protocols"],
  prompt="Which result shows that every non-trivial semantic property of programs is undecidable?",
  options=[("Rice's theorem", "Right."), ("Lowe's attack", "That is a protocol attack."),
           ("The Dolev-Yao model", "That is an intruder model."), ("Kerckhoffs's principle", "That is about keeping only the key secret.")],
  ans=[0], explain="So a general protocol verifier cannot exist; tools bound the search or are semi-decision procedures.",
  know=["sec-formal"], src="Ch06"),

Q(id="SC3-14", topic="Q3", name="infinite state", tags=["protocols"],
  prompt="Why is the state space of protocol verification infinite?" + SA,
  options=[("Messages can be arbitrarily large (h(h(h(...))))", "Right."),
           ("There can be unboundedly many sessions.", "Right."),
           ("There can be unboundedly many fresh nonces.", "Right."),
           ("Because every agent has a different name.", "Wrong: names are not the source.")],
  ans=[0, 1, 2], explain="Tools bound some of these, or accept being semi-decision procedures.",
  know=["sec-formal"], src="Ch06"),

Q(id="SC3-15", topic="Q3", name="OFMC trace", tags=["protocols"],
  code="(x502,1) -> i: {NA(1),x502}_(pk(i))\ni -> (x501,1): {NA(1),x502}_(pk(x501))",
  prompt="In an OFMC trace, what is `i`?",
  options=[("The intruder", "Right."), ("The initiator", "Honest agents appear as names like x502."),
           ("A session number", "Sessions are the number after the comma: (x502,1)."), ("An index into the nonce list", "No.")],
  ans=[0], explain="Here the intruder decrypts with his own key and re-encrypts for x501: Lowe's attack shape.",
  know=["sec-formal"], src="Ch06"),

Q(id="SC3-16", topic="Q3", name="PKI limits", tags=["protocols"],
  prompt="A PKI distributes authentic public keys. Why are protocols still needed?",
  options=[("A PKI doesn't give freshness, authentication of a live peer, or key agreement.", "Right."),
           ("Public keys are always secret.", "Public keys are public."),
           ("PKI keys can't encrypt anything.", "They can."),
           ("Certificates expire every session.", "No.")],
  ans=[0], explain="That is what protocols like NSPK with Lowe's fix add on top.",
  know=["sec-protocols"], src="Ch05"),

Q(id="SC3-17", topic="Q3", name="Abadi-Needham", tags=["protocols"],
  prompt="What is the Abadi-Needham principle about message content?",
  options=[("Every message should say what it means: name the principals if they matter.", "Right."),
           ("Every message should be as short as possible.", "Not the principle."),
           ("Never use nonces.", "No."),
           ("Always encrypt names separately from data.", "The opposite: bind them together.")],
  ans=[0], explain="Missing names cause binding attacks such as Lowe's.",
  know=["sec-protocols"], src="Ch05"),

Q(id="SC3-18", topic="Q3", name="binding names", tags=["protocols"],
  prompt="Which design lessons come from the protocol-design attempts?" + SA,
  options=[("Encrypt keys for their intended recipients.", "Right."),
           ("Bind names to keys cryptographically, in the same encrypted block.", "Right."),
           ("Use nonces for freshness.", "Right."),
           ("Trust that agents notice suspicious messages.", "Wrong: agents don't think; they accept anything that matches the format.")],
  ans=[0, 1, 2], explain="Plus key confirmation: evidence the other side really has the key.",
  know=["sec-protocols"], src="Ch05"),

# =============================== Q4 Secure design ===============================
Q(id="SC4-01", topic="Q4A", name="CWE CVE CVSS", tags=["secure-design"],
  prompt="Which statements are correct?" + SA,
  options=[("CWE classifies types of weakness, e.g. CWE-89 SQL injection.", "Right."),
           ("A CVE identifies a specific publicly disclosed vulnerability in a product.", "Right."),
           ("CVSS scores the severity of a vulnerability.", "Right."),
           ("A CVE is a class of mistake, and a CWE is one exploitable instance.", "Wrong: the other way round.")],
  ans=[0, 1, 2], explain="A CVE is classified as a CWE and scored with CVSS.",
  know=["sec-sdl"], src="H13"),

Q(id="SC4-02", topic="Q4A", name="weakness vs vulnerability", tags=["secure-design"],
  prompt="'ShopApp v1.1's /orders/<id> lets any logged-in user view other users' orders.' What is this?",
  options=[("A vulnerability: a specific exploitable instance", "Right (an instance of the weakness CWE-639)."),
           ("A weakness: a class of mistake", "It names one system and one endpoint, so it is an instance."),
           ("A CVSS score", "That would be a number."),
           ("A security requirement", "It describes a flaw, not a requirement.")],
  ans=[0], explain="Defect → weakness (class) → vulnerability (specific, exploitable).",
  know=["sec-sdl"], src="H13"),

Q(id="SC4-03", topic="Q4A", name="SDL design phase", tags=["secure-design"],
  prompt="In the Microsoft SDL, in which phase does threat modelling happen?",
  options=[("Design", "Right."), ("Verification", "That has DAST, fuzzing, penetration testing."),
           ("Release", "That has the final review and incident response plan."), ("Response", "That handles incidents after release.")],
  ans=[0], explain="Training → Requirements → Design → Implementation → Verification → Release → Response.",
  know=["sec-sdl", "sec-stride"], src="H13"),

Q(id="SC4-04", topic="Q4A", name="shift left", tags=["secure-design"],
  prompt="Why 'shift left' security?",
  options=[("Defects found late cost much more to fix (patches, releases, customers).", "Right."),
           ("Testing at the end is enough if it is thorough.", "Security is decisions made throughout the lifecycle."),
           ("Left-handed developers write safer code.", "No."),
           ("It removes the need for testing.", "Testing still happens, earlier.")],
  ans=[0], explain="A defect introduced early may be discovered late, when the fix is biggest.",
  know=["sec-sdl"], src="H13"),

Q(id="SC4-05", topic="Q4A", name="good requirement", tags=["secure-design"],
  prompt="Which is a good security requirement?",
  options=[("Every order retrieval must verify ownership on the server before returning order data.", "Right: specific, testable, tied to a threat."),
           ("The system must be secure.", "Not specific or testable."),
           ("Use the best encryption.", "Vague, and not tied to a threat."),
           ("Hackers must not get in.", "Not testable.")],
  ans=[0], explain="Specific, testable, tied to a threat, implemented by a control, verifiable after change.",
  know=["sec-sdl"], src="H13"),

Q(id="SC4-06", topic="Q4A", name="design principles", tags=["secure-design"],
  prompt="Match: the web app's database account can SELECT and INSERT on its own tables, but not DROP them. Which principle is this?",
  options=[("Least privilege", "Right."), ("Complete mediation", "That checks every access, every time."),
           ("Secure by default", "That is about safe default settings."), ("Minimise attack surface", "That removes features and endpoints.")],
  ans=[0], explain="If the app is compromised, the damage is limited to what it was allowed to do.",
  know=["sec-sdl"], src="H13"),

Q(id="SC4-07", topic="Q4A", name="complete mediation", tags=["secure-design"],
  prompt="An app checks the user's permissions once at login and hides admin buttons in the UI. Which principle does it break?",
  options=[("Complete mediation: every access must be authorised, every time, on the server.", "Right."),
           ("Defence in depth", "Possibly too, but the specific failure is not checking each access."),
           ("Secure by default", "That is about defaults."),
           ("Least privilege", "Users don't have extra rights; the checks are missing.")],
  ans=[0], explain="Hiding a button is not protection.",
  know=["sec-sdl", "sec-injection"], src="H13; H15-16"),

Q(id="SC4-08", topic="Q4A", name="STRIDE spoofing", tags=["secure-design"],
  prompt="An attacker uses a stolen session cookie to act as another user. Which STRIDE category?",
  options=[("Spoofing", "Right: pretending to be another principal (authentication)."),
           ("Tampering", "Nothing is modified."), ("Repudiation", "That is denying an action."),
           ("Elevation of privilege", "They act as an existing user, not with new privileges.")],
  ans=[0], explain="S = authentication, T = integrity, R = non-repudiation, I = confidentiality, D = availability, E = authorisation.",
  know=["sec-stride"], src="H14"),

Q(id="SC4-09", topic="Q4A", name="STRIDE repudiation", tags=["secure-design"],
  prompt="A customer claims they never placed an order, and the shop has no logs to show otherwise. Which STRIDE category?",
  options=[("Repudiation", "Right: no evidence of the action."), ("Spoofing", "Nobody impersonates anyone here."),
           ("Information disclosure", "Nothing is leaked."), ("Denial of service", "The service works.")],
  ans=[0], explain="Mitigation: logging with context, signatures.",
  know=["sec-stride"], src="H14"),

Q(id="SC4-10", topic="Q4A", name="STRIDE mapping", tags=["secure-design"],
  prompt="Which pairs of STRIDE threat and broken property are correct?" + SA,
  options=[("Tampering → integrity", "Right."), ("Information disclosure → confidentiality", "Right."),
           ("Elevation of privilege → authorisation", "Right."),
           ("Denial of service → non-repudiation", "Wrong: availability.")],
  ans=[0, 1, 2], explain="STRIDE classifies threat effects; categories can co-occur.",
  know=["sec-stride"], src="H14"),

Q(id="SC4-11", topic="Q4A", name="risk treatment", tags=["secure-design"],
  prompt="Which are risk treatments?" + SA,
  options=[("Accept (retain the risk)", "Right."), ("Mitigate (reduce likelihood or impact)", "Right."),
           ("Transfer (e.g. insurance)", "Right."),
           ("Ignore it without recording a decision", "Wrong: accepting a risk is an explicit, recorded decision.")],
  ans=[0, 1, 2], explain="Also eliminate (avoid). Risk = likelihood × impact.",
  know=["sec-stride"], src="H14"),

Q(id="SC4-12", topic="Q4A", name="trust boundary", tags=["secure-design"],
  prompt="What is a trust boundary?",
  options=[("A point where trust assumptions, authority or privilege change, e.g. browser ↔ web app", "Right."),
           ("The firewall's IP range", "Network boundaries are one example, not the definition."),
           ("The set of trusted CAs", "That is a trust store."),
           ("The maximum number of users", "No.")],
  ans=[0], explain="At each boundary choose controls: authentication, authorisation, validation, encryption, isolation.",
  know=["sec-stride"], src="H14"),

Q(id="SC4-13", topic="Q4A", name="defence in depth", tags=["secure-design"],
  prompt="Parameterised queries AND a least-privilege database account AND monitoring. Which principle is this?",
  options=[("Defence in depth", "Right: one control failing doesn't mean compromise."),
           ("Complete mediation", "That checks every access."),
           ("Secure by default", "That is about defaults."),
           ("Separation of duty", "That splits tasks between people.")],
  ans=[0], explain="Layers of controls.",
  know=["sec-sdl"], src="H13"),

Q(id="SC4-14", topic="Q4A", name="threat modelling output", tags=["secure-design"],
  prompt="What is the output of threat modelling?",
  options=[("A list of threats and mitigations", "Right: useful only if it changes design, implementation or assurance."),
           ("A CVSS score", "That scores a known vulnerability."),
           ("A signed certificate", "No."),
           ("Proof that the system is secure", "It finds concerns; it doesn't prove security.")],
  ans=[0], explain="Four questions: what are we protecting, against whom, where could they get in, what will we do?",
  know=["sec-stride"], src="H14"),

# =============================== Q4 Vulnerabilities ===============================
Q(id="SC4-15", topic="Q4B", name="SQLi fix", tags=["vulns"],
  code="sql = f\"SELECT * FROM users WHERE email = '{email}'\"",
  prompt="What is the best fix for this SQL injection?",
  options=[("Use a parameterised query: `db.execute(\"... WHERE email = ?\", (email,))`", "Right."),
           ("Escape the quotes in email by hand.", "Error-prone and context-dependent; not the preferred fix."),
           ("Hide the error messages.", "The injection still works."),
           ("Check in JavaScript that email has no quotes.", "Client-side checks are bypassed.")],
  ans=[0], explain="Root cause: code and data mixed in one string. Parameterisation keeps them separate.",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-16", topic="Q4B", name="payloads", tags=["vulns"],
  prompt="Which of these are cross-site scripting (XSS) probes?" + SA,
  options=[("`<script>alert(1)</script>`", "Right."),
           ("`\"><img src=x onerror=alert(1)>`", "Right: breaks out of an attribute."),
           ("`' OR 1=1 --`", "Wrong: SQL injection."),
           ("`../../etc/passwd`", "Wrong: path traversal.")],
  ans=[0, 1], explain="Also `; cat /etc/passwd` = command injection.",
  know=["sec-injection"], src="H15-16; Jan 2024 Q4"),

Q(id="SC4-17", topic="Q4B", name="int can't inject", tags=["vulns"],
  code="cur.execute(\"SELECT name FROM users where id=\" + str(uid))   # uid: int",
  prompt="Is this line vulnerable to SQL injection?",
  options=[("No: str of an int contains only digits and a minus sign, so no SQL syntax.", "Right (Jan 2023 official verdict)."),
           ("Yes: it concatenates without quotes.", "That matters for strings; an int can't carry syntax."),
           ("Yes: uid could be ' OR 1=1 --.", "Not as an int."),
           ("It can't be decided without running it.", "The type settles it.")],
  ans=[0], explain="Look at the source's TYPE first. A str concatenated without quotes WOULD be injectable (1 OR 1=1).",
  know=["sec-injection"], src="H15-16; Jan 2023 Q4(d)"),

Q(id="SC4-18", topic="Q4B", name="stored XSS", tags=["vulns"],
  prompt="An attacker posts a comment containing a script, and every visitor who views the comments runs it. What is this?",
  options=[("Stored XSS", "Right: the payload is saved and served to every viewer."),
           ("Reflected XSS", "That echoes the payload from the victim's own request."),
           ("SQL injection", "No query is changed."),
           ("CSRF", "That forges requests; here script runs in the page.")],
  ans=[0], explain="Fix: context-appropriate output encoding (plus validation and CSP).",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-19", topic="Q4B", name="IDOR", tags=["vulns"],
  code="return orders[order_id]",
  prompt="Which statements about this IDOR (CWE-639) are correct?" + SA,
  options=[("The fix is to check that the order's owner is the current user.", "Right."),
           ("Using random UUIDs as order IDs does not fix it.", "Right: IDs leak via URLs, logs and sharing."),
           ("Hiding the order links in the UI fixes it.", "Wrong: the request can be sent directly."),
           ("Requiring login fixes it.", "Wrong: any logged-in user could still read others' orders.")],
  ans=[0, 1], explain="Authorise the specific action on the specific resource; deny unless allowed.",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-20", topic="Q4B", name="path traversal", tags=["vulns"],
  prompt="`BASE_DIR / filename` with filename = `../../etc/passwd`. Which weakness, and which fix?",
  options=[("Path traversal (CWE-22): resolve the path and check it stays under BASE_DIR", "Right (plus an allow-list of names)."),
           ("SSRF: block outgoing requests", "No URL is fetched."),
           ("XSS: encode the output", "Nothing is rendered."),
           ("SQL injection: use parameters", "No query is built.")],
  ans=[0], explain="os.path.commonpath can check the resolved path is inside the base directory.",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-21", topic="Q4B", name="SSRF", tags=["vulns"],
  prompt="The server fetches a user-supplied URL, and an attacker gives `http://169.254.169.254/`. What is this?",
  options=[("Server-side request forgery (CWE-918)", "Right: the server is made to reach internal addresses (cloud metadata)."),
           ("Cross-site scripting", "No script runs in a browser."),
           ("IDOR", "No object ID is involved."),
           ("Path traversal", "It is a URL, not a file path.")],
  ans=[0], explain="Fix: allow-list exact hosts/URLs, no redirects, timeouts.",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-22", topic="Q4B", name="client-side price", tags=["vulns"],
  prompt="The checkout server trusts `request[\"price\"]` sent by the browser. Which flaw is this?",
  options=[("Insecure design: client-side enforcement (CWE-602); look the price up on the server", "Right."),
           ("XSS", "Nothing is rendered."),
           ("A cryptographic failure", "No crypto is involved."),
           ("Fail open", "No error handling is involved.")],
  ans=[0], explain="Ask: what rule must always hold, even if the user behaves unexpectedly?",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-23", topic="Q4B", name="reset tokens", tags=["vulns"],
  prompt="Which are good practices for password-reset tokens?" + SA,
  options=[("Generate them with `secrets.token_urlsafe(32)`.", "Right: unpredictable."),
           ("Store only a hash of the token.", "Right: a database leak doesn't give usable tokens."),
           ("Short expiry and one-time use", "Right."),
           ("A 6-digit code from `random`, valid for 24 hours", "Wrong: guessable and predictable (CWE-640, CWE-338).")],
  ans=[0, 1, 2], explain="Weak recovery is an authentication failure.",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-24", topic="Q4B", name="fail open", tags=["vulns"],
  code="try:\n    allowed = check_permission(user)\nexcept TimeoutError:\n    allowed = True",
  prompt="What is wrong here?",
  options=[("It fails open (CWE-636): on error the action is allowed. Fail closed instead.", "Right."),
           ("Nothing: availability is more important.", "Security decisions must fail closed."),
           ("It leaks a stack trace.", "That is CWE-209; here the problem is allowing the action."),
           ("It should catch every exception and ignore it.", "Silently swallowing errors is another mistake.")],
  ans=[0], explain="Fail closed: log, return an error (e.g. 503), never perform the action.",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-25", topic="Q4B", name="pickle", tags=["vulns"],
  prompt="`pickle.loads(request.data)` on untrusted input allows what?",
  options=[("Arbitrary code execution (CWE-502)", "Right: use JSON and validate its structure."),
           ("Only a crash", "Unpickling can run code."),
           ("Only information disclosure", "Much worse: code execution."),
           ("Nothing, pickle is safe", "It is not safe for untrusted data.")],
  ans=[0], explain="A software or data integrity failure (A08).",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-26", topic="Q4B", name="debug in production", tags=["vulns"],
  prompt="`app.run(debug=True, host=\"0.0.0.0\")` in production. Which statements are correct?" + SA,
  options=[("It is a security misconfiguration (CWE-489).", "Right."),
           ("The Flask debugger can allow code execution.", "Right."),
           ("It only affects performance.", "Wrong: it is a security risk."),
           ("It is safe because 0.0.0.0 means no network access.", "Wrong: it listens on every interface.")],
  ans=[0, 1], explain="Explicit production configuration, minimal features.",
  know=["sec-injection"], src="H15-16"),

Q(id="SC4-27", topic="Q4B", name="code review method", tags=["vulns"],
  prompt="Reviewing a function for the exam ('all inputs can be controlled by an attacker'), what should you do first?",
  options=[("List every source (with its type) and every sink, then follow each flow.", "Right."),
           ("Guess the most common vulnerability.", "The commentary rewards a systematic answer."),
           ("Rewrite the function.", "First decide whether it is vulnerable."),
           ("Assume it is vulnerable.", "Some exam functions are secure, and you must say why.")],
  ans=[0], explain="Unused inputs: say they are unused. Secure verdict: explain why each candidate vulnerability can't happen.",
  know=["sec-injection"], src="H15-16; Jan 2023 commentary"),

Q(id="SC4-28", topic="Q4B", name="logging", tags=["vulns"],
  prompt="Which are logging and monitoring failures (A09)?" + SA,
  options=[("Failed logins and denied accesses are not logged.", "Right (CWE-778)."),
           ("Passwords and session tokens are written to the logs.", "Right (CWE-532)."),
           ("Security events are logged with user, action and request id.", "Wrong: that is the good practice."),
           ("Logs are protected from tampering.", "Wrong: also good practice.")],
  ans=[0, 1], explain="Log decisions, protect the logs, alert on patterns.",
  know=["sec-injection"], src="H15-16"),

# =============================== Q4 Testing, supply chain, AI, response ===============================
Q(id="SC4-29", topic="Q4C", name="SAST branch", tags=["sec-testing"],
  code="def f(x: int, s: str):\n    if x == 42:\n        cur.execute(\"SELECT * FROM t WHERE n = '\" + s + \"'\")",
  prompt="What is the likelihood that a SAST tool (modelling these source and sink) reports the injection?",
  options=[("1: SAST doesn't execute the code and treats both branches as feasible.", "Right."),
           ("1/2^64: x must equal 42", "That reasoning is for DAST with random inputs."),
           ("0: the branch is never taken", "SAST doesn't run the code."),
           ("1/42", "No.")],
  ans=[0], explain="SAST doesn't need inputs that satisfy the condition.",
  know=["sec-testing"], src="H17-18"),

Q(id="SC4-30", topic="Q4C", name="false positives", tags=["sec-testing"],
  prompt="Which statements about SAST results are correct?" + SA,
  options=[("A report on an infeasible path is a false positive.", "Right."),
           ("A missing ownership check is usually a false negative: the tool doesn't know the policy.", "Right."),
           ("No findings means the code is secure.", "Wrong: no findings ≠ secure."),
           ("A false negative is less dangerous than a false positive.", "Wrong: a false negative is a real vulnerability that goes unreported.")],
  ans=[0, 1], explain="Developers prefer zero false positives; security experts zero false negatives.",
  know=["sec-testing"], src="H17-18"),

Q(id="SC4-31", topic="Q4C", name="DAST modulo", tags=["sec-testing", "calculation"],
  code="if x % 4096 == 7:\n    vulnerable_call(s)",
  prompt="DAST sends uniformly random 32-bit integers x (and a payload in s that triggers the bug). What is the probability that one request reaches the sink?",
  options=[("`1/4096`", "Right: residues mod 4096 are uniform, and exactly one is 7."),
           ("`1/4294967296`", "That would be one exact value of x."),
           ("`1/2`", "Only one residue in 4096 passes."),
           ("`7/4096`", "Only the residue 7 passes, not 0 to 7.")],
  ans=[0], explain="P(detect) = P(reach the sink) × P(the payload triggers it). State the width and signedness.",
  know=["sec-testing"], src="H17-18; Jan 2024 Q4", check=FRAC(Fraction(2 ** 32 // 4096, 2 ** 32))),

Q(id="SC4-32", topic="Q4C", name="DAST exact value", tags=["sec-testing", "calculation"],
  code="if x == 1337:\n    vulnerable_call(s)",
  prompt="With x a uniformly random 32-bit integer, what is the probability that one request reaches the sink?",
  options=[("`1/4294967296`", "Right: one value out of 2³²."),
           ("`1/1337`", "x is drawn from 2³² values."),
           ("`1/2`", "Only one value passes."),
           ("`1`", "That is the SAST answer.")],
  ans=[0], explain="Dynamic testing finds only what it executes.",
  know=["sec-testing"], src="H17-18", check=FRAC(Fraction(1, 2 ** 32))),

Q(id="SC4-33", topic="Q4C", name="fuzzing kinds", tags=["sec-testing"],
  prompt="Which fuzzing approach mutates valid seed inputs (e.g. AFL++, Radamsa)?",
  options=[("Mutation-based", "Right: it needs good seeds."),
           ("Generation-based", "That builds inputs from a grammar or spec."),
           ("Random", "Purely random inputs, no seeds."),
           ("White-box", "That describes the feedback, not input creation.")],
  ans=[0], explain="Feedback: black-box (none), grey-box (coverage-guided, e.g. libFuzzer), white-box.",
  know=["sec-testing"], src="H17-18"),

Q(id="SC4-34", topic="Q4C", name="sanitisers", tags=["sec-testing"],
  prompt="Which sanitiser detects out-of-bounds memory accesses during fuzzing?",
  options=[("AddressSanitizer", "Right."), ("MemorySanitizer", "That detects uninitialised memory."),
           ("ThreadSanitizer", "That detects data races."), ("Bandit", "That is a SAST tool for Python.")],
  ans=[0], explain="OSS-Fuzz combines scale with sanitisers.",
  know=["sec-testing"], src="H17-18"),

Q(id="SC4-35", topic="Q4C", name="testing risks", tags=["sec-testing"],
  prompt="Which statements about the risks of security testing are correct?" + SA,
  options=[("Dynamic testing can break production or corrupt databases.", "Right."),
           ("Testing systems you don't own or have permission for can be illegal.", "Right."),
           ("Static analysis has low operational risk.", "Right: nothing is run."),
           ("DAST cannot affect a live system.", "Wrong: it sends real requests.")],
  ans=[0, 1, 2], explain="Get permission and test in safe environments.",
  know=["sec-testing"], src="H17-18"),

Q(id="SC4-36", topic="Q4C", name="SCA", tags=["supply-chain"],
  prompt="Which statements about software composition analysis (SCA) are correct?" + SA,
  options=[("It inventories direct AND transitive dependencies.", "Right."),
           ("It matches them against known vulnerabilities.", "Right."),
           ("An SBOM records the components in your software.", "Right."),
           ("A vulnerable function that is never called can be ignored with no record.", "Wrong: prefer upgrading, or document the exception and monitor.")],
  ans=[0, 1, 2], explain="A03 Software Supply Chain Failures. Example tool: pip-audit -r requirements.txt.",
  know=["sec-supply-ai-response"], src="H15-16"),

Q(id="SC4-37", topic="Q4C", name="slopsquatting", tags=["supply-chain"],
  prompt="An AI assistant suggests installing a package that doesn't exist; an attacker registers that name. What is this called?",
  options=[("Slopsquatting", "Right: verify AI-suggested dependencies (identity, source, version)."),
           ("Phishing", "Not this."), ("SSRF", "No."), ("Rainbow tables", "Those attack password hashes.")],
  ans=[0], explain="Development outputs: specify the policy, verify with independent tests, check dependencies.",
  know=["sec-supply-ai-response"], src="H19"),

Q(id="SC4-38", topic="Q4C", name="AI agents", tags=["supply-chain"],
  prompt="Which are good practices for AI coding agents and AI-enabled applications?" + SA,
  options=[("Give agents least privilege: limited files, no unrelated credentials, no production deploys.", "Right."),
           ("Treat retrieved content (issues, web pages, files) as untrusted: prompt injection.", "Right."),
           ("Enforce access restrictions outside the model.", "Right: instructions are not security controls."),
           ("Tell the model in its prompt to never leak data, and rely on that.", "Wrong: instructions are not controls.")],
  ans=[0, 1, 2], explain="Also review agent skills / MCP servers as part of the supply chain.",
  know=["sec-supply-ai-response"], src="H19"),

Q(id="SC4-39", topic="Q4C", name="CVD", tags=["response"],
  prompt="What is coordinated vulnerability disclosure?",
  options=[("Report privately to the vendor; the vendor gets a remediation window; then the details are published.", "Right."),
           ("Publish the details immediately.", "That is full disclosure."),
           ("Sell the vulnerability to a broker.", "That is the grey market."),
           ("Never tell anyone.", "No.")],
  ans=[0], explain="Disclosure happens even if the vendor fails to act. Use official channels (security@, security.txt).",
  know=["sec-supply-ai-response"], src="H20"),

Q(id="SC4-40", topic="Q4C", name="markets", tags=["response"],
  prompt="Which market are bug bounty programmes (e.g. HackerOne, Bugcrowd) part of?",
  options=[("The white market", "Right: legal and defensive."),
           ("The grey market", "That is brokers reselling zero-days, often to governments."),
           ("The black market", "That is illegal sale of exploits and stolen data."),
           ("None: bounties are not a market", "The slides classify them as the white market.")],
  ans=[0], explain="White (bounties, ZDI, government VDPs), grey (brokers), black (cybercrime).",
  know=["sec-supply-ai-response"], src="H20"),

Q(id="SC4-41", topic="Q4C", name="SDL response", tags=["response"],
  prompt="Which belong to the SDL Response phase?" + SA,
  options=[("Incident handling", "Right."), ("Deploying security patches", "Right."),
           ("Post-incident analysis", "Right."),
           ("Threat modelling the new design", "Wrong: that is the Design phase.")],
  ans=[0, 1, 2], explain="The Release phase prepares the incident response plan; Response carries it out.",
  know=["sec-supply-ai-response", "sec-sdl"], src="H20"),

Q(id="SC4-42", topic="Q4C", name="deny-list", tags=["sec-testing"],
  prompt="A filter blocks inputs containing 'prompt' and 'alert'. `-eval(\"window['pro'%2B'mpt'](8)\")-` gets through. What does this show?",
  options=[("Deny-lists miss variants; allow-lists of valid values are better practice.", "Right."),
           ("The filter works: no alert box appears.", "prompt(8) still runs."),
           ("This payload is SQL injection.", "It is an XSS probe."),
           ("Filters should block the letter p.", "That breaks normal input and still misses variants.")],
  ans=[0], explain="Jan 2024: an obfuscated prompt(8) breaking out of a JavaScript string context.",
  know=["sec-testing", "sec-injection"], src="H17-18; Jan 2024 Q4"),

# ---------------------------------------------------------------- 2026-12-29: gap topics (OWASP 2025 categories, risk treatment, design principles, Dolev-Yao rule names)
Q(id="SC4-43", topic="Q4B", name="OWASP: insecure design", tags=["vulns"],
  code="def checkout(request):\n    price = request[\"price\"]\n    charge(price)",
  prompt="The server charges whatever price the browser sends. Which OWASP Top 10:2025 category is this?",
  options=[("A06 Insecure Design", "Right: a required business rule (the server decides the price) was never designed; CWE-602, client-side enforcement."),
           ("A05 Injection", "Nothing is interpreted as a command or query."),
           ("A02 Security Misconfiguration", "No setting is wrong; the design trusts the client."),
           ("A04 Cryptographic Failures", "No cryptography is involved.")],
  ans=[0], explain="Fix: look the price up on the server from the item id. Even perfectly written code stays unsafe if the rule was never designed.",
  know=["sec-owasp"], src="H15-16 (A06)"),
Q(id="SC4-44", topic="Q4B", name="OWASP: misconfiguration", tags=["vulns"],
  code="app.run(host=\"0.0.0.0\", debug=True)",
  prompt="This line ships in the production web app. Which OWASP Top 10:2025 category is this?",
  options=[("A02 Security Misconfiguration", "Right: debug features exposed in production (CWE-489)."),
           ("A06 Insecure Design", "The design is fine; a setting is left at its development value."),
           ("A09 Security Logging & Alerting Failures", "This is about a setting, not about what gets logged."),
           ("A10 Mishandling of Exceptional Conditions", "Not about how errors are handled.")],
  ans=[0], explain="Make production safe by default: disable debug, separate development and production configuration.",
  know=["sec-owasp"], src="H15-16 (A02)"),
Q(id="SC4-45", topic="Q4B", name="OWASP: logging failures", tags=["vulns"],
  prompt="Which of these are examples of A09 Security Logging & Alerting Failures?" + SA,
  options=[("A denied attempt to export all orders is not recorded anywhere.", "Right: CWE-778, insufficient logging."),
           ("The login handler logs each user's password.", "Right: CWE-532, sensitive information in a log file."),
           ("The session cookie is sent without the Secure attribute.", "That is A02 Security Misconfiguration."),
           ("When the authorisation check times out, access is allowed.", "That is failing open: A10 Mishandling of Exceptional Conditions.")],
  ans=[0, 1], explain="Log security-relevant events, never log secrets, and turn important patterns into alerts.",
  know=["sec-owasp"], src="H15-16 (A09)"),
Q(id="SC4-46", topic="Q4B", name="failing open", tags=["vulns"],
  code="try:\n    allowed = authz.is_allowed(g.user, action)\nexcept TimeoutError:\n    allowed = True",
  prompt="What is the name for this behaviour?",
  options=[("Failing open: an A10 Mishandling of Exceptional Conditions weakness", "Right: CWE-636, not failing securely."),
           ("Defence in depth", "This removes a layer of protection rather than adding one."),
           ("Complete mediation", "Complete mediation means every access is checked; here an access is let through unchecked."),
           ("Secure by default", "Allowing access on error is the opposite of a safe default.")],
  ans=[0], explain="Fail securely: if a security decision can't be made, deny.",
  know=["sec-owasp"], src="H15-16 (A10)"),
Q(id="SC4-47", topic="Q4A", name="risk treatment", tags=["secure-design"],
  prompt="A company buys insurance to cover the cost of a data breach. Which risk treatment is this?",
  options=[("Transfer (share)", "Right: the financial consequences shift to a third party."),
           ("Accept (retain)", "Accepting means keeping the risk as it is."),
           ("Eliminate (avoid)", "Eliminating removes the activity or asset so the risk cannot occur."),
           ("Mitigate (reduce)", "Mitigating adds controls that lower likelihood or impact; insurance lowers neither.")],
  ans=[0], explain="The four treatments: accept, eliminate, mitigate, transfer.",
  know=["sec-stride"], src="H14 s24"),
Q(id="SC4-48", topic="Q4A", name="design principles", tags=["secure-design"],
  prompt="Every request to download a file is checked for authorisation, not only the first request in a session. Which secure design principle is this?",
  options=[("Complete mediation", "Right: every access to a protected object must be authorised."),
           ("Least privilege", "Least privilege is about granting only the permissions needed."),
           ("Defence in depth", "Defence in depth is about several layers of protection."),
           ("Minimise attack surface", "That is about removing unnecessary functionality and interfaces.")],
  ans=[0], explain="The five principles: least privilege, complete mediation, secure by default, defence in depth, minimise attack surface.",
  know=["sec-sdl"], src="H13 s15"),
Q(id="SC3-19", topic="Q3", name="Dolev-Yao rule names", tags=["protocols"],
  prompt="The intruder knows {|m|}k and the key k, and derives m. Which Dolev-Yao rule is that step?",
  options=[("DecSym", "Right: symmetric decryption with the shared key."),
           ("DecAsym", "DecAsym decrypts {m}k with the private key inv(k)."),
           ("OpenSig", "OpenSig reads the content of a signature {m}inv(k)."),
           ("Proj", "Proj takes one part of a pair.")],
  ans=[0], explain="Name the rule at every step of a derivation: Axiom, Composition, Proj, DecSym, DecAsym, OpenSig, Algebra.",
  know=["sec-formal"], src="Ch06 p237"),

# ---------------------------------------------------------------- 2027-01-01: exam techniques for Question 4 code.
# New programs in the style of the papers, never the papers' own, so the papers stay usable as timed mocks.
# sec/codecheck.py runs the code shown here and attacks it. Options starting Yes/No are read by claim(): keep their wording.
Q(id="SC4-49", topic="Q4B", name="verdict: cinema search", tags=["vulns"],
  code=CINEMA, prompt=REVIEW,
  options=[("Yes, SQL injection through `film`: line 3 joins it into the query", "Right: `film` is a `str`, so it can carry a quote and more SQL. Line 4 runs it."),
           ("Yes, SQL injection through `screen`: line 2 joins it into the query", "`screen` is an `int`. `str(screen)` gives only digits and maybe a minus sign."),
           ("Yes, XSS through `film`: it is shown on the page", "`film` never reaches a `return`. Line 5 returns fixed text."),
           ("No: both values are only used inside the query", "Inside the query is exactly where a `str` is dangerous.")],
  ans=[0], explain="Inputs: `screen` is a number, `film` is text. Both are joined with `+`, so the type decides. Example attack for `film`: `' OR 1=1 --`. The last line means: return \"Seat found\" if there is a row, else \"No seat\".",
  know=["sec-injection"], src="H15-16 s24",
  check=VERDICT(CINEMA, "CREATE TABLE seats(seat TEXT, screen INT, film TEXT); INSERT INTO seats VALUES ('{TEXT}', 2, 'up');", screen=2, film="up")),

Q(id="SC4-50", topic="Q4B", name="verdict: library loans", tags=["vulns"],
  code=LOANS, prompt=REVIEW,
  options=[("No: only a number reaches the query, and only a number reaches the page", "Right: `member` is an `int`, and `COUNT(*)` always gives a number."),
           ("Yes, SQL injection through `member`: line 2 uses `+`", "A `+` does not prove injection. Check the type: an `int` can't carry SQL."),
           ("Yes, SQL injection through `note`: it is a `str`", "`note` is never used, so it can't do anything. Say so in your answer."),
           ("Yes, stored XSS: line 4 returns a value from the database", "The value is a count, so it is a number, not text that someone stored.")],
  ans=[0], explain="A safe verdict still needs reasons: `note` is unused, `member` is an `int`, and the page gets fixed text plus a number. `fetchone()` gets one row, and `[0]` takes its first value.",
  know=["sec-injection"], src="H15-16 s24",
  check=VERDICT(LOANS, "CREATE TABLE loans(member INT, book TEXT); INSERT INTO loans VALUES (2, '{TEXT}');", member=2, note="hi")),

Q(id="SC4-51", topic="Q4B", name="verdict: recipe search", tags=["vulns"],
  code=RECIPES, prompt=REVIEW,
  options=[("Yes, XSS through `word`: line 4 puts it on the page as it was typed", "Right: reflected XSS. The user's own text comes straight back in the page."),
           ("Yes, SQL injection through `word`: it is a `str` in a query", "Line 2 sends it as a bound `?` parameter, so it is only data there."),
           ("Yes, stored XSS: line 5 returns database text", "Line 5 returns fixed text. Nothing from the database is shown."),
           ("No: the `?` makes `word` safe", "The `?` protects the SQL only. The page is a second danger spot.")],
  ans=[0], explain="Check every danger spot, not only the SQL. Example attack: `<script>alert(1)</script>` as the word. Fix: `html.escape(word)`. `is None` means that no row was found.",
  know=["sec-injection"], src="H15-16 s24-25",
  check=VERDICT(RECIPES, "CREATE TABLE recipes(id INT, title TEXT); INSERT INTO recipes VALUES (1, 'soup'), (2, '{TEXT}');", word="soup")),

Q(id="SC4-52", topic="Q4B", name="verdict: player profile", tags=["vulns"],
  code=PLAYER, prompt=REVIEW,
  options=[("Yes, stored XSS: line 6 puts database text on the page", "Right: a player can save a script as their `bio`, and it runs for everyone who opens the profile."),
           ("Yes, SQL injection through `pid`: it goes into the query", "`pid` is an `int`, and it is a bound `?` parameter too."),
           ("Yes, XSS through `pid`: the user controls it", "`pid` is never put on the page."),
           ("No: the only input is an `int`", "The text in the database came from a user as well.")],
  ans=[0], explain="The input is harmless, but line 6 returns raw database text. `row[0]` is the first value of the row, here the `bio`. Fix: `html.escape(row[0])`.",
  know=["sec-injection"], src="H15-16 s25",
  check=VERDICT(PLAYER, "CREATE TABLE players(id INT, bio TEXT); INSERT INTO players VALUES (2, '{TEXT}');", pid=2)),

Q(id="SC4-53", topic="Q4B", name="verdict: ticket check", tags=["vulns"],
  code=TICKET, prompt=REVIEW,
  options=[("No: the query uses `?`, and a later line overwrites `msg` with fixed text", "Right: whichever branch of the `if` runs, `msg` is fixed text when line 8 returns it."),
           ("Yes, stored XSS: line 3 puts database text in `msg`", "It does, but line 5 or line 7 replaces it before line 8 returns it."),
           ("Yes, SQL injection through `code`: it is a `str`", "It is a bound `?` parameter, so it is only data."),
           ("Yes, XSS through `code`: it is returned to the page", "`code` is never returned.")],
  ans=[0], explain="Follow the variable to the end. Line 3 is dangerous on its own, but the `if` and the `else` both give `msg` a new fixed value.",
  know=["sec-injection"], src="H15-16 s24-25",
  check=VERDICT(TICKET, "CREATE TABLE tickets(code TEXT, guest TEXT); INSERT INTO tickets VALUES ('A1', '{TEXT}');", code="A1")),

Q(id="SC4-54", topic="Q4B", name="verdict: encrypted note", tags=["vulns"],
  code=NOTE, prompt="`decrypt` turns the output of `encrypt` back into the original text. " + REVIEW,
  options=[("Yes, XSS through `note`: line 4 shows the original text again", "Right: `decrypt(box)` is the user's own text, with any script still in it."),
           ("Yes, SQL injection through `note`: it ends up in the database", "It is stored with a bound `?` parameter, so it is only data."),
           ("Yes, SQL injection through `owner`: it ends up in the database", "`owner` is an `int`, and it is a bound `?` parameter too."),
           ("No: the note is encrypted", "Encryption hides data from people without the key. It does not remove a script.")],
  ans=[0], explain="Encrypting a value does not make it safe to display. What matters is what line 4 puts on the page. Fix: `html.escape(decrypt(box))`.",
  know=["sec-injection"], src="H15-16 s25",
  check=VERDICT(NOTE, "CREATE TABLE notes(owner INT, box TEXT);", owner=2, note="milk")),

Q(id="SC4-55", topic="Q4B", name="verdict: file fingerprint", tags=["vulns"],
  code=FINGERPRINT, prompt="`.encode()` turns text into bytes, and `.hexdigest()` gives a hash as hex text. `text` comes from the user, and the returned text goes into a web page. Is this program vulnerable?",
  options=[("No: only a hex hash of `text` reaches the page", "Right: a hex hash uses only 0-9 and a-f, so it can't contain `<script>`."),
           ("Yes, XSS through `text`: it is a `str` and it is used in the output", "The page gets the hash of `text`, not `text` itself."),
           ("Yes, SQL injection through `text`: it is a `str`", "There is no SQL in this program, so there is nothing to inject into."),
           ("Yes, stored XSS: the hash is returned", "Nothing is stored here, and a hex hash is harmless on a page.")],
  ans=[0], explain="Ask what can actually come out of line 3: fixed text, then 64 characters from 0-9 and a-f. The attacker chooses the input, but can't choose those characters to be HTML.",
  know=["sec-injection"], src="H15-16 s25",
  check=VERDICT(FINGERPRINT, "", text="hello")),

Q(id="SC4-56", topic="Q4B", name="type hints", tags=["vulns"],
  code=NEWS, prompt="Python does not enforce the hint `n: int`. An attacker manages to send the text `1 OR 1=1` as `n`. What happens?",
  options=[("A TypeError on line 2, before any query runs", "Right: Python can't compare text with a number using `<`."),
           ("SQL injection: line 4 runs with `1 OR 1=1`", "The program never gets to line 4. It stops on line 2."),
           ("Python refuses the call, because `n` must be an `int`", "Type hints are not checked when the program runs."),
           ("Python turns the text into the number 1", "Python does not change text into a number by itself.")],
  ans=[0], explain="The hint alone protects nothing. Here the comparison `n < 1` happens to stop the program first. Without line 2, the text would reach the query.",
  know=["sec-injection"], src="H15-16 s24",
  check=STOPS_AT(NEWS, "CREATE TABLE news(id INT, title TEXT);", n="1 OR 1=1")),

Q(id="SC4-57", topic="Q4C", name="DAST: if n % 256", tags=["sec-testing", "calculation"],
  code=EXPORT, prompt="A dynamic tool (DAST) sends a uniformly random 32-bit whole number as `n` and an attack string as `tag`. How likely is one test to run line 3?",
  options=[("`255/256`", "Right: line 3 is skipped only when `n` is a multiple of 256, which is 1 number in 256."),
           ("`1/256`", "That is the chance of skipping line 3. A remainder of 0 counts as false."),
           ("`1`", "That is the answer for a static tool. A dynamic tool has to get inside the `if`."),
           ("`1/2`", "An `if` has two branches, but they are not equally likely here.")],
  ans=[0], explain="`n % 256` is the remainder after dividing by 256. `if` treats 0 as false and any other number as true. So 255 of the 256 possible remainders get in.",
  know=["sec-testing"], src="H17-18 s25-27",
  check=DYNAMIC(EXPORT, "n", range(-1024, 1024), tag="x")),

Q(id="SC4-58", topic="Q4C", name="SAST and DAST together", tags=["sec-testing", "calculation"],
  code=LEVELS, prompt="`level` is a uniformly random whole number from 0 to 9, and the dynamic tool sends an attack string as `who`. Both tools know that `execute` is a danger spot. How likely is each tool to find the bug in one test?",
  options=[("Static `1`, dynamic `1/5`", "Right: static assumes the `if` can be true. Dynamic gets in for 2 numbers out of 10."),
           ("Static `1/5`, dynamic `1/5`", "A static tool never runs the code, so there is no probability to calculate for it."),
           ("Static `1`, dynamic `1`", "The dynamic tool must really send a 2 or a 5 to get in."),
           ("Static `1/5`, dynamic `1`", "These are the wrong way round.")],
  ans=[0], explain="Static (SAST): both branches are assumed possible, so 1. Dynamic (DAST): inputs that get in ÷ all inputs = 2/10 = 1/5. Write the assumptions down too: random `level`, and an attack string is sent.",
  know=["sec-testing"], src="H17-18 s17-27",
  check=BOTH_TOOLS(LEVELS, "level", range(10), who="x")),

Q(id="SC4-59", topic="Q4B", name="placeholder or % operator", tags=["vulns"],
  prompt="This database library uses `%s` as its placeholder. `box` is text typed by the user. Which line is safe?",
  options=[("`cur.execute(\"SELECT msg FROM mail WHERE box = %s\", (box,))`", "Right: `box` is a second argument, after a comma, so it is sent separately from the query."),
           ("`cur.execute(\"SELECT msg FROM mail WHERE box = '%s'\" % box)`", "The `%` operator pastes `box` into the text before the database sees it."),
           ("`cur.execute(\"SELECT msg FROM mail WHERE box = '\" + box + \"'\")`", "This joins the text with `+`, so `box` becomes part of the query."),
           ("`cur.execute(f\"SELECT msg FROM mail WHERE box = '{box}'\")`", "An f-string also pastes `box` into the query text.")],
  ans=[0], explain="Look for the comma. Query text, comma, value: safe. One single piece of text built with `+`, `%` or an f-string: vulnerable.",
  know=["sec-injection"], src="H15-16 s24, s26",
  check=SAFE_LINE("CREATE TABLE mail(box TEXT, msg TEXT); INSERT INTO mail VALUES ('ann', 'hi');", "box", "ann")),

Q(id="SC4-60", topic="Q4B", name="why ? is secure", tags=["vulns"],
  code="1  stmt = \"SELECT price FROM menu WHERE dish = ?\"\n2  cur.execute(stmt, (dish,))",
  prompt="This is the fixed version of a query that used to join `dish` with `+`. Which reason explains why it is now secure?",
  options=[("The query text is fixed and the value is sent separately, so input is always data, never SQL.", "Right: this is the sentence to write in the exam."),
           ("The `?` removes quotes and other dangerous characters from `dish`.", "Nothing is removed. A quote simply stays part of the value."),
           ("The `?` checks that `dish` is a real dish before the query runs.", "No such check happens. An unknown dish just gives no rows."),
           ("The database now refuses `dish` if it looks like an attack.", "Nothing looks for attacks. The text is compared like any other value.")],
  ans=[0], explain="`(dish,)` is a group holding one value, which fills the `?`. Even `' OR 1=1 --` is then only a strange dish name that matches nothing.",
  know=["sec-injection"], src="H15-16 s24, s26"),

Q(id="SC4-61", topic="Q4B", name="XSS fix in code", tags=["vulns"],
  code="1  def hello(name: str):\n2      return \"<h1>Hi \" + name + \"</h1>\"",
  prompt="Line 2 is vulnerable to XSS. What should replace `name` on that line?",
  options=[("`html.escape(name)`", "Right: `<` becomes `&lt;`, so the browser shows the text instead of running it."),
           ("`name.replace(\"<script>\", \"\")`", "A deny-list. `<img src=x onerror=alert(1)>` still gets through."),
           ("`str(name)`", "`name` is already text, so this changes nothing."),
           ("`name.strip()`", "This only removes spaces at the two ends.")],
  ans=[0], explain="For XSS, encode the output at the place where it goes into the page. For SQL injection, the fix is a `?` parameter instead.",
  know=["sec-injection"], src="H15-16 s25-26",
  check=SAFE_HTML("name")),

Q(id="SC4-62", topic="Q4B", name="filter without $", tags=["vulns"],
  code=NICK, prompt="`re.match` checks whether the start of the text fits the pattern. Which nicknames get past this filter?" + SA,
  options=[("`bob`", "Right: small letters only, so it fits."),
           ("`bob<script>alert(1)</script>`", "Right, and that is the bug: it starts with `bob`, and nothing checks the rest."),
           ("`<script>alert(1)</script>`", "Wrong: the first character, `<`, is not in `a-z` or `0-9`."),
           ("`Bob`", "Wrong: a capital `B` is not in `a-z`.")],
  ans=[0, 1], explain="It is an allow-list, the safer kind, but the `$` is missing. `^[a-z0-9]+$` must match from start to end, so the script would be stopped. `+` in a pattern means one or more.",
  know=["sec-injection"], src="H15-16 s25",
  check=PASSES(NICK)),

Q(id="SC4-63", topic="Q4B", name="login bypass string", tags=["vulns"],
  code=LOGIN, prompt="Someone types `zoe` as the name and `' OR 1=1 --` as the password. What does the query do?",
  options=[("Every row matches: `OR 1=1` is always true, and `--` hides the last quote", "Right: `fetchone()` gets a row, so the login works without a password."),
           ("No row matches: nobody has the password `' OR 1=1 --`", "That is what a `?` parameter would do. Here the first quote ends the password early."),
           ("Only some rows match: the ones with an empty password", "`pw=''` alone would do that, but `OR 1=1` adds every other row."),
           ("The query fails: the last quote is never closed", "`--` turns the rest of the line, including that quote, into a comment.")],
  ans=[0], explain="The query ends up as `... WHERE name='zoe' AND pw='' OR 1=1 --'`. Read it in three pieces: the quote ends the text, `OR 1=1` is always true, `--` comments out the rest.",
  know=["sec-injection"], src="H15-16 s24",
  check=MATCHES(LOGIN, "CREATE TABLE staff(id INT, name TEXT, pw TEXT); INSERT INTO staff VALUES (1, 'amy', 'x'), (2, 'zoe', 'y'), (3, 'tom', '');", name="zoe", pw="' OR 1=1 --")),

Q(id="SC4-64", topic="Q4B", name="a page that answers late", tags=["vulns"],
  prompt="A search page normally answers at once. With `' UNION SELECT SLEEP(10);--` in the search box it answers 10 seconds late, every time. What does this show?",
  options=[("SQL injection: the database ran the attacker's `SLEEP(10)`", "Right: this is time-based SQL injection."),
           ("XSS: the browser ran a script that waits", "`UNION SELECT` is SQL. It runs in the database, not in the browser."),
           ("Nothing: the page showed no secret data", "The delay is the evidence. It proves that the input was run as SQL."),
           ("A working filter: the site slowed the attacker down", "The delay matches the 10 in the input, so the input caused it.")],
  ans=[0], explain="The quote ends the text, `UNION SELECT` adds a second query, `SLEEP(10)` waits 10 seconds, and `--` comments out the rest. Fix: a `?` parameter.",
  know=["sec-injection"], src="H15-16 s24"),

Q(id="SC4-65", topic="Q4B", name="range(0, n)", tags=["vulns"],
  code=GREET, prompt="Which calls return `\"nobody\"`?" + SA,
  options=[("`greet(0)`", "Right: the loop repeats 0 times, so line 4 never runs."),
           ("`greet(-3)`", "Right: a negative number also means no repeats, and no error."),
           ("`greet(1)`", "Wrong: the loop runs once, so `out` is overwritten with \"Hello\"."),
           ("`greet(5)`", "Wrong: it runs 5 times, and the first time already overwrites `out`.")],
  ans=[0, 1], explain="`for i in range(0, n):` repeats `n` times. When you trace a program, always ask whether a loop can run zero times: then the old value is still there at the `return`.",
  know=["sec-injection"], src="H15-16 s24",
  check=RETURNS(GREET, "nobody")),
]
