# Revision Quiz: rules for every session

An offline phone quiz (PWA) for four courses, used by one student on an Android phone. Built by `src/build.py` into `docs/`, published by copying `docs/` into the public `haskell-mcq-site` repo.

## Read first

**[`HANDOFF.md`](HANDOFF.md) is the handbook** (~6k tokens). Read the sections your task needs, and all of it before adding a course, a bank or a new kind of paper:

| Task | HANDOFF.md section |
|---|---|
| Sync to the student's PC (`tools/sync/`); reading his progress (`quiz-progress.md`) | the 2026-12-22 note at the top |
| The Knowledge page: keyword flowcharts (`src/kw/`) | the 2026-12-31 note at the top |
| Flashcards, card wording rules (`src/cards/`), term cards and Names decks | the 2026-12-29 and 2026-12-19 notes at the top |
| My weeks (set papers) | the 2026-12-19 (evening) note |
| What exists, the two repos | 1 |
| Repo layout, build flags | 2 |
| Writing or editing questions | 3 (Haskell), 3b (Databases; also used by later MCQ courses) |
| The app itself (`src/template.html`) | 4 |
| Checking answers and sources | 5 |
| Tests | 6 |
| Publishing | 7 |
| The student and the original "do not" list | 8 |

`README.md` is the overview for people. `SOURCES.md` (~10k tokens) lists where every fact comes from: open it only to add or check a source.

## Big files: don't read them whole

- **Question banks** (`src/chapters.py` ~26k tokens, `src/sec/topics.py`, `src/db/weekly_*.py`, `src/sd/weekly.py`, each ~15k): long lists of questions. Find one by id, e.g. `grep -n 'id="D7-02"' src/db/*.py`.
- **`src/template.html`** (~1,280 lines, the whole app): `grep -n "<!-- ====" src/template.html` lists where the four screens (home, quiz, end, settings) start; grep for a function name to jump into the JS. The storage key is `STORE_KEY`.
- **`src/build.py`**: its parts start at `# ------` lines. `grep -n "^# ---" src/build.py` lists them.

## Rules that must never break

- **Never change the `localStorage` key `com2413-ch7-quiz-v1`.** The student's progress lives under it.
- **Question and card ids are unique across all papers and never change.** Progress is keyed by id. Add new cards at the end of their source's group.
- **Answer keys, sources, the sync token and the PC's address stay out of `haskell-mcq-site`.** It is public, and must stay public for free GitHub Pages. The token stays out of this repo too.
- **`docs/` is generated.** Never edit it by hand; rebuild.
- **Never reword or reorder code inside a question,** never show an answer before the tap, and add no login or network requirement.
- **Every new fact is checked** by a machine where one can check it, and otherwise linked in `SOURCES.md` to a page you actually opened. Say which questions were only checked by reading.

## Verify before reporting

- Build: `cd src && python build.py` (add `--ghc` to re-check Haskell answers, `--java` for the ECM2414 Java checks, `--slides` to check the Knowledge keywords against the lecture PDFs). It fails on any broken question or card.
- Phone test: serve `docs/` on a free port (e.g. `python -m http.server 8777 -d docs`) and run `node tools/e2e-test.js` with `APP_URL=http://localhost:8777/`. Look at the screenshots yourself.
- **Ports already taken on this PC** (checked 2026-12-26): 8765 (Daily Goals coach), 8790 (this app's sync receiver), 8791 (weekly digest widget receiver), 8792 (Expo builds page). `tools/sync-test.js` hard-codes 8791 and 8792, so while those run it talks to the wrong servers: stop them first or change its ports, and don't trust its result otherwise.
- This PC: GHC 9.4.7 is in `C:\ghcup\bin`; Playwright is installed outside the repo (set `NODE_PATH`). `HANDOFF.md`'s `python3` is `python` here.
- Commit, push or publish only when the user asks.

## Keep the handbook current

When a session changes something an agent couldn't work out from the code (a rule, a command, a trap it paid for, a new course or paper, a moved file), update `HANDOFF.md` in the same change. Replace stale lines in place; don't append corrections below them. Routine changes the code already shows need no edit. If a new section is added, add its row to the table above.
