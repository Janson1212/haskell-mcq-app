# Sources

Where the knowledge in both papers comes from. Every link below was opened on 2026-12-16,
the anchor was confirmed to exist, and the cited text was checked against what the quiz says.

Two official references:
- **Hackage `base-4.17.2.0` docs.** This is the exact library version bundled with GHC 9.4.7, the compiler every answer was checked with.
- **The Haskell 2010 Language Report.** This is the official language definition.

On top of the reading, every answer was run through GHC 9.4.7 (`python3 src/build.py --ghc`).
For the type questions, the checker confirms that the marked option is exactly as general as GHC's inferred type, and that no wrong option is.

`P` = https://hackage.haskell.org/package/base-4.17.2.0/docs/Prelude.html
`L` = https://hackage.haskell.org/package/base-4.17.2.0/docs/Data-List.html
`R` = https://www.haskell.org/onlinereport/haskell2010/

## Functions (Basics paper and Ch 7 explanations)

| Function | Link | What it confirms |
|---|---|---|
| `map` | P#v:map | `(a -> b) -> [a] -> [b]`; applies f to each element; `map (+1) [1, 2, 3]` is `[2,3,4]` |
| `filter` | P#v:filter | `(a -> Bool) -> [a] -> [a]`; keeps the elements that satisfy the predicate |
| `head` | P#v:head | first element of a non-empty list; `head []` throws `Prelude.head: empty list` |
| `tail` | P#v:tail | the elements after the head; partial on `[]` |
| `(++)` | P#v:-43--43- | `[a] -> [a] -> [a]`; appends two lists |
| `length` | P#v:length | `Foldable t => t a -> Int`; on lists this is `[a] -> Int` (the "GHC note" in the app) |
| `(.)` | P#v:. | `(b -> c) -> (a -> b) -> a -> c`; function composition |
| `concat` | P#v:concat | `Foldable t => t [a] -> [a]`; joins a list of lists |
| `zip` | P#v:zip | `[a] -> [b] -> [(a, b)]`; extra elements of the longer list are discarded |
| `unzip` | P#v:unzip | `[(a, b)] -> ([a], [b])`; `unzip [(1,'a'),(2,'b')]` is `([1,2],"ab")` |
| `fst`, `snd` | P#v:fst, P#v:snd | first and second component of a pair |
| `lookup` | P#v:lookup | `Eq a => a -> [(a, b)] -> Maybe b`; gives `Just` the value or `Nothing` |
| `sum` | P#v:sum | sums a structure; `sum []` is `0` |
| `max` | P#v:max | method of `Ord`: `a -> a -> a` |
| `elem` | P#v:elem | `Eq a => a -> t a -> Bool`; often written infix |
| `(==)`, `(/=)` | P#v:-61--61-, P#v:-47--61- | methods of `Eq` |
| `div`, `mod` | P#v:div, P#v:mod | methods of `Integral`; `div` truncates toward negative infinity |
| `(/)` | P#v:-47- | method of `Fractional`: fractional division |
| `fromIntegral` | P#v:fromIntegral | `(Integral a, Num b) => a -> b`; converts from integral types |
| `round` | P#v:round | nearest integer; **the even integer if x is exactly halfway** (so `round 2.5` is `2`) |
| `floor` | P#v:floor | the greatest integer not greater than x |
| `otherwise` | P#v:otherwise | "defined as the value `True`", used to make guards readable |
| `nub` | L#v:nub | `Eq a => [a] -> [a]`; keeps only the first occurrence of each element |
| `sort` | L#v:sort | `Ord a => [a] -> [a]`; arranges elements from lowest to highest |

## Type classes

| Class | Link | What it confirms |
|---|---|---|
| `Eq` | P#t:Eq, R haskellch6.html#x13-1280006.3.1 | equality `==` and inequality `/=` |
| `Ord` | P#t:Ord, R haskellch6.html#x13-1290006.3.2 | `class (Eq a) => Ord a`, i.e. `Ord` builds on `Eq`; gives `<` `<=` `>=` `>` `max` `min` |
| `Num` | P#t:Num | `+`, `*` and friends |
| `Fractional` | P#t:Fractional | "fractional numbers, supporting real division" |
| `Integral` | P#t:Integral | "integral numbers, supporting integer division" |
| `RealFrac` | P#t:RealFrac | where `round`, `floor`, `ceiling` and `truncate` live |
| Numeric literals | R haskellch6.html#x13-1360006.4.1 | an integer literal means `fromInteger` applied to it, so literals bring `Num` |
| `div` rounding | R haskellch6.html#x13-1370006.4.2 | integer division truncated toward negative infinity |
| `round` halves | R haskellch6.html#x13-1410006.4.6 | "the even integer if x is equidistant between two integers" |

## Language rules (both papers)

| Topic | Link |
|---|---|
| Curried application, `f x y` vs `f (x, y)` | R haskellch3.html#x8-260003.3 |
| Sections such as `(+1)`, `(*2)`, `(/= 2)` | R haskellch3.html#x8-300003.5 |
| Lists and `:` | R haskellch3.html#x8-340003.7 |
| Tuples (a comma makes a pair) | R haskellch3.html#x8-360003.8 |
| List comprehensions: generators run "nested, depth-first", so the last one varies fastest | R haskellch3.html#x8-420003.11 |
| Pattern matching, including `(x:xs)` and tuple patterns | R haskellch3.html#x8-600003.17.2 |
| Contexts like `Eq a =>` (constraints, not arguments) | R haskellch4.html#x10-660004.1.3 |
| **Most general type**: "the most general type ... is called its principal type" | R haskellch4.html#x10-670004.1.4 |
| Function bindings and guards | R haskellch4.html#x10-830004.4.3 |
| Type classes and overloading | R haskellch4.html#x10-750004.3 |
