# COM2413 Ch 7 Types Quiz

A phone quiz for Haskell Chapter 7: inferring the most general type, and type classes.
25 questions, five options each, rounds of ten. Works offline and saves your progress on the phone.

**App:** https://janson1212.github.io/haskell-mcq-site/ (served from the public repo `haskell-mcq-site`; this repo stays private)

## Put it on your home screen
- **Android (Chrome):** open the link, then tap **Install app** (or the ⋮ menu, then **Add to Home screen**).
- **iPhone (Safari):** open the link, then tap **Share**, then **Add to Home Screen**.

## Layout
- `docs/`: the built app. Don't edit it by hand. To publish, copy its contents into the root of `haskell-mcq-site` and push.
- `src/bank.py`: the question bank. The correct option is listed first; the app shuffles the options.
- `src/template.html`, `src/sw.js`, `src/manifest.webmanifest`: the app shell.

## Rebuild after editing questions
```
cd src
python3 build.py --ghc   # checks the bank, re-verifies every answer with GHC, writes ../docs
```
Every code answer was checked with GHC 9.4.7 (using list-only `length`/`sum`, as in the course).
