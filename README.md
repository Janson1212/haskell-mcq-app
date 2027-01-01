# Revision Quiz

A phone quiz for four courses. Switch between them at the top of the home screen.

**COM2413 Functional Programming (Haskell)**
- **Ch 7 types** (25 questions): inferring the most general type, and type classes.
- **Basic functions** (37 questions): what `map`, `filter`, `head`, `zip`, `(.)`, `div`, `round` and friends do.
- **Chapters** (133 questions): about 8 exam-style MCQs per lecture chapter (Ch 1-6, 8, 9, 11-18), with a topic button per chapter. 96 answers are checked with GHC on every option.

**ECM2419 Database Theory and Design**
- **Weekly** (128 questions): practice by week, from 9 to 16 questions per week. Week 1 is lectures 1–2, and so on, two lectures a week. Week 6 has no lectures, so it is skipped and week 7 starts at lecture 11. You get instant feedback, and a wrong answer opens "The knowledge you need": the slides to reread, a short summary and a link to read more.
- **Mock 1** and **Mock 2** (20 questions each): written in the 2027 Section A format, 20 MCQs × 2 marks = 40. Some questions have more than one correct answer, and the paper never says which ones. A partly right answer scores 0, as in the exam. You answer the whole paper, then get your mark and a review of every question.

**ECM2414 Software Development**
- **Weekly** (90 questions): weeks 1-5 and 7-11, with real 2023/2024 exam questions mixed in (keys worked out from the slides). Same feedback and knowledge cards as Databases.
- **Mock 1** and **Mock 2** (6 questions each): the 2027 Section A format, 4 marks per question (from the class test; not yet confirmed for the exam).

**ECM2426 Network and Computer Security**
- **Topics** (136 questions): a recall and calculation drill by exam question (Q1, Q2, Q3, and Q4 in three parts), with 17 short programs and fixes to judge, as in Question 4. The real exam is written, with no multiple choice.

**Cards** (every course, 500 flashcards: Haskell 132, Databases 171, Software Dev 106, Security 91): read the front, flip, then tap **Again** or **Got it**. Cards you miss go to the Again pile until you get them twice in a row. Each card is cut from material the app has already checked, and it shows its slide refs or the question it comes from.

**My weeks** (every course; "My chapters" for Haskell, "My topics" for Security): tick the weeks you have studied, then choose **Questions**, **Cards** or **Both**. A round uses only those weeks: 10 questions, 20 cards, or 16 shuffled together (8 + 8). Missed only works the same way. Your ticks are remembered, progress is shared with the other tabs, and the mocks are left out.

**Knowledge** (bottom bar; Databases, Software Dev and Security): a flowchart of every keyword in the module, topic by topic. Tap a keyword for what it means, its pros and cons if it has any, tags for what it relates to, and its slides. Security ends with **Exam techniques**: a method for each type of Question 4 code question, step by step. Search looks through all three modules.

Rounds of up to ten (practice), twenty (cards) or a full paper (mocks). Works offline and saves your progress on the phone.
Where every fact comes from: [SOURCES.md](SOURCES.md).

**App:** https://janson1212.github.io/haskell-mcq-site/ (served from the public repo `haskell-mcq-site`; this repo stays private)

## Put it on your home screen
- **Android (Chrome):** open the link, then tap **Install app** (or the ⋮ menu, then **Add to Home screen**).
- **Android (Samsung Internet):** tap the install icon in the address bar.
- **iPhone (Safari):** open the link, then tap **Share**, then **Add to Home Screen**.

The app used to be called "COM2413 Ch 7 Types Quiz". An icon installed before the rename can keep its old label. To get "Revision Quiz", remove the icon and install it again. Your progress is stored by the browser for this site, not in the icon. If the browser asks whether to delete the site's data too, say no.

## Layout
- `docs/`: the built app. Don't edit it by hand. To publish, copy its contents into the root of `haskell-mcq-site` and push.
- `src/bank.py`, `src/basics.py`, `src/chapters.py`: the three Haskell banks. `src/hscheck.py` checks the chapters bank with GHC.
- `src/db/`: the ECM2419 banks.
  - `weekly_a.py`: weeks 1–5.
  - `weekly_b.py`: weeks 7–11.
  - `mock.py`: both mocks.
  - `know.py`: the knowledge cards.
  - `fixtures.py`: the example tables.
  - `dbcheck.py`: the answer checker.
- `src/sd/`: the ECM2414 banks (`weekly.py`, `mock.py`, `know.py`) and `javacheck.py` (Java checks).
- `src/sec/`: the ECM2426 bank (`topics.py`, `know.py`) and `codecheck.py`, which runs and attacks the programs in the code questions.
- `src/cards/`: the four flashcard decks (`hs.py`, `db.py`, `sd.py`, `sec.py`) and `check.py`, the word check that keeps each card inside its source.
- `src/kw/`: the Knowledge page's keywords (`db.txt`, `sd.txt`, `sec.txt`) and their checks.
- In every bank the correct option is written first. The app shuffles the options.
- `src/template.html`, `src/sw.js`, `src/manifest.webmanifest`: the app shell.

## Rebuild after editing questions
```
cd src
python3 build.py         # checks both courses, re-verifies every checkable Databases answer, writes ../docs
python3 build.py --ghc   # also re-verifies every Haskell answer with GHC 9.4.7
python3 build.py --slides # also checks the Knowledge keywords against the lecture slides (needs the PDFs and PyMuPDF)
python3 build.py --java  # also runs the ECM2414 Java checks (needs javac and java)
```

`--ghc` checks every Haskell answer with GHC 9.4.7, with list-only `length`/`sum` as in the course:
- For type questions it also confirms that no wrong option is equivalent to the right one.
- For the basics paper it evaluates each expression and compares the output.

The Databases check runs on every build and needs only Python 3:
- It runs each checkable question's check on **every** option. The accepted options must equal the answer key exactly.
- It then breaks each checked question on purpose and makes sure the checker notices.
- It also refuses a build with a malformed question. Examples: a stray `*` that would be eaten as formatting, a multi-answer weekly question that doesn't say "Select all that apply", or a mock question that does.

## Test
Serve `docs/` on port 8765 (`python3 -m http.server 8765 -d docs`), then run:
```
node tools/e2e-test.js                  # the whole app on a 360x740 phone: every question, both mocks, offline, storage
node tools/screenshots.js               # screenshots of a Haskell basics question
node tools/offline-404-test.js <copy of docs/>
```
These need Playwright (`npm i playwright` and `npx playwright install chromium`).
