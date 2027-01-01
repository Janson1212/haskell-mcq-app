# Handoff: the Revision Quiz app

Written 2026-12-16. It was first written for the session that added a second course, and was updated after that course was added.
It describes what exists and what has been verified. `AGENTS.md` maps its sections to tasks: read the ones your task needs, and all of it before adding a course, a bank or a new kind of paper.

**Update, 2027-01-01: Exam techniques (Security, Question 4 code).** The last Security topic on the Knowledge page (`# exam` in `src/kw/sec.txt`) and 17 questions, SC4-49 to SC4-65.
- **Two marks in the keyword format:** `>` is a numbered step and `|` is a table row (what you see | what it means). An entry that has them is exam method, not slide text: its sheet says so, and `--slides` only looks up the slides it cites. Don't use them for ordinary keywords, or their words go unchecked.
- **`src/sec/codecheck.py` runs the program a question shows** (line numbers removed) on SQLite and attacks it. The `Yes, SQL injection through ...` / `Yes, XSS through ...` / `Yes, stored XSS` / `No` at the start of an option is parsed by `claim()`, so keep that wording. Programs need a type on every input, and can use `cur`, `html`, `hashlib`, `re`, `encrypt` and `decrypt` without importing them.
- **The programs are new on purpose.** Never put a past paper's own program in the bank: the student keeps the papers for timed mocks.
- **`li code` never wraps** (it scrolls inside its box), which cut code off in the steps while every test passed. The sheet now wraps code, and `knowledge-test.js` fails on code that is cut off.

**Update, 2027-01-01: the week-4 Security handouts arrived** (H07 hashing and signatures, H08 certificates and PKI). Nothing in the Security bank rests on missing slides any more; what was added is in `SOURCES.md`, "Week-4 handouts". **MAC has two full names** in ECM2426 (mandatory access control in Q1, message authentication code in Q2), so `ALSO` in `src/cards/clarity.py` lists second names and a card passes with either one.

