"""'The knowledge you need' cards for ECM2426 Network and Computer Security.

src = 2026 handout (H01 ... H20, Ch05/Ch06 = the protocol chapters) or past paper.
The week-4 hashing / signatures / PKI slides are missing from the slide folder, so those
cards follow the past papers and standard definitions (say so if your notes differ).
url = one public page that says the same thing (every link opened on 2026-12-19).
"""
W = "https://en.wikipedia.org/wiki/"
OW = "https://owasp.org/Top10/2025/"

SEC_KNOW = {
"sec-cia": dict(title="CIA and authentication",
  body="**Confidentiality**: no disclosure to unauthorised parties. **Integrity**: no unauthorised modification (or it is detected). **Availability**: accessible to authorised parties when needed. Controls for one can hurt another (a lockout protects C but lets anyone lock accounts: an attack on A). **Identification** associates an identity; **authentication** verifies it; **authorisation** grants or denies a right. Factors: something you know, have, are (plus context); two-factor means two DIFFERENT categories.",
  src="H01; H03 part 1", url=W + "Information_security"),
"sec-ac": dict(title="Access control: matrix, DAC, RBAC",
  body="Protection state (S, O, M) with M ⊆ S × O × P. **DAC**: the owner decides (Unix chmod: `-rwxr-x---` = owner rwx, group r-x, others none). **RBAC**: UA ⊆ USERS × ROLES, PA ⊆ ROLES × PERMISSIONS, AC = PA ∘ UA. **Hierarchical RBAC** adds RH ⊆ ROLES × ROLES (senior, junior), applied once, so list it reflexively and transitively closed: AC = PA ∘ RH ∘ UA.",
  src="H03 part 2", url=W + "Role-based_access_control"),
"sec-blp": dict(title="MAC and Bell-LaPadula",
  body="A label (level, compartments) **dominates** another if its level is ≥ and its compartment set is a superset. **No read up**: a subject reads only objects it dominates. **No write down**: a subject writes only to objects that dominate it, so a Trojan horse can't copy secrets into public files. MAC is system-wide; subjects can't pass on rights. Downward flow needs trusted subjects.",
  src="H03 part 2", url=W + "Bell%E2%80%93LaPadula_model"),
"sec-classical": dict(title="Classical ciphers and the one-time pad",
  body="A mono-alphabetic substitution has 26! keys but falls to frequency analysis. Vigenère: c = p + k mod 26, so known plaintext gives k = c − p. A transposition keeps letter frequencies. The **one-time pad** c = m ⊕ k is perfectly secure only with a truly random key as long as the message, used once. Reusing the key gives c1 ⊕ c2 = m1 ⊕ m2. The OTP gives no integrity: flipping a ciphertext bit flips the same plaintext bit.",
  src="H04", url=W + "One-time_pad"),
"sec-block": dict(title="Feistel, DES, AES and modes",
  body="Feistel round: L' = R, R' = L ⊕ F(R, K); decryption is the same structure with the keys reversed, even if F is not invertible. **DES**: 64-bit block, 56-bit key, 16 Feistel rounds (too short now). **AES**: 128-bit block, 128/192/256-bit keys, a substitution-permutation network (not Feistel). **ECB** leaks patterns (equal blocks → equal ciphertext); **CBC** chains with a random IV; neither gives integrity; **GCM** is authenticated encryption. n users need n(n−1)/2 symmetric keys.",
  src="H05", url=W + "Feistel_cipher"),
"sec-rsa": dict(title="RSA",
  body="n = pq, φ = (p−1)(q−1), e with gcd(e, φ) = 1, d = e⁻¹ mod φ. Public key (n, e), private d. **Encrypt for Bob with Bob's public key**: c = m^e mod n; Bob decrypts m = c^d mod n. **Sign with your own private key**: s = m^d mod n; anyone checks s^e mod n = m. Textbook RSA is multiplicatively homomorphic: E(m1)·E(m2) = E(m1·m2).",
  src="H06", url=W + "RSA_cryptosystem"),
"sec-hash-pki": dict(title="Hashes, signatures, certificates",
  body="**Preimage resistance**: given y, can't find x with h(x) = y. **Second-preimage**: given x, can't find another x' with the same hash. **Collision resistance**: can't find any pair with equal hashes. Store passwords salted and slowly hashed (Argon2id, bcrypt). A **certificate** is a CA's signature binding a public key to an identity (domain name). The HTTPS padlock tells the client the key belongs to whoever controls the domain; it says nothing about the site being honest, and nothing to the server about the client. Signatures give integrity, authenticity and non-repudiation, not confidentiality.",
  src="Jan 2023/2024 papers (week-4 slides missing)", url=W + "Cryptographic_hash_function"),
"sec-protocols": dict(title="Protocol design and attacks",
  body="The intruder sees and controls every message, may be a legitimate user, and knows old session keys. Lessons: encrypt keys for their recipients, **bind names** inside the encryption, use **nonces** for freshness, confirm the key. Attacks: **man-in-the-middle** (Lowe on NSPK; unauthenticated Diffie-Hellman), **replay** (old messages), **reflection** (back to the sender), **binding** (a message used in the wrong context), **type flaw** (a field read as a different type). Lowe's fix: B → A: {NA, NB, B}pk(A).",
  src="Ch05", url=W + "Needham%E2%80%93Schroeder_protocol"),
"sec-formal": dict(title="AnB, Dolev-Yao and OFMC",
  body="AnB goals: `A *->* B: M` secure, `A *-> B: M` authentic, `A ->* B: M` confidential. Knowledge must be minimal, or false attacks appear. Dolev-Yao rules: Axiom, Composition, Proj, DecSym ({|m|}k with k), DecAsym ({m}k with inv(k)), OpenSig (anyone reads signed content), Algebra. OFMC is a **semi-decision procedure**: an attack it finds is real (in the model); finding none is not a proof. Verifying protocols is undecidable in general (Rice).",
  src="Ch06", url=W + "Dolev%E2%80%93Yao_model"),
"sec-sdl": dict(title="Software security, SDL and secure design",
  body="A **weakness** is a class of mistake (CWE, e.g. CWE-89); a **vulnerability** is a specific exploitable instance (CVE); **CVSS** scores its severity. Microsoft SDL: training, requirements, design, implementation, verification, release, response. Shift left: earlier is cheaper. Principles: **least privilege**, **complete mediation** (check every access), **secure by default**, **defence in depth**, **minimise attack surface**.",
  src="H13", url="https://cwe.mitre.org/about/index.html"),
"sec-stride": dict(title="Threat modelling and STRIDE",
  body="Threat modelling outputs a list of threats and mitigations. Trust boundaries are where privilege changes. **STRIDE**: Spoofing (authentication), Tampering (integrity), Repudiation (non-repudiation), Information disclosure (confidentiality), Denial of service (availability), Elevation of privilege (authorisation). Risk = likelihood × impact. Treatments: accept, eliminate, mitigate, transfer.",
  src="H14", url=W + "STRIDE_model"),
"sec-injection": dict(title="Injection and access-control flaws",
  body="**Injection**: untrusted data interpreted as code or query. SQLi (CWE-89) fix: parameterised queries. XSS (CWE-79): reflected or stored; fix: context-aware output encoding. Command injection: avoid shells and eval. **Broken access control**: authorise the specific action on the specific resource on the server, deny by default. CWE-862 missing authorisation; CWE-639 IDOR (random IDs don't fix it); CWE-22 path traversal; CWE-918 SSRF.",
  src="H15-16", url=OW + "A05_2025-Injection/"),
"sec-testing": dict(title="SAST, DAST and fuzzing",
  body="**SAST** analyses code without running it; it treats both branches of an if as feasible (so a flow inside `if x == 42` is found) but gives **false positives** on infeasible paths and **false negatives** on business-logic flaws. **DAST** tests the running application through its interfaces: it finds only what it executes, so with random inputs P(detect) = P(reach the sink) × P(trigger it). **Fuzzing**: random, mutation-based or generation-based inputs; black-, grey- (coverage-guided) or white-box feedback. No findings ≠ secure.",
  src="H17-18", url=W + "Fuzzing"),
"sec-supply-ai-response": dict(title="Supply chain, AI and disclosure",
  body="**SCA** inventories direct and transitive dependencies and matches them against known vulnerabilities; keep an **SBOM**. With AI: specify the security policy, test it independently, verify suggested packages (hallucinated names get registered by attackers), apply least privilege to agents, treat retrieved content as untrusted (prompt injection); instructions are not security controls. **Coordinated disclosure**: report privately, give the vendor a remediation window, then publish. Markets: white (bug bounties), grey (brokers), black (criminal).",
  src="H19-20", url=W + "Coordinated_vulnerability_disclosure"),
}
