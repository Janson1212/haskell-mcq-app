# COM2413 Chapter 7 question bank.
# Code is copied verbatim from the brief. Each option list has the correct answer
# FIRST here; the app shuffles on every showing and never relies on position.
# All 23 code questions were checked with GHC 9.4.7 (list-only length/sum):
# every correct option typechecks and equals the inferred type.

GHC_FOLDABLE = ("GHC note: real GHCi shows `Foldable t => ... t a` here, because modern "
                "`length`/`sum` work on any Foldable. On lists, as in the course, the answer above is right.")

BANK = [
# ---------------- 7.1 ----------------
dict(id="Q01", name="firsts", topic="7.1", tags=["over-specialized-type"],
code="firsts f xss = map (f . head) xss",
options=[
 ("(a -> b) -> [[a]] -> [b]", None),
 ("(a -> b) -> [a] -> [b]", "`head` is applied to each element of `xss`, so each element is a list."),
 ("([a] -> b) -> [[a]] -> [b]", "`f` receives what `head` returns, an `a`, not a whole list."),
 ("(a -> b) -> [[a]] -> [[b]]", "`map` gives one `b` per element, so the result is `[b]`."),
 ("a -> b -> [[a]] -> [b]", "`f` is one argument that is itself a function, so it needs brackets."),
],
explain="`head` takes a list, so every element of `xss` is a list: `xss :: [[a]]`. `f . head` takes a list, returns a `b`. `map` of that gives `[b]`."),

dict(id="Q02", name="unpair", topic="7.1", tags=["tuple-destructure"],
code="""unpair []            = ([], [])
unpair ((x, y) : ps) = (x : xs, y : ys)
  where (xs, ys) = unpair ps""",
options=[
 ("[(a,b)] -> ([a],[b])", None),
 ("[(a,b)] -> ([a],[a])", "`y` comes from the pair's second part, type `b`, so the second list is `[b]`, not `[a]`."),
 ("[(a,a)] -> ([a],[a])", "over-specialised; the pair's two sides are independent."),
 ("[(a,b)] -> [([a],[b])]", "the result is one pair of lists, not a list of them. The base case `([], [])` shows it."),
 ("([a],[b]) -> [(a,b)]", "this is the opposite direction (it would be `zip`)."),
],
explain="Input pattern `((x,y):ps)` gives `[(a,b)]`. Result `(x:xs, y:ys)` is a pair of a list of `a` and a list of `b`."),

dict(id="Q03", name="joinWith", topic="7.1", tags=["over-specialized-type"],
code="""joinWith sep []     = []
joinWith sep [x]    = x
joinWith sep (x:xs) = x ++ sep ++ joinWith sep xs""",
options=[
 ("[a] -> [[a]] -> [a]", None),
 ("a -> [[a]] -> [a]", "both sides of `++` are lists, so `sep` is a list, not one element."),
 ("[a] -> [[a]] -> [[a]]", "`x ++ ...` is a list of `a`, not a list of lists."),
 ("[a] -> [a] -> [a]", "the pattern `[x]` and `x ++ ...` make each element of the second argument a list."),
 ("[[a]] -> [a] -> [a]", "arguments swapped; `sep` comes first."),
],
explain="`x ++ sep` makes `x` and `sep` both lists of `a`. `(x:xs)` then makes the second argument a list of such lists."),

dict(id="Q04", name="mark", topic="7.1", tags=["hof-signature-parens", "over-specialized-type"],
code="mark p xss = [(x, p x) | xs <- xss, x <- xs]",
options=[
 ("(a -> b) -> [[a]] -> [(a,b)]", None),
 ("a -> b -> [[a]] -> [(a,b)]", "without brackets that is three separate arguments; `p` is one function argument."),
 ("(a -> b) -> [a] -> [(a,b)]", "`xs <- xss` and `x <- xs` mean two levels of list: `xss :: [[a]]`."),
 ("(a -> b) -> [[a]] -> [(a -> b)]", "the head is a pair, written with a comma, not a function type."),
 ("(a -> b) -> [[a]] -> [b]", "the head is the pair `(x, p x)`, not just `p x`."),
],
explain="`x :: a`, `xs :: [a]`, `xss :: [[a]]`. `p` takes an `a` and gives a `b`. Head `(x, p x) :: (a,b)`. Result `[(a,b)]`."),

dict(id="Q05", name="spread", topic="7.1", tags=["hof-signature-parens"],
code="spread f xss = [f x y | (x, ys) <- xss, y <- ys]",
options=[
 ("(a -> b -> c) -> [(a,[b])] -> [c]", None),
 ("(a -> b -> c) -> [(a,b)] -> [c]", "`y <- ys` makes `ys` a list, so the pair's second part is `[b]`."),
 ("a -> b -> c -> [(a,[b])] -> [c]", "`f` is one function argument and needs brackets."),
 ("((a,b) -> c) -> [(a,[b])] -> [c]", "`f x y` passes two curried arguments; a pair would be written `f (x, y)`."),
 ("(a -> b -> c) -> [[(a,b)]] -> [c]", "the elements of `xss` are pairs, not lists of pairs."),
],
explain="`(x, ys) <- xss` gives `xss :: [(a,[b])]`. `y <- ys` gives `y :: b`. `f x y` means `f :: a -> b -> c`. The head has type `c`."),

dict(id="Q06", name="split", topic="7.1", tags=["tuple-destructure", "hof-signature-parens"],
code="""split p []     = ([], [])
split p (x:xs)
  | p x        = (x:ys, zs)
  | otherwise  = (ys, x:zs)
  where (ys, zs) = split p xs""",
options=[
 ("(a -> Bool) -> [a] -> ([a],[a])", None),
 ("a -> Bool -> [a] -> ([a],[a])", "`p` is one function argument and needs brackets."),
 ("(a -> Bool) -> [a] -> [[a]]", "the result is a pair, not a list of lists."),
 ("Eq a => (a -> Bool) -> [a] -> ([a],[a])", "nothing is compared with `==`; the test is the function `p`."),
 ("(a -> Bool) -> [a] -> ([a],[b])", "`x:zs` forces `zs :: [a]`, so both halves hold `a`."),
],
explain="`p x` is used as a guard, so `p :: a -> Bool`. Both `x:ys` and `x:zs` force both halves to be `[a]`."),

dict(id="Q07", name="tag", topic="7.1", tags=["over-specialized-type"],
code="tag n ps = [(a, length bs) | (a, bs) <- ps, a > n]",
options=[
 ("Ord a => a -> [(a,[b])] -> [(a,Int)]", None),
 ("Ord a => a -> [(a,[a])] -> [(a,Int)]", "`bs` is only measured with `length`, so its element type stays free."),
 ("Ord a => a -> [(a,[b])] -> [Int]", "the head is the pair `(a, length bs)`."),
 ("(Ord a, Ord b) => a -> [(a,[b])] -> [(a,Int)]", "`b` is never compared, so it needs no constraint."),
 ("Ord a => a -> [(a,[b])] -> [(a,[b])]", "the head is not the whole input pair; the second part is `length bs`, an `Int`."),
],
explain="Head `(a, length bs)` has type `(a, Int)`. `a > n` forces `n :: a` and `Ord a`. `bs` can be a list of anything.",
note=GHC_FOLDABLE),

dict(id="Q08", name="lookupAll", topic="7.1", tags=["over-specialized-type", "tuple-destructure"],
code="lookupAll k kvs = [v | (k2, v) <- kvs, k2 == k]",
options=[
 ("Eq a => a -> [(a,b)] -> [b]", None),
 ("Ord a => a -> [(a,b)] -> [b]", "only `==` is used, so `Eq` is enough."),
 ("Eq a => a -> [(a,a)] -> [a]", "`v` is not compared with anything, so its type is independent."),
 ("Eq a => (a, [(a,b)]) -> [b]", "the definition takes two curried arguments."),
 ("Eq a => a -> [(a,b)] -> [(a,b)]", "the head is `v` alone, not the whole pair."),
],
explain="Head `v :: b`, so the result is `[b]`. `k2 == k` forces `k :: a` and `Eq a`."),

dict(id="Q09", name="flatten", topic="7.1", tags=["over-specialized-type"],
code="flatten xss = [x | xs <- xss, x <- xs]",
options=[
 ("[[a]] -> [a]", None),
 ("[a] -> [a]", "two generators mean two levels of list."),
 ("[[a]] -> [[a]]", "the head is `x`, a single element."),
 ("[[a]] -> a", "a comprehension always gives a list."),
 ("[a] -> [[a]]", "this is the wrong way round."),
],
explain="`x <- xs`, `xs <- xss`. So `xss :: [[a]]`, and the head `x :: a` gives `[a]`."),

dict(id="Q10", name="counts", topic="7.1", tags=["over-specialized-type"],
code="counts xss = [length xs | xs <- xss]",
options=[
 ("[[a]] -> [Int]", None),
 ("[a] -> Int", "the result is a list with one `Int` per element."),
 ("[[a]] -> Int", "a comprehension returns a list."),
 ("[a] -> [Int]", "`length xs` needs `xs` to be a list, so `xss :: [[a]]`."),
 ("[[a]] -> [[Int]]", "the head `length xs` is one `Int`, not a list."),
],
explain="`xs <- xss` and `length xs` make `xss :: [[a]]`. Head `Int`, result `[Int]`.",
note=GHC_FOLDABLE),

dict(id="Q11", name="pairWith", topic="7.1", tags=["hof-signature-parens", "over-specialized-type"],
code="pairWith f xs = [(x, f x) | x <- xs]",
options=[
 ("(a -> b) -> [a] -> [(a,b)]", None),
 ("(a -> a) -> [a] -> [(a,a)]", "over-specialised; `f`'s result is free to differ."),
 ("a -> b -> [a] -> [(a,b)]", "`f` is a function argument and needs brackets."),
 ("(a -> b) -> [a] -> [b]", "the head is the pair `(x, f x)`."),
 ("(a -> b) -> [[a]] -> [(a,b)]", "only one generator, so one level of list."),
],
explain="`x :: a`, `f :: a -> b`, head `(a,b)`, result `[(a,b)]`."),

dict(id="Q12", name="countIf", topic="7.1", tags=["hof-signature-parens"],
code="countIf p xs = length (filter p xs)",
options=[
 ("(a -> Bool) -> [a] -> Int", None),
 ("(a -> Bool) -> [a] -> [a]", "`length` makes the result `Int`."),
 ("Eq a => (a -> Bool) -> [a] -> Int", "nothing is compared with `==`."),
 ("a -> Bool -> [a] -> Int", "`p` is one function argument and needs brackets."),
 ("(a -> b) -> [a] -> Int", "`filter` requires `p` to return `Bool`."),
],
explain="`filter :: (a -> Bool) -> [a] -> [a]`, then `length` gives `Int`."),

dict(id="Q13", name="swap", topic="7.1", tags=["tuple-destructure", "over-specialized-type"],
code="swap (x, y) = (y, x)",
options=[
 ("(a,b) -> (b,a)", None),
 ("(a,a) -> (a,a)", "over-specialised; the two parts are independent."),
 ("(a,b) -> (a,b)", "the parts are swapped in the result."),
 ("a -> b -> (b,a)", "the argument is one pair, not two curried arguments."),
 ("[a] -> [b]", "pairs are not lists."),
],
explain="One pair in. The parts are only moved, never compared, so `a` and `b` stay independent."),

dict(id="Q14", name="twiceApply", topic="7.1", tags=["hof-signature-parens"],
code="twiceApply f x = f (f x)",
options=[
 ("(a -> a) -> a -> a", None),
 ("(a -> b) -> a -> b", "`f`'s output is fed back into `f`, so input and output types must match."),
 ("a -> a -> a", "`f` is applied to something, so it is a function, not a plain value."),
 ("(a -> a) -> [a] -> [a]", "`x` is just a value, not a list."),
 ("(a -> b) -> a -> a", "`f x :: b` is passed back to `f`, which takes an `a`, so `b = a`."),
],
explain="`f x` is the input of the outer `f`, so `f`'s result type must equal its argument type."),

# ---------------- 7.2 ----------------
dict(id="Q15", name="smaller", topic="7.2", tags=["wrong-typeclass-constraint", "over-specialized-type"],
code="smaller x ys = length [y | y <- ys, y < x]",
options=[
 ("Ord a => a -> [a] -> Int", None),
 ("Eq a => a -> [a] -> Int", "`<` needs `Ord`; `Eq` only gives `==` and `/=`."),
 ("Ord a => a -> [a] -> [a]", "`length` makes the result an `Int`."),
 ("a -> [a] -> Int", "no constraint, but `<` needs `Ord`."),
 ("Ord a => (a, [a]) -> Int", "two curried arguments, not a pair."),
],
explain="Outermost is `length`, so the result is `Int`. `<` brings `Ord`."),

dict(id="Q16", name="pos", topic="7.2", tags=["wrong-typeclass-constraint"],
code="pos xs = [x * 2 | x <- xs, x > 0]",
options=[
 ("(Ord a, Num a) => [a] -> [a]", None),
 ("Num a => [a] -> [a]", "`x > 0` needs `Ord` too."),
 ("Ord a => [a] -> [a]", "`x * 2` needs `Num`."),
 ("(Eq a, Num a) => [a] -> [a]", "`>` needs `Ord`, not just `Eq`."),
 ("(Ord a, Num a) => [a] -> a", "a comprehension returns a list."),
],
explain="`*` and the literals bring `Num`. `>` brings `Ord`. Both are needed."),

dict(id="Q17", name="dedupe", topic="7.2", tags=["wrong-typeclass-constraint"],
code="""dedupe []     = []
dedupe (x:xs) = x : dedupe (filter (/= x) xs)""",
options=[
 ("Eq a => [a] -> [a]", None),
 ("[a] -> [a]", "`/=` needs `Eq`."),
 ("Ord a => [a] -> [a]", "only `/=` is used, so `Eq` is enough."),
 ("Eq a => [a] -> [[a]]", "`x : ...` keeps a flat list."),
 ("Eq a => a -> [a]", "the pattern `(x:xs)` makes the argument a list."),
],
explain="`/=` only needs `Eq`. Choose the weakest class that covers the body."),

dict(id="Q18", name="biggest", topic="7.2", tags=["wrong-typeclass-constraint"],
code="""biggest [x]    = x
biggest (x:xs) = max x (biggest xs)""",
options=[
 ("Ord a => [a] -> a", None),
 ("Eq a => [a] -> a", "`max` needs `Ord`."),
 ("Ord a => [a] -> [a]", "the result is a single element."),
 ("Num a => [a] -> a", "nothing here does arithmetic."),
 ("(Ord a, Num a) => [a] -> a", "`Num` is never used, so it is an over-constraint."),
],
explain="`max` brings `Ord`. The base case `[x] = x` makes the result an element."),

dict(id="Q19", name="addPair", topic="7.2", tags=["hof-signature-parens", "wrong-typeclass-constraint"],
code="addPair (x, y) = x + y",
options=[
 ("Num a => (a,a) -> a", None),
 ("Num a => a -> a -> a", "the definition takes one pair, so it is not curried."),
 ("Num a => [a] -> a", "a pair is not a list."),
 ("(Num a, Num b) => (a,b) -> a", "`x + y` forces both to share one type."),
 ("(a,a) -> a", "`+` needs `Num`."),
],
explain="`(x, y)` is one argument. `x + y` forces `x` and `y` to the same type with `Num`."),

dict(id="Q20", name="add", topic="7.2", tags=["hof-signature-parens"],
code="add x y = x + y",
options=[
 ("Num a => a -> a -> a", None),
 ("Num a => (a,a) -> a", "that is the tupled form; `add x y` takes two curried arguments."),
 ("Num a => a -> a", "there are two arguments."),
 ("(Num a, Num b) => a -> b -> a", "`+` needs both operands the same type."),
 ("a -> a -> a", "`+` needs `Num`."),
],
explain="Two curried arguments, each of the same numeric type. Compare `addPair (x, y) = x + y`, which takes one pair."),

dict(id="Q21", name="half", topic="7.2", tags=["wrong-typeclass-constraint"],
code="half n = fromIntegral n / 2",
options=[
 ("(Integral a, Fractional b) => a -> b", None),
 ("Int -> Double", "valid, but not most general."),
 ("Fractional a => a -> a", "`fromIntegral` converts from an integral type, so the input is `Integral`."),
 ("(Num a, Fractional b) => a -> b", "`fromIntegral` needs `Integral a` on its input, not just `Num`."),
 ("Integral a => a -> a", "`/` needs `Fractional`, which an integral type is not."),
],
explain="`fromIntegral :: (Integral a, Num b) => a -> b`. `/` upgrades `Num b` to `Fractional b`."),

dict(id="Q22", name="meanLen", topic="7.2", tags=["over-specialized-type", "wrong-typeclass-constraint"],
code="meanLen xs = fromIntegral (sum (map length xs)) / fromIntegral (length xs)",
options=[
 ("Fractional b => [[a]] -> b", None),
 ("[[a]] -> Double", "valid, but not most general."),
 ("(Integral a, Fractional b) => [a] -> b", "the elements of `xs` are lists, so `xs :: [[a]]`."),
 ("Fractional b => [a] -> b", "`map length xs` forces each element of `xs` to be a list."),
 ("Num b => [[a]] -> b", "`/` needs `Fractional`."),
],
explain="`length` returns `Int`, so `fromIntegral` is needed before `/`. `map length` forces `xs :: [[a]]`.",
note=GHC_FOLDABLE),

dict(id="Q23", name="roundedMean", topic="7.2", tags=["wrong-typeclass-constraint"],
code="roundedMean xs = round (sum xs / fromIntegral (length xs))",
options=[
 ("(RealFrac a, Integral b) => [a] -> b", None),
 ("[Int] -> Int", "`/` cannot work on `Int`."),
 ("(Fractional a, Integral b) => [a] -> b", "`round` needs `RealFrac`, which is stronger than `Fractional`."),
 ("(RealFrac a, Integral b) => a -> b", "`sum xs` needs `xs` to be a list."),
 ("(Integral a, RealFrac b) => [a] -> b", "the elements must be fractional and the result integral, not the other way round."),
],
explain="`sum xs / ...` puts the elements in `Fractional`. `round` needs `RealFrac` on its input and gives any `Integral`.",
note=GHC_FOLDABLE),

dict(id="Q24", name="meaning of a constraint", topic="7.2", tags=["concept-gap"], kind="text",
code="elem :: Eq a => a -> [a] -> Bool",
prompt="In `elem :: Eq a => a -> [a] -> Bool`, what does `Eq a =>` mean?",
options=[
 ("Whatever type `a` is chosen, it must support `==`.", None),
 ("`elem` takes an extra argument of type `Eq`.", "constraints sit before `=>` and are not arguments."),
 ("`a` must be `Int`.", "`Eq` covers many types, such as `Char`, `Bool`, lists and pairs."),
 ("`elem` only works on lists of lists.", "nothing in the constraint says that."),
 ("`a` must be orderable with `<`.", "that is `Ord`, a different class."),
],
explain="A constraint is a promise about the type variable, not an argument."),

dict(id="Q25", name="why this fails", topic="7.2", tags=["wrong-typeclass-constraint"], kind="text",
code="average xs = sum xs / length xs",
prompt="With `xs :: [Int]`, why does `average xs = sum xs / length xs` fail to compile?",
options=[
 ("`/` needs `Fractional`, and `Int` is not; convert with `fromIntegral`.", None),
 ("`sum` does not work on `Int`.", "`sum` works on any `Num` type."),
 ("`length` returns a list.", "`length` returns an `Int`."),
 ("A `where` clause is required.", "that has no effect on types."),
 ("`/` needs `Ord`.", "`/` needs `Fractional`."),
],
explain="Haskell never converts numbers silently. `fromIntegral (sum xs) / fromIntegral (length xs)` fixes it."),
]