**Update, 2026-12-31: the Knowledge page.** A bottom bar on home switches between **Quiz** and **Knowledge**: a flowchart of every keyword for Databases (which the student calls "data structures"), Software Dev and Security (671 keywords, 44 topics). Tapping a keyword opens a sheet with its meaning, pros, cons, "Relates to" tags, slide refs and a link.
- **Content:** `src/kw/db.txt`, `sd.txt`, `sec.txt`; the format is explained at the top of `src/kw/__init__.py`. Find one by id: `grep -n '^@ tpl' src/kw/*.txt`. Tags are made from the arrows plus the `~` lines, always both ways. Ids are not tied to any saved progress, so they may change.
- **Checks on every build:** each keyword is on its chart once, explained and related to something; arrows join neighbouring rows only and never cross; names fit their row.
- **`python build.py --slides`** (needs PyMuPDF and the PDFs in `Downloads`) checks every word of an entry against the slide pages it cites and its knowledge card. A `!` line lists paraphrases someone has read against the slide. It does **not** check arrow labels, box titles or the `*` "Picture it" lines: read those yourself (one box title claimed an order the slides don't give).
- **"Picture it" lines** (`*`) follow the student's rule of tying new ideas to things they know (Minecraft first). They are marked as not for the exam.
- **App side** (template, "Knowledge"): arrows are measured from the boxes on screen and redrawn on resize. When a child has several parents each arrow lands on its own spot: merged lines once seemed to say that deferred update needs UNDO. The page and the sheet are history entries, so close them through `back()`, never by hiding them directly. The page reads and writes no progress.
- **Test:** `tools/knowledge-test.js` opens every keyword and measures every arrow. Run it with `ONLY=db`, `sd`, `sec` and `ui` side by side (about 10 seconds). Tall element screenshots show the sticky header in the middle; that is the screenshot, not the app.

**Update, 2026-12-30: UML class diagram cards.** The exam can ask for a pattern's class diagram drawn by hand, so four ECM2414 cards (at the end of `src/cards/sd.py`) ask for one: `C(..., uml="factory" | "builder" | "decorator" | "command")`.
- **Diagrams** are specs in `src/cards/uml.py` (classes with x, y, width, stereotype, attributes, operations; edges `ext`, `real`, `assoc`, `dep`, `agg` with box sides), drawn to SVG at build time and packed as the card's `uml`. The template shows it under the back in `.fc-uml`, which scrolls sideways (with a swipe hint) when wider than the phone; colours come from the theme, so dark mode works.
- **Checks:** every class name, method and label in a diagram must be in the card's knowledge card (`card_text()` adds `uml.text()`), so the knowledge cards were extended from the slides; `uml.problems()` fails the build on text too wide for its box, overlapping boxes or an edge to a missing class; the self-test plants a class in every diagram. `SOURCES.md` "UML class diagram cards" lists the slides and the two places the diagrams differ from them (realization drawn dashed).
- **Before adding a diagram:** look at the slide itself (render it with PyMuPDF; `pdftoppm` is not installed), copy its generic diagram, and look at the card at phone size in the test's `21-uml-*.png` screenshots. Abstract Factory was left out because it could not be drawn legibly.

**Update, 2026-12-30: Back to the last card.** The student sometimes double-taps "Show answer", and the second tap lands on "Got it" (same spot). So:
- `gradeCard()` keeps a snapshot (`R.undo`) of the card's `S.q[id]` and of `S.days` before recording. **Back** (`#btn-undo`, quiz header, next to the X) puts them back, drops the answer from the round and shows that card again, already flipped, to grade again. It steps back through consecutive cards only; a question's answer stays locked, and the Full paper has no Back.
- If the mis-tap was on the last card (or the round was ended with the X), the end screen shows **Back to the last card** (`#end-undo`), which reopens the round from `LAST.r`.
- An undo counts as a change for sync (`syncChanged()`), so the next sync sends the corrected progress.
- `tools/e2e-test.js` Part E2 checks it: the progress is put back exactly, the regrade counts once, and the end-screen Back works.

**Update, 2026-12-29: term cards and Names decks.** The student can explain how things work but lacks the exam's exact names, so:
- **Term card:** `C(topic, src, front, terms=[(name, meaning), ...], ctx="Thread lifecycle state", ask="Which state is this?")` in `src/cards/`. With no `back`, the back is the names only (`bold()`; code terms stay unbolded) and a **More detail** button (`showTerms()` in the template) lists each name with its meaning. A card whose front already names the terms keeps a prose `back` and adds `terms` only for More detail and the reverse cards.
- **Names decks** (`dbn`, `sdn`, `secn`, tab "Names", `kind="cards"`): `reverse()` in `cards/check.py` makes one card per term: `**ctx.** meaning ask` on the front, the name on the back, More detail showing the whole family with this one marked (`pick`). Id `<term card id>.<k>`, so **only ever add terms at the end of a list**. Only topics with term cards get a button. My weeks takes them as a source too.
- **Checks:** the word check and clarity check cover the names, meanings and `ctx` (`card_text()`, `visible()`); term and reverse backs skip the back-length rule, but every meaning needs 5+ words; a reverse front may be 260 characters. The card checks now **list every problem** instead of stopping at the first. The self-test also plants a fact in a meaning and a fragment meaning.
- **Which names to use, in order: the official mark scheme, then the slides, then Java docs.** ECM2414's official solutions (`Downloads\25-26 Jan-ECM2414 - Solutions.pdf`, header "ECM2414-24-25 Jan"; NOT in `Downloads\software dev`) mark the SDLC as six phases with **Deployment**, and the thread lifecycle as Java's six states (New, Runnable, Blocked, Waiting, Timed Waiting, Terminated), where the slides show five phases and New/Runnable/Running/Dead/Waiting/Sleeping/Blocking. Where they differ, an "Exam answer:" term card gives the mark scheme's list and the slide card says it is the slide's. Elsewhere use the slides' names over Oracle's (lambdas: arguments, arrow, body). Image-only slides (e.g. Concurrency2 s17, SDLC s9) must be rendered and read. `SOURCES.md` "Slide audit" lists the 2026-12-30 audit. Search all of `Downloads` for a course's papers, not just its slide folder. Extend the knowledge card from the slide text when a meaning needs it; `SOURCES.md` "Term cards" lists what was added.
- Tabs: a course with 3, 5 or 6 paper tabs lays them out three across.
- `tools/e2e-test.js` Part E walks every `kind="cards"` deck, Names included, and taps More detail on every term card. On this PC the installed Playwright (1.62.1, in the Codex runtime's `node_modules`) expects Chromium build 1234 but only 1259/1260 are installed: launch with `executablePath` set to `%LOCALAPPDATA%\ms-playwright\chromium_headless_shell-1260\...\chrome-headless-shell.exe` (a small wrapper that patches `chromium.launch` works; nothing in the repo needs changing).

**Update, 2026-12-22: optional sync to the student's PC.** Off until a code is pasted in Settings; the app still needs no login or network.
- **Phone side** (`src/template.html`, "optional sync"): `record()` counts changes in `S.settings.sync.n`; `syncNow()` posts the saved progress when `n` differs from `sent`: after a round, on opening or returning to the app, and when back online. A failed send changes nothing and is tried again at the next of those moments. The code is stripped before sending. The storage key is unchanged.
- **Browser permission:** Chromium (checked on 161) blocks a public site from reaching a tailnet address until the user allows "local network access". The first Connect should bring up that question. Without it the request never leaves the browser, and the receiver logs nothing.
- **Send through my PC's page** (`syncByHand()`): on the student's phone the web page could sync but the installed app's request never left the browser. After a failed sync this button opens `<pc>/quiz/send` with the gzipped progress and the code after `#`. That page posts it to the receiver, then returns to the app with `#synced=<n>`.
- **PC side** (`tools/sync/server.py`, standard library, 127.0.0.1:8790): `tailscale serve --bg --set-path /quiz http://127.0.0.1:8790` gives it HTTPS on the tailnet only. It keeps `latest.json`, one copy per day and a copy from before any reset, per device, in `~/.revision-quiz-sync`. The token is there too. Never put the token or the PC's address in either repo: the site repo is public.
- **Connect a phone:** `python tools/sync/server.py --pair`, open `https://<pc>.ts.net/quiz` on the phone within 10 minutes, copy the code, paste it in Settings.
- **Read the progress:** open `quiz-progress.md` at the repo root. At every accepted sync, `Store.save` rewrites it with `report.progress_page()` (the `--missed` report plus when it was written). It is git-ignored and holds no token or address; a failure writing it is logged and never fails the sync. `python tools/sync/report.py` prints the same (`--missed` for the names still to clear, `--write` rewrites the file). With `QUIZ_SYNC_DIR` set (the tests), the file goes in that folder instead, never the repo. Point sessions at this file by its full path: most start in a temporary folder, where the relative `report.py` command fails. There is no restore button.
- **After changing `server.py`, restart the receiver** (`schtasks /end /tn "Revision Quiz receiver"`, then `/run`): the running one keeps the old code.
- **Tests:** `python tools/sync/test_server.py` and `node tools/sync-test.js` (starts its own servers on 8791 and 8792).
- **Port 8765 is taken** on the student's PC by the Daily Goals coach. Serve `docs/` on another port and set `APP_URL` for `tools/e2e-test.js`.

**Update, 2026-12-19 (night): flashcard clarity.** `src/cards/clarity.py` runs on every build:
- **The rules:** a front is a real question (at least 6 words), a back is a real answer (at least 8 words), and every acronym is spelled out on the same card. Acronyms come from `GLOSS`; proper names and SQL keywords are listed in `PLAIN`. An unknown capitalised term fails the build.
- **The word check:** it also accepts the words of a card's acronyms' full names (`gloss_text`). Question-framing words are allowed in `check.py`.
- **What changed:** 302 cards were reworded, and their ids are unchanged. The Security knowledge cards were rewritten in plain language, and the Software Dev and Databases ones extended.
- **Card length limits:** a front may be up to 200 characters and a back up to 420.
- **To write a new card:** run the build. It lists every unclear card and every word with no source behind it.

**Update, 2026-12-19 (evening): My weeks.** Each course has a last, full-width tab (papers `hss`, `dbs`, `sds`, `secs`, `kind="set"`).
- `SET_META` in `build.py`: a set paper owns **no questions**. It lists `sources` (the practice papers and the deck, never a mock) and `unitOf`, which maps a source topic onto a unit (Haskell: `7.1`/`7.2` → `C7`, `B.1`/`B.2` → `PB`). Its `topics` are the units. `validate_sets()` checks the sources and that every item lands in a unit; it was tested by breaking it four ways.
- Template: `setItems()` gathers the ticked units' items; for a set paper, `BANK` is that pool, so stats, Mixed and Missed only work unchanged. `setSplit()` makes a "Both" round of 16 (8 + 8, topped up from the other kind). Cards and questions mix in one round, so card handling asks `onCard()` per item (there is no `R.card` any more). The end screen breaks down by unit.
- Ticks and mix live in `S.settings.sets[course] = {units, mix}`. The storage key is unchanged.
- `tools/e2e-test.js` Part F ticks units in every course and checks each round's counts, that nothing comes from an unticked unit, the end breakdown, copy format, reload and Missed only.

**Update, 2026-12-19 (later): flashcards.** Every course now has a **Cards** tab (papers `hsf`, `dbf`, `sdf`, `secf`, `kind="cards"`, rounds of 20).
- Decks live in `src/cards/`. Each card is `C(topic, source, front, back)`, and its id is `F-<source>-<n>`. To keep progress attached to the cards, add new cards at the end of their source's group.
- `build.py` `validate_cards()` checks:
  - The word check: a card's words must all be in its source (a knowledge card, or a Haskell question / `steps-<paper>`).
  - Coverage: every knowledge card is used, and every topic has at least 3 cards.
  - Length limits: front at most 170 characters, back at most 300.
  - `self_test_cards()` plants a fact on every card and must catch all of them.
- Template:
  - `renderCard` / `flipCard` / `gradeCard` handle a card round.
  - Again / Got it are recorded like a wrong / right answer, so mastered, Missed (shown as "Again pile") and the streak all work unchanged.
  - Cards never run the timer.
- `tools/e2e-test.js` Part E walks every card of every deck:
  - The back is hidden before the flip, and the text and source line match.
  - It checks the score, the copied results and the Again pile count.
  - Part A skips the hs deck.

**Update, 2026-12-19: three more banks.**
- **Haskell Chapters paper** (`src/chapters.py`, 133 questions, Ch 1-6, 8, 9, 11-18, one topic button per chapter). Checked by `src/hscheck.py` under `--ghc`: `eval`, `type`, `fill` (every option tried in the gap), `only` (only the answer compiles), `crash`, `err`, plus a self-test that breaks every checked question. 96 checked, 37 read-checked.
- **ECM2414 Software Development** (`src/sd/`, course id `sd`): weekly paper `sdw` (84, with past-paper questions) and mocks `sdm1`/`sdm2` (6 each, **4 marks** per question: papers can now set `marks`, read by `MK()` in the template). Java checks in `src/sd/javacheck.py` run only with `--java`.
- **ECM2426 Security** (`src/sec/`, course id `sec`): one practice paper `sect` (99, topics Q1, Q2, Q3, Q4A-C), with Python checks for the numeric answers.
- `validate_mcq()` in `build.py` applies `validate_db`'s rules to any later MCQ course; knowledge-card keys are prefixed per course (`sd-`, `sec-`) and must be unique.
- Template: rich text and topic labels now apply to every non-Haskell course (`course !== "hs"`); new tone lines for the new tag families.
- `tools/e2e-test.js` now walks every question in every paper and sits all four mocks with each paper's marks. Its second-tap check dispatches the click on the option (a forced coordinate click could hit the dock and press "See results" on long questions).
- Local Windows setup used: GHC 9.4.7 via ghcup in `C:\ghcup\bin`, JDK 17, Playwright installed outside the repo (set `NODE_PATH`).

**Update, 2026-12-16: ECM2419 Database Theory and Design added.** The app is now **Revision Quiz**, with a course switch (Haskell / Databases) above the paper tabs.
- Papers, topics, results headers and method text are all data-driven (`COURSES`, `HS_META`, `DB_META` in `src/build.py`). Nothing in the template names a paper any more.
- The Databases banks live in `src/db/` and have their own format and checker (section 3b).
- The two mocks use exam mode: answer all 20, Previous/Next, "Finish paper", then a mark out of 40 and a review of every question.
- The storage key is unchanged, so Haskell progress carried over.

---

## 1. What exists today

An offline, installable phone quiz (a PWA, i.e. a web page that installs as a home-screen app), used by one student on an Android phone (Samsung Internet browser), installed as a home-screen icon.

| Paper | Bank file | Questions | Topics |
|---|---|---|---|
| **Ch 7 types** (COM2413 Functional Programming) | `src/bank.py` | 25 | `7.1` Polymorphism and inference, `7.2` Type classes and numerics |
| **Basic functions** (COM2413 Haskell Prelude) | `src/basics.py` | 37 | `B.1` Lists and functions, `B.2` Numbers and classes |
| **Weekly** (ECM2419 Databases) | `src/db/weekly_a.py`, `weekly_b.py` | 128 | `W1`–`W5`, `W7`–`W11` (two lectures a week; week 6 has none) |
| **Mock 1** / **Mock 2** (ECM2419, 20 × 2 marks) | `src/db/mock.py` | 20 + 20 | `M1`, `M2` |

**Live URL:** https://janson1212.github.io/haskell-mcq-site/

### Two repos (keep it this way)
| Repo | Visibility | Holds |
|---|---|---|
| `Janson1212/haskell-mcq-app` | **private** | Sources, answer keys, build script, tests, this file |
| `Janson1212/haskell-mcq-site` | **public** (must stay public, or GitHub Pages on a free plan stops) | Only the built app: copy of `docs/`. Pages serves `main` / root. |

The answer keys are plain text in the private repo only. In the built page, the bank is XOR+base64 encoded so answers are not readable in the page source. This is obfuscation, not security, and that is acceptable for self-study.

---

## 2. Repo layout (`haskell-mcq-app`)

```
src/bank.py               Ch 7 bank (correct option FIRST; the app shuffles)
src/basics.py             Basics bank (same format + ref + check)
src/kw/                   The Knowledge page: one keyword file per module, its checks and packing, and the --slides check
src/template.html         The whole app: HTML + CSS + JS in one file, with placeholders
src/sw.js                 Service worker (offline cache)
src/manifest.webmanifest  PWA manifest (name and short_name "Revision Quiz")
src/build.py              Validates all banks, machine-checks Databases answers, GHC-verifies Haskell (--ghc), encodes, writes docs/
src/db/weekly_a.py        ECM2419 weeks 1-5 (D1-..D5-), also exports Q() and strip()
src/db/weekly_b.py        ECM2419 weeks 7-11 (D7-..D11-)
src/db/mock.py            MOCK1 (M1-01..20) and MOCK2 (M2-01..20)
src/db/know.py            KNOW: the "knowledge you need" cards (title, body, slide refs, one opened URL)
src/db/fixtures.py        Example tables: RA relations, SQL schemas (SHOP, HOTEL_SQL, ...)
src/sec/codecheck.py      Runs and attacks the programs in the Security code questions (SC4-49 on)
src/db/dbcheck.py         The checker: SQL on SQLite, RA evaluator, FDs/keys/normal forms, schedules, locking, recovery, BLP, parity
docs/                     Built app (generated, never edit by hand), plus the icons
tools/e2e-test.js         Playwright phone test (360x740) of the whole app
tools/knowledge-test.js   Phone test of the Knowledge page (every keyword, arrow and tag)
tools/screenshots.js      Screenshots of a basics question and its feedback
tools/offline-404-test.js Checks the installed app survives the site returning 404
tools/icons.js            Renders the app icons (PNG) from inline SVG
SOURCES.md                Official sources for every fact in both papers
README.md                 Install and rebuild instructions
```

Build: `cd src && python3 build.py --ghc` (needs GHC; `apt-get install -y ghc` works in the cloud container and gives GHC 9.4.7).
`--ghc` runs `ghc_check()` (Ch 7) and `basics_check()` (basics). Without `--ghc`, the build only validates structure and builds.

---

## 3. Question data format

Python dicts in a list. Build them from the course material exactly; never reword or reorder code (indentation can be meaningful).

```python
dict(id="B05",              # globally unique across ALL papers (progress storage is keyed by id)
     name="head",           # short name, shown in results and "Copy results"
     topic="B.1",           # one of the paper's two topic keys
     tags=["list-basics"],  # error families; drive the end-screen breakdown and the tone lines
     code="head [7, 8, 9]", # shown verbatim in a monospace box that scrolls sideways
     prompt="What does this evaluate to?",   # optional for ch7 (defaults to "most general type of `name`")
     kind="text",           # optional: options are prose with `inline code` (default: monospace, no wrapping)
     options=[
       ("7", None),         # correct option FIRST, why = None
       ("[7]", "one-line why, shown only after answering"),
       ... 5 options in total, exactly one correct, every wrong one has a why
     ],
     explain="2-4 lines shown after answering; `backticks` render as code",
     ref="`head :: [a] -> a`: one-line reference card (signature gets its own line)",  # optional
     note="small grey footnote",   # optional (used for the GHC Foldable note on Ch 7)
     check=("eval", "head [7, 8, 9]"))   # how build.py verifies it (basics only)
```

`check` kinds (in `src/basics.py` header): `eval`, `eval` with an expected value, `type`, `crash`, `typeerror`, `ghci`. These are Haskell/GHC specific.

Formatting rules learned the hard way:
- Inside `prompt`, `explain`, `why`, `ref` and text options, backticks mark code. **Never nest backticks.** A quoted operator such as `` `elem` `` inside code breaks the renderer. Reword instead.
- Mono options never wrap (from the original brief: "never wrap mid-type"). Long ones scroll inside their own box with an edge fade.

### 3b. Databases question format (`src/db/`)

```python
Q(id="D7-02", topic="W7", name="IS NULL", tags=["sql-query"],
  code=SHOP_CUSTOMERS,                   # optional, shown verbatim
  prompt="Which query lists ...?",       # weekly multi-answer prompts MUST contain "Select all that apply"; mock prompts must NOT
  options=[("`SELECT ...`", "why it is right"),   # 4 options, correct one(s) written first; EVERY option has a why
           ("`SELECT ... = NULL`", "why it is wrong"), ...],
  ans=[0],                               # indices of ALL correct options (several allowed; never all four)
  explain="...", know=["sql-where"], src="L11 s16",   # card keys and slide refs
  check=SQL(SHOP, [("Berglunds snabbkop",), ...]))    # optional machine check, run on every option
```
Text formatting rules:
- Backticks mark code.
- `_{x}` inside code becomes a subscript.
- `**bold**` and `*italic*` work.
- A literal asterisk in prose must be written `\\*` in the Python source (it shows as `1:*`). The build rejects a stray `*`.
- `name` and `code` are shown as typed, so no escapes go there.

Build steps:
1. `validate_db()` checks the structure.
2. `run_checks()` runs each check on every option. The accepted set must equal `ans`.
3. `self_test()` breaks every checked question on purpose and must catch all of them.

Questions with no `check` are listed in SOURCES.md as read-checked.

---

## 4. How the app works (`src/template.html`)

- **Screens:** home (paper switch, stats, mode buttons), question, end, settings sheet.
- **Progress bars on home (2026-12-31):** every bar has two fills on one track: `.s` seen (bright blue, `--pb-seen`) and `.m` mastered or known (dark green, `--pb-mast`), drawn on top. Keep the two in different colour families: dark blue on light blue was too hard to tell apart on the phone, and the test needs 60+ degrees of hue between them. Top to bottom: `#ov` all courses, a mini bar inside each course tab, then `#pb` for the chosen paper, directly under the paper tabs and above the title. It must stay above `#set-box`: the My-weeks picker is up to 1,100 px tall and used to push the old bar off the screen. A course's total (`courseIds()`) is every question and card of its papers except My weeks, mocks included. On a mock, `#pb` shows the best score as a single green fill. The swatch class is `.pbsw`, because `.sw` is the Settings switch. `tools/progress-test.js` checks positions, widths and colours.
- **Modes:** Mixed (weighted: unseen, recently missed, and the `WEAK` set come first), Topic 1, Topic 2, Missed only.
  - A question leaves the missed list after **2 correct in a row**.
  - Rounds have 10 questions.
- **After one tap:**
  - The answer locks.
  - Right and wrong are shown with ✓/✗ icons and labels, never colour alone.
  - The feedback card shows the correct answer, "Working", the reference card, a why for every other option, and a collapsible method section.
- **End screen:** score, missed list, breakdown by tag, "Retry the ones I missed", and "Copy results" (plain text for pasting into Claude).
- **Storage:**
  - `localStorage` key `com2413-ch7-quiz-v1`. If storage is blocked, the app runs from memory and shows a notice once.
  - Progress lives in `S.q[id]`; settings in `S.settings` (`tone`, `timer`, `theme`, `paper`).
- **Settings:** Lady Claude's remarks on/off (default on), 90-second timer (default off), theme Auto/Light/Dark, reset progress.
- **Offline:**
  - `sw.js` is network-first for the page and only caches a 200 response. This is a fixed bug: a 404 used to overwrite the offline copy.
  - The cache name includes the build version, which is a hash of the payload, `template.html` and `sw.js`.
- **Tone lines** (`TONE` in the template): one short line in the voice of "Lady Claude", a proud, dry-witted young lady scholar. Spoken only, never mocking, can be switched off. Wrong-answer lines are picked by tag; untagged families fall back to `_`.

### Where the two papers were hard-coded (historical: this was generalised when ECM2419 was added)

To add a course now:
1. Add a `COURSES` entry and a `*_META` dict in `build.py`.
2. Write a packer like `pack_db()`, which sets each question's `kind` and the correct-option flags.
3. Make sure ids are globally unique.

The template renders the tabs, topics and stats from the payload.
| Place | What is hard-coded |
|---|---|
| `build.py` `validate()` | allowed topics `("7.1", "7.2", "B.1", "B.2")`; `len(BANK) == 25`; basics needs `prompt`/`ref`/`check` when the id starts with `B` |
| `build.py` `build()` | `for pid, bank in (("ch7", BANK), ("basics", BASICS))` |
| template HTML | two paper tabs `#p-ch7`, `#p-basics`; exactly two topic buttons `#m-t1`, `#m-t2` |
| template JS `CFG` | per-paper kicker, title, blurb, 2 topics `[key, button title, button subtitle, chip label]`, results header, method title |
| template JS `METHODS` | the collapsible "how to read it" steps per paper |
| template JS `WEAK` | Ch 7 ids shown more often in Mixed |
| template JS | `renderHome` loops `["ch7","basics"]`; `#p-…` click handlers; the version line counts `QS.ch7` and `QS.basics` |
| `tools/e2e-test.js` | (now decodes the payload and checks every question in every paper) |

**Suggested design for the new course** (confirm with the user first):
- Course first, then paper: a course picker (e.g. "COM2413 Haskell", "<new course>") above the existing paper tabs. Or simply three or more paper tabs if the user prefers. Two tabs fit at 360 px; three will need shorter labels or a dropdown.
- Topic buttons rendered from `CFG[paper].topics`, so any count works. Keep tap targets of 48 px or more.
- Keep progress per paper. Prefix ids per course (e.g. `C2-…`) so ids never collide.
- Do **not** change the `localStorage` key, or the student loses their current progress.
- "Copy results" header per paper, in this format:
  ```
  <Course> <paper> quiz, YYYY-MM-DD
  Score: 7/10
  Missed:
  - name (topic, tag1, tag2)
  By tag:
  - tag: right/total
  ```
- Consider renaming the manifest `name`/`short_name` to something course-neutral. An installed icon's label may not refresh on Samsung Internet, so tell the user.

---

## 5. The verification standard (the user insists on this)

The user asked, twice, that **every question and answer be double-checked before adding**, and that **every piece of knowledge be linked to an online source**. What was done for the Haskell papers:

1. **Machine check, where a machine can check:**
   - GHC verifies every marked answer.
   - For type questions, the marked type must be exactly as general as GHC's inferred type, and **no wrong option may also be correct**.
   - The checker itself was tested by feeding it deliberately broken questions. It must reject them, or its green result means nothing.
2. **Check the explanations too:** every side claim inside the wrong-answer whys ("that is `init`", "that is `scanl1 (+)`") was evaluated separately. All 34 passed.
3. **Official sources:** each fact was cross-checked against the official docs for the exact version used, and the links (with anchors) were opened and confirmed before citing (`SOURCES.md`). This caught one overclaim (B36 said `sort` "compares with `<`") and it was reworded.
4. **Reread everything** after it is finished.

Things that went wrong earlier and were caught by checking:
- Q02 had a misleading why.
- Real GHC shows `Foldable` types for `length`/`sum`, so four Ch 7 questions got a note.
- A layout bug let long types widen the whole page on a phone. Always check `innerWidth` stays 360, not just `scrollWidth <= innerWidth`.

**For a new course:** find the equivalent machine check (run the code, a calculator, a SQL engine, a test suite, etc.). If none exists, verify against the course's own material and official references, link every fact in `SOURCES.md`, and say plainly which questions could only be checked by reading. Never invent sources. Only cite pages you actually opened. If the user's course notes are the source, ask for them.

---

## 6. Testing

Playwright and Chromium are preinstalled in the cloud container (`require('playwright')`). Serve `docs/` locally, then run the tests:

```
cd docs && python3 -m http.server 8765 &     # stop it afterwards
SHOTS=/some/dir node ../tools/e2e-test.js
SHOTS=/some/dir node ../tools/progress-test.js   # home progress bars, with seeded progress, light and dark
OUT=/some/dir  node ../tools/screenshots.js
node ../tools/offline-404-test.js /copy/of/docs
```

What `e2e-test.js` checks, at 360x740 touch. It now covers all five papers:
- It decodes the payload from `docs/index.html` and answers every Databases question right, wrong or partly right against the key.
- It checks that "The knowledge you need" opens only on a wrong answer, with its slide refs and link.
- It sits both mocks with a planned mix of answers and checks the mark out of 40, the review, Previous keeping your choice, and the best score on home.

The original checks still run:
- No horizontal page scroll, and no element sticking out past 360 px.
- Every visible button at least 44 px (the brief asks for 48; mode and option buttons are 56 or more).
- No answer hints in the DOM before tapping.
- Options lock after one tap, there is exactly one correct mark, and 4 whys show.
- Every question appears at least once.
- Copy-results format, progress surviving a reload, Missed mode, the back button, settings and dark theme, the timer, the service worker plus loading offline, and storage-blocked mode not crashing.
- No console errors.

Update its question count and paper-tab selectors when you add a paper. Look at the screenshots yourself before calling the work done.

---

## 7. Deploying

1. `cd src && python3 build.py --ghc`, then run the tests.
   (Without GHC, `python3 build.py` still runs every Databases check.)
2. Commit and push `haskell-mcq-app` (private).
3. Copy `docs/*` into the root of the `haskell-mcq-site` clone, then commit and push. Pages redeploys in about a minute.
4. The student opens the app once with signal to get the update (if it doesn't show, close and reopen).

GitHub access in a cloud session:
- Attach both repos with `add_repo` (access `push`). They are empty-history-safe and `main` is the branch.
- The session **cannot** call the GitHub Pages API (the proxy blocks it), so the user toggles Pages settings by hand.
- The proxy also signs API requests as the user, so an unauthenticated-looking check of repo visibility returned 200 for a **private** repo. Do not use that to decide visibility; ask the user.

---

## 8. About the student

- Works on an **Android phone** in short sessions, often one-handed. Uses **Samsung Internet**: its circle-with-down-arrow button in the address bar is "install app".
- Wants it reachable from one home-screen icon. They rejected the Claude-artifact route because of the extra taps.
- Their Haskell weak spots (from the original brief): list nesting depth, curried vs tupled arguments, and brackets around function arguments.
- They like seeing proof: screenshots, check results, and sources.
- The original brief's "do not" list still applies:
  - No timer pressure by default.
  - No login or network requirement.
  - Never show the answer before tapping.
  - Never reword or reorder code.
  - No stickers or images inside the app.

---

## 9. Suggested first steps for the new session

1. Clone both repos and read `src/template.html`, `src/build.py` and one bank file.
2. Get the new course's questions or material from the user. Agree on the course and paper names, topic split, ids prefix, tags, and how answers will be verified.
3. Generalize the hard-coded spots in section 4 (data-driven papers and topics). Keep existing progress working.
4. Add the bank with a verification path, write `SOURCES.md` entries, rebuild, and test at 360 px.
5. Publish to both repos and tell the user exactly what was checked and how.
