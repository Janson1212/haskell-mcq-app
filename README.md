# COM2413 Ch 7 Types Quiz

A phone quiz for COM2413 Haskell, with two papers:
- **Ch 7 types** (25 questions): inferring the most general type, and type classes.
- **Basic functions** (37 questions): what `map`, `filter`, `head`, `zip`, `(.)`, `div`, `round` and friends do.

Five options each, rounds of ten. Works offline and saves your progress on the phone.
Where every fact comes from: [SOURCES.md](SOURCES.md).

**App:** https://janson1212.github.io/haskell-mcq-site/ (served from the public repo `haskell-mcq-site`; this repo stays private)

## Put it on your home screen
- **Android (Chrome):** open the link, then tap **Install app** (or the ⋮ menu, then **Add to Home screen**).
- **iPhone (Safari):** open the link, then tap **Share**, then **Add to Home Screen**.

## Layout
- `docs/`: the built app. Don't edit it by hand. To publish, copy its contents into the root of `haskell-mcq-site` and push.
- `src/bank.py`, `src/basics.py`: the two question banks. The correct option is listed first; the app shuffles the options.
- `src/template.html`, `src/sw.js`, `src/manifest.webmanifest`: the app shell.

## Rebuild after editing questions
```
cd src
python3 build.py --ghc   # checks the bank, re-verifies every answer with GHC, writes ../docs
```
`--ghc` checks every answer with GHC 9.4.7 (list-only `length`/`sum`, as in the course). For type questions it also confirms
that no wrong option is equivalent to the right one. For the basics paper it evaluates each expression and compares the output.
