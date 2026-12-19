# COM2413 chapters paper: 8-ish questions per lecture chapter (Ch 1-6, 8-9, 11-18).
# Ch 7 has its own paper (bank.py); Ch 10 (AI assistants) is not examined.
# Same format as basics.py: correct option FIRST (the app shuffles), every wrong
# option has a one-line why, plus `ref` (a quick reference card ending with the
# lecture it comes from). Exam style: 5 options, exactly one correct.
#
# `check` (verified by hscheck.py when you run build.py --ghc):
#   ("eval", defs, expr)            load defs, evaluate expr in GHCi: output must equal the
#                                   correct option, and no wrong option may equal it
#   ("eval", defs, expr, expected)  same, but compare with `expected` (prose options)
#   ("type", defs, expr)            correct option must be exactly as general as GHC's type
#                                   of expr; no wrong option may be
#   ("fill", template, expr, expected)  put EACH option in place of XXXX; only the correct
#                                   option may make expr print `expected`
#   ("only", template)              put each option in place of XXXX: only the correct one
#                                   may compile
#   ("crash", defs, expr)           evaluating expr must throw at runtime
#   ("err", defs, expr, text)       defs + `x = expr` must fail to compile with `text` in the error
#   None                            a fact from the slides, checked by reading (SOURCES.md)
# Every module gets hscheck.HDR first: list-only length/sum/foldr/elem/... as in the course,
# Data.List, Data.Array, Data.Char and par/pseq.

COUNT = r"""count (x:xs) = 1 + count xs
count [] = 0"""
INSERT = r"""insert :: Int -> [Int] -> [Int]
insert e (x:xs)
  | e < x     = e : x : xs
  | otherwise = x : insert e xs
insert e [] = [e]"""
FACT = r"""factorial :: Int -> Int
factorial n
  | n == 0    = 1
  | otherwise = n * factorial (n - 1)"""
FUNNEL = r"""digits2 :: Int -> [Int]
digits2 n
  | n < 2     = [n]
  | otherwise = digits2 d ++ [m]
  where (d, m) = n `divMod` 2

pad :: Int -> Int -> [Int] -> [Int]
pad n x xs
  | length xs < n = pad n x (x:xs)
  | otherwise     = xs

next :: [Int] -> [Int]
next (n1:n2:n3:ns) = n1+n2 : next (n2:n3:ns)
next [n1, n2]      = [n1+n2]"""
PRIME = r"""prime :: Int -> Bool
prime n = factors n == [1, n]
  where factors n = [f | f <- [1..n], n `mod` f == 0]"""
MERGE = r"""merge (a:as) (b:bs) = (a,b) : merge as bs
merge [] bs = []
merge as [] = []"""
UNMERGE = r"""unmerge :: [(a,b)] -> ([a],[b])
unmerge ((a,b):xs) = (a:as, b:bs)
  where (as, bs) = unmerge xs
unmerge [] = ([], [])"""
TWICE = r"""twice f x = f (f x)

increment :: Int -> Int
increment n = n + 1"""
BAND = r"""bandpass :: Int -> Int -> Int -> Int
bandpass low high val
  | val < low  = low
  | val > high = high
  | otherwise  = val

highpass :: Int -> Int
highpass = bandpass 50 100"""
ABSOLUTE = r"""absolute n = if n >= 0 then n else -n"""
PIANO = r"""piano :: Int -> String
piano n = case n of
  1 -> "Acoustic Grand Piano"
  2 -> "Bright Acoustic Piano"
  7 -> "Harpsichord"
  8 -> "Clavinet"
  _ -> "ERROR" """
DAYS = r"""days :: Int -> Int
days mo = case mo of
  2 -> 28
  4 -> 30
  6 -> 30
  9 -> 30
  11 -> 30
  _ -> 31"""
SHAPE = r"""data Shape = Rectangle Float Float | Circle Float deriving Show

area :: Shape -> Float
area (Rectangle h w) = h * w
area (Circle r) = pi * r * r"""
TREE = r"""data Tree a = Leaf | Node (Tree a) a (Tree a) deriving Show

size :: Tree a -> Int
size Leaf = 0
size (Node l x r) = size l + 1 + size r

flatten :: Tree a -> [a]
flatten Leaf = []
flatten (Node l x r) = flatten l ++ [x] ++ flatten r

t :: Tree Int
t = Node (Node Leaf 8 Leaf) 14 (Node (Node Leaf 16 Leaf) 19 (Node Leaf 37 Leaf))"""
SER = r"""class Serializable a where
  serialize   :: a -> String
  deserialize :: String -> a

instance Serializable Bool where
  serialize True  = "true"
  serialize False = "false"
  deserialize "true"  = True
  deserialize "false" = False"""
SERLIST = SER + r"""

instance (Serializable a) => Serializable [a] where
  serialize xs = show (map serialize xs)
  deserialize js = map deserialize (read js)"""
THREE = r"""class ThreeOrFour a where
  threeOrFour :: a -> Bool

instance ThreeOrFour Int where
  threeOrFour x = x == 3 || x == 4

instance ThreeOrFour Char where
  threeOrFour x = x == '3' || x == '4'"""
SQUARES = r"""squares :: Int -> (Int, Int)
squares n = (f * f, c * c)
  where s = sqrt (fromIntegral n)
        f = floor s
        c = ceiling s"""
SQARR = r"""squares :: Array Int Int
squares = array (0,9) [(i, i*i) | i <- [0..9]]"""
NFIB = r"""nfib2 :: Int -> Int
nfib2 n = a ! n
  where a = array (0,100) ([(0,1),(1,1)] ++ [(i, 1 + a!(i-1) + a!(i-2)) | i <- [2..100]])"""
SIEVE = r"""primes :: [Int]
primes = sieve [2..]

sieve :: [Int] -> [Int]
sieve (p:xs) = p : sieve [x | x <- xs, x `mod` p > 0]"""
PERMS = r"""perms :: [a] -> [[a]]
perms (x:xs) = [y:p | (y,ys) <- choices (x:xs), p <- perms ys]
perms [] = [[]]

choices :: [a] -> [(a,[a])]
choices (x:xs) = (x,xs) : [(y,x:ys) | (y,ys) <- choices xs]
choices [] = []"""
SAFE = r"""safeDiv :: Int -> Int -> Maybe Int
safeDiv x y
  | y == 0    = Nothing
  | otherwise = Just (x `div` y)

divide :: Maybe Int -> Maybe Int -> Maybe Int
divide x y = do t <- x
                u <- y
                safeDiv t u"""
LIFE = r"""type Coord = (Int, Int)

neighbours :: Coord -> [Coord]
neighbours (x,y) = [ (x+dx, y+dy) | dx <- [-1,0,1], dy <- [-1,0,1], (dx,dy) /= (0,0) ]"""
PAR = r"""parmap :: (a -> b) -> [a] -> [b]
parmap f (x:xs) = par fx (seq fxs (fx:fxs))
  where fx  = f x
        fxs = parmap f xs
parmap f [] = []

dc_sum :: Int -> Int -> Int
dc_sum lo hi
  | lo == hi  = lo
  | otherwise = par pu (pt + pu)
  where pt  = dc_sum lo mid
        pu  = dc_sum (mid+1) hi
        mid = (lo + hi) `div` 2"""

EV = "What does this evaluate to?"

CHAPTERS = [
# ======================= Ch 1 Introduction =======================
dict(id="H1-01", name="models of computing", topic="C1", tags=["concepts"], kind="text",
code="", prompt="Functional languages such as Haskell, LISP and Standard ML stand in for which model of computation?",
options=[
 ("the λ-calculus: computing as defining and evaluating functions", None),
 ("the Turing machine: manipulating symbols on a tape", "that is the model C++, Java and Python stand in for."),
 ("the von Neumann machine: fetching and storing words in memory", "the slides name only two models, and this is the bottleneck conventional languages reflect (Ch 17)."),
 ("the relational model: tables and queries", "that is a database model, not one of the two models of computation on the slides."),
 ("the actor model: processes sending messages", "not one of the two models on the slides."),
],
explain="Lecture 1 names two common models of computation. The Turing machine sees computing as manipulating symbols on a tape (traditional languages); the λ-calculus sees it as defining and evaluating functions (functional languages).",
ref="Turing machine → C++, Java, Python. λ-calculus → LISP, Haskell, Standard ML. (Ch 1)", check=None),

dict(id="H1-02", name="imperative basic action", topic="C1", tags=["concepts"], kind="text",
code="", prompt="According to Lecture 1, what is the basic action of all traditional (sequential, imperative) languages?",
options=[
 ("assignment", None),
 ("function application", "that is the basic action of functional programs."),
 ("pattern matching", "a feature of functional languages, not the basic action of imperative ones."),
 ("recursion", "both kinds of language can recurse; the slides single out assignment."),
 ("type checking", "a compile-time check, not the basic action of running a program."),
],
explain="At a certain level of abstraction traditional languages are all the same: sequential, imperative, with assignment as their basic action.",
ref="Traditional languages: sequential, imperative, assignment as the basic action. (Ch 1)", check=None),

dict(id="H1-03", name="reasoning", topic="C1", tags=["concepts"], kind="text",
code="", prompt="Why is it difficult to reason about traditional programs?",
options=[
 ("Expressions can change their value through time, so equality is not substitutive.", None),
 ("They have no type checking.", "Java and C++ are type checked; the slides' reason is changing values."),
 ("They cannot use recursion.", "they can; that is not the reason given."),
 ("They always run on several processors at once.", "the opposite: they reflect word-at-a-time sequential execution."),
 ("Their functions always return the same result for the same argument.", "that is the property of mathematical notation that makes reasoning EASY."),
],
explain="In mathematical notation a variable always has the same value, and f(x) is always the same for the same f and x, so equals can be replaced by equals. With assignment, an expression's value changes over time, so you cannot substitute.",
ref="Mathematical notation is static: same f, same x → same f(x). (Ch 1)", check=None),

dict(id="H1-04", name="why FP for multiprocessors", topic="C1", tags=["concepts"], kind="text",
code="", prompt="Lecture 1 links functional programming with multiprocessor computers. What is the link?",
options=[
 ("Without assignment, parts of a program cannot interfere, so they can be evaluated in parallel.", None),
 ("Functional programs need more memory, which multiprocessors provide.", "memory is not the argument on the slides."),
 ("Multiprocessors cannot run imperative code.", "they can; it is just hard to make it run fast."),
 ("Functional programs are always faster on one processor.", "nothing on the slides claims that."),
 ("Haskell was designed only for multiprocessors.", "not a claim the slides make."),
],
explain="Since expressions in a functional program have no side effects, two sub-expressions can be evaluated at the same time without interfering. Ch 17 builds on this ('an abundance of parallelism').",
ref="No side effects → no interference → parallel evaluation is safe. (Ch 1, Ch 17)", check=None),

dict(id="H1-05", name="generator size", topic="C1", tags=["comprehension"],
code="length [(a,b) | a <- [11..13], b <- [a+1..14]]", prompt=EV,
options=[
 ("6", None),
 ("12", "b starts at a+1, so later values of a have fewer partners: 3 + 2 + 1."),
 ("9", "that would be 3 values of b for every a; b depends on a."),
 ("3", "that counts only the values of a."),
 ("4", "that counts only the values of b for a = 11 plus one."),
],
explain="a = 11 pairs with b = 12, 13, 14 (3); a = 12 with 13, 14 (2); a = 13 with 14 (1). Total 6.",
ref="Later generators can use earlier variables: b <- [a+1..14]. (Ch 1 generator, Ch 4)",
check=("eval", "", "length [(a,b) | a <- [11..13], b <- [a+1..14]]")),

dict(id="H1-06", name="selector", topic="C1", tags=["comprehension"],
code="selector :: (Int,Int) -> Bool\nselector (a,b) = a * b == sum [a+1..b-1]\n\n-- selector (14,35)", prompt="What does selector (14,35) evaluate to?",
options=[
 ("True", None),
 ("False", "14 × 35 = 490 and 15 + 16 + ... + 34 = 490, so the two sides are equal."),
 ("490", "the selector compares the two numbers; it returns a Bool."),
 ("(14,35)", "the selector returns a Bool, not its argument. filter keeps the pair if it is True."),
 ("[(14,35)]", "that is what filter selector [(14,35)] would give."),
],
explain="sum [15..34] = (15 + 34) × 20 / 2 = 490 = 14 × 35, so the selector is True: this pair is the newspaper's answer.",
ref="selector :: candidate -> Bool; main = print (filter selector generator). (Ch 1)",
check=("eval", "selector :: (Int,Int) -> Bool\nselector (a,b) = a * b == sum [a+1..b-1]", "selector (14,35)")),

# ======================= Ch 2 Basics =======================
dict(id="H2-01", name="precedence", topic="C2", tags=["numbers"],
code="6 + 8 * 3", prompt=EV,
options=[
 ("30", None),
 ("42", "that works left to right; * binds tighter than +."),
 ("14", "that ignores the multiplication."),
 ("48", "that adds 8 to 8 × 3 + ... in no sensible order."),
 ("26", "8 × 3 is 24, plus 6 is 30."),
],
explain="Multiplication binds tighter than addition: 6 + (8 × 3) = 30.",
ref="* binds tighter than +. (Ch 2)", check=("eval", "", "6 + 8 * 3")),

dict(id="H2-02", name="Bool operators", topic="C2", tags=["list-basics"],
code="True && (False || True)", prompt=EV,
options=[
 ("True", None),
 ("False", "False || True is True, and True && True is True."),
 ("[True]", "&& gives a single Bool, not a list."),
 ("1", "Haskell Bools are not numbers."),
 ("(True,True)", "&& combines its two arguments into one Bool."),
],
explain="The bracket first: False || True = True. Then True && True = True.",
ref="Bool has two values, True and False; && is and, || is or. (Ch 2)", check=("eval", "", "True && (False || True)")),

dict(id="H2-03", name="factorial", topic="C2", tags=["recursion"],
code=FACT + "\n\n-- factorial 4", prompt="What does factorial 4 evaluate to?",
options=[
 ("24", None),
 ("4", "that stops after the first step; the recursion multiplies down to factorial 0."),
 ("10", "that is 4 + 3 + 2 + 1; factorial multiplies."),
 ("0", "the base case returns 1, not 0, so the product is not zero."),
 ("6", "that is factorial 3."),
],
explain="4 * factorial 3 = 4 * 3 * factorial 2 = ... = 4 * 3 * 2 * 1 * factorial 0 = 4 * 3 * 2 * 1 * 1 = 24.",
ref="A guard must be True for its equation to apply; otherwise is always True. (Ch 2)",
check=("eval", FACT, "factorial 4")),

dict(id="H2-04", name="application binds tightest", topic="C2", tags=["brackets"],
code=FACT + "\n\n-- factorial 3 - 1", prompt="What does factorial 3 - 1 evaluate to?",
options=[
 ("5", None),
 ("2", "that is factorial (3 - 1). Without brackets, function application happens first."),
 ("6", "that is factorial 3 alone; the - 1 still happens afterwards."),
 ("1", "the subtraction is applied to factorial 3, which is 6."),
 ("an infinite loop", "this expression is fine. The loop happens in a DEFINITION that says n * factorial n - 1."),
],
explain="Function application binds tighter than any operator, so factorial 3 - 1 means (factorial 3) - 1 = 6 - 1 = 5. To pass 3 - 1 you must write factorial (3 - 1).",
ref="f x always means applying f to x, and it binds tighter than operators: f n - 1 = (f n) - 1. (Ch 2)",
check=("eval", FACT, "factorial 3 - 1")),

dict(id="H2-05", name="composition", topic="C2", tags=["higher-order"],
code="inc n = n + 1\ndouble n = n * 2\n\n-- (inc . double) 5", prompt="What does (inc . double) 5 evaluate to?",
options=[
 ("11", None),
 ("12", "that is (double . inc) 5. (f . g) x = f (g x): the right-hand function runs first."),
 ("10", "inc is still applied after double."),
 ("6", "double is applied too."),
 ("22", "inc is applied once, after double, not before doubling again."),
],
explain="(f . g) x = f (g x), so (inc . double) 5 = inc (double 5) = inc 10 = 11.",
ref="(f . g) x = f (g x): read right to left. (Ch 2)",
check=("eval", "inc n = n + 1\ndouble n = n * 2", "(inc . double) 5")),

dict(id="H2-06", name="where", topic="C2", tags=["recursion"],
code="f x = a + b\n  where a = x * 2\n        b = a + 1\n\n-- f 3", prompt="What does f 3 evaluate to?",
options=[
 ("13", None),
 ("7", "that is b alone; the result is a + b."),
 ("6", "that is a alone."),
 ("10", "b is a + 1 = 7, not x + 1."),
 ("12", "b is a + 1, so the sum is 6 + 7."),
],
explain="a = 3 * 2 = 6, b = a + 1 = 7, so f 3 = 6 + 7 = 13. Names in a where clause can use each other.",
ref="where names values for use in the expression above it; let ... in does the same before it. (Ch 2)",
check=("eval", "f x = a + b\n  where a = x * 2\n        b = a + 1", "f 3")),

dict(id="H2-07", name="let", topic="C2", tags=["recursion"],
code="let y = 3 in y * y + 1", prompt=EV,
options=[
 ("10", None),
 ("12", "y * y + 1 is (y * y) + 1, not y * (y + 1)."),
 ("7", "y * y is 9."),
 ("9", "the + 1 is part of the expression after in."),
 ("16", "that is (y + 1) * (y + 1)."),
],
explain="let names y = 3 for the expression after in: 3 * 3 + 1 = 10.",
ref="let x = e1 in e2: e2 can use x. (Ch 2)", check=("eval", "", "let y = 3 in y * y + 1")),

dict(id="H2-08", name="inc", topic="C2", tags=["reading-signatures"],
code="inc n = n + 1", prompt="What is the most general type of inc?",
options=[
 ("Num a => a -> a", None),
 ("Int -> Int", "correct for some uses but too specific; + and 1 work for any Num type."),
 ("a -> a", "+ needs a Num constraint."),
 ("Num a => a -> Int", "the result has the same type as n, because n + 1 has n's type."),
 ("Num a => a -> b", "+ returns the same type as its arguments."),
],
explain="+ and the literal 1 both need Num, and n + 1 has the same type as n. So inc :: Num a => a -> a.",
ref="(+) :: Num a => a -> a -> a. (Ch 2, Ch 7)", check=("type", "inc n = n + 1", "inc")),

dict(id="H2-09", name="Int range", topic="C2", tags=["concepts"], kind="text",
code="", prompt="What does Lecture 2 say about the range of the Int type?",
options=[
 ("It is limited precision, at least as large as 29-bit signed binary integers.", None),
 ("It is unlimited: Int can hold any whole number.", "that is Integer. Int is limited precision."),
 ("It is exactly 16 bits.", "the slide says at least 29-bit signed."),
 ("It holds only natural numbers (0 and up).", "Int is signed, so it holds negative numbers too."),
 ("It is the same as Float.", "Float is single-precision floating point."),
],
explain="The Int type is that of limited-precision integers, with a range at least as large as 29-bit signed binary integers (in GHC it is 64-bit).",
ref="Bool, Int (limited precision), Char (any Unicode), Float (single precision). (Ch 2)", check=None),

# ======================= Ch 3 Lists =======================
dict(id="H3-01", name="count", topic="C3", tags=["recursion"],
code=COUNT + "\n\n-- count [1,2,3,4,5]", prompt="What does count [1,2,3,4,5] evaluate to?",
options=[
 ("5", None),
 ("15", "that is the sum; count adds 1 per element, not the element."),
 ("4", "the base case gives 0 for []; every one of the 5 elements adds 1."),
 ("6", "count [] is 0, not 1."),
 ("[1,1,1,1,1]", "the 1s are added up, not collected."),
],
explain="count adds one for each element and 0 for the empty list: 1+1+1+1+1+0 = 5.",
ref="Recursion on (x:xs): work on the head x, recurse on the tail xs, stop at []. (Ch 3)",
check=("eval", COUNT, "count [1,2,3,4,5]")),

dict(id="H3-02", name="insert", topic="C3", tags=["recursion"],
code=INSERT + "\n\n-- insert 5 [1,4,6,7]", prompt="What does insert 5 [1,4,6,7] evaluate to?",
options=[
 ("[1,4,5,6,7]", None),
 ("[5,1,4,6,7]", "5 is not less than 1, so it is not put in front yet."),
 ("[1,4,6,7,5]", "5 < 6, so it goes before 6."),
 ("[1,4,5]", "the rest of the list, 6 : 7, is kept after e."),
 ("[1,4,5,7]", "e : x : xs keeps x (6) as well."),
],
explain="1 and 4 are kept (5 is not smaller); at 6, 5 < 6, so the result is 1 : 4 : 5 : 6 : [7].",
ref="insert e (x:xs) | e < x = e : x : xs | otherwise = x : insert e xs. (Ch 3)",
check=("eval", INSERT, "insert 5 [1,4,6,7]")),

dict(id="H3-03", name="cons", topic="C3", tags=["list-basics"],
code="1 : 2 : 3 : []", prompt=EV,
options=[
 ("[1,2,3]", None),
 ("[1,2,3,[]]", "[] ends the list; it is not an element."),
 ("[[1],[2],[3]]", ": adds single elements, not one-element lists."),
 ("[3,2,1]", ": is right associative, so 1 ends up first."),
 ("6", ": builds a list; it does not add."),
],
explain="1 : (2 : (3 : [])) is exactly the list [1,2,3]; [1,2,3] is shorthand for it.",
ref="(:) :: a -> [a] -> [a] adds one element at the front. (Ch 3)", check=("eval", "", "1 : 2 : 3 : []")),

dict(id="H3-04", name="empty range", topic="C3", tags=["list-basics"],
code="[3..1]", prompt=EV,
options=[
 ("[]", None),
 ("[3,2,1]", "a range counts up by 1; to count down you need [3,2..1]."),
 ("[1,2,3]", "the order is not swapped for you."),
 ("[3]", "3 is already past the end, so nothing is included."),
 ("an error", "an empty range is fine; it just has no elements."),
],
explain="[a..b] counts up from a. When a > b there is nothing to count, so the result is [].",
ref="[1..3] = 1 : 2 : 3 : []. (Ch 3)", check=("eval", "", "[3..1] :: [Int]")),

dict(id="H3-05", name="total", topic="C3", tags=["recursion"],
code="total :: [Int] -> Int\ntotal (x:xs) = XXXX\ntotal [] = 0", prompt="What would make total [6,5,7,1] evaluate to 19?",
options=[
 ("x + total xs", None),
 ("1 + total xs", "that counts the elements (4)."),
 ("total xs", "that throws every element away and returns 0."),
 ("x : total xs", "that builds a list, but total must return an Int."),
 ("x + xs", "xs is a list; you must recurse on it with total."),
],
explain="Add the head to the total of the tail: 6 + (5 + (7 + (1 + 0))) = 19. This is sum from the Prelude.",
ref="sum :: Num a => [a] -> a is the Prelude's version of total. (Ch 3)",
check=("fill", "total :: [Int] -> Int\ntotal (x:xs) = XXXX\ntotal [] = 0", "total [6,5,7,1]", "19")),

dict(id="H3-06", name="digits2", topic="C3", tags=["recursion"],
code=FUNNEL.split("\n\npad")[0] + "\n\n-- digits2 13", prompt="What does digits2 13 evaluate to?",
options=[
 ("[1,1,0,1]", None),
 ("[1,0,1,1]", "the remainders are written in reverse: digits2 d comes first, the remainder last."),
 ("[1,3]", "13 divMod 2 is (6,1), not (1,3)."),
 ("[6,1]", "digits2 recurses on 6 too, until the number is less than 2."),
 ("[1,1,0,1,0]", "13 needs only 4 binary digits: 8 + 4 + 1."),
],
explain="13 = 6*2+1, 6 = 3*2+0, 3 = 1*2+1, and 1 < 2 gives [1]. Reading back: [1] ++ [1] ++ [0] ++ [1] = [1,1,0,1] (13 in binary is 1101).",
ref="divMod n 2 gives (quotient, remainder); digits2 d ++ [m] puts the last remainder last. (Ch 3)",
check=("eval", FUNNEL, "digits2 13")),

dict(id="H3-07", name="pad", topic="C3", tags=["recursion"],
code="pad :: Int -> Int -> [Int] -> [Int]\npad n x xs\n  | length xs < n = pad n x (x:xs)\n  | otherwise     = xs\n\n-- pad 5 0 [1,1]",
prompt="What does pad 5 0 [1,1] evaluate to?",
options=[
 ("[0,0,0,1,1]", None),
 ("[1,1,0,0,0]", "x:xs puts the padding at the FRONT."),
 ("[0,0,0,0,0,1,1]", "padding stops once the length reaches 5."),
 ("[0,1,1]", "it keeps padding while the length is less than 5."),
 ("[5,0,1,1]", "5 is the target length, not a value to insert."),
],
explain="Each step puts x = 0 at the front until the length is 5: [0,1,1], [0,0,1,1], [0,0,0,1,1].",
ref="length :: [a] -> Int; guards are tried top to bottom. (Ch 3)",
check=("eval", FUNNEL, "pad 5 0 [1,1]")),

dict(id="H3-08", name="count type", topic="C3", tags=["reading-signatures"],
code=COUNT, prompt="What is the most general type of count (no type signature given)?",
options=[
 ("Num b => [a] -> b", None),
 ("[a] -> Int", "correct for the slide's use, but too specific: 1 + ... works for any Num result."),
 ("Num a => [a] -> a", "the elements are never added, so their type is unrelated to the result."),
 ("[Int] -> Int", "the elements are not used at all, so any element type works."),
 ("Num a => a -> [a]", "count takes the list and returns the number."),
],
explain="The elements x are never used, so the list is [a] for any a. The result is built from 0 and 1 +, so it can be any Num type b.",
ref="Unused things stay fully general; literals and + bring in Num. (Ch 3, Ch 7)",
check=("type", COUNT, "count")),

dict(id="H3-09", name="at least two", topic="C3", tags=["patterns"],
code="", prompt="Which pattern, used in a function definition, matches every list with at least two elements?",
options=[
 ("(x1:x2:xs)", None),
 ("[x1,x2]", "that matches lists of exactly two elements."),
 ("(x:xs)", "that matches every non-empty list, including one-element lists."),
 ("[x1,x2,xs]", "that matches lists of exactly three elements."),
 ("(x1,x2:xs)", "a comma makes a tuple pattern, not a list."),
],
explain="x1 : x2 : xs needs a first element, a second element and a (possibly empty) rest. The brackets are needed in a function definition.",
ref="[x] one element; [x,y] exactly two; (x:xs) one or more; (x1:x2:xs) two or more. (Ch 3)", check=None),

# ======================= Ch 4 List comprehensions =======================
dict(id="H4-01", name="squares but 3", topic="C4", tags=["comprehension"],
code="[x*x | x <- [1..5], x /= 3]", prompt=EV,
options=[
 ("[1,4,16,25]", None),
 ("[1,4,9,16,25]", "the guard x /= 3 drops x = 3, so 9 is missing."),
 ("[1,2,4,5]", "the output expression is x*x, not x."),
 ("[1,4,16,25,9]", "the guard removes 3; it does not move it."),
 ("[9]", "that keeps only x = 3; the guard keeps everything else."),
],
explain="x runs over 1..5; the guard throws out 3; each kept x becomes x*x.",
ref="[expr | generator, guard]. (Ch 4)", check=("eval", "", "[x*x | x <- [1..5], x /= 3]")),

dict(id="H4-02", name="two generators", topic="C4", tags=["comprehension"],
code="[(x,y) | x <- [1,2], y <- \"ab\"]", prompt=EV,
options=[
 ("[(1,'a'),(1,'b'),(2,'a'),(2,'b')]", None),
 ("[(1,'a'),(2,'a'),(1,'b'),(2,'b')]", "the LAST generator changes fastest, like an inner loop."),
 ("[(1,'a'),(2,'b')]", "that pairs them up like zip; two generators give every combination."),
 ("[(1,\"ab\"),(2,\"ab\")]", "y draws single characters from \"ab\"."),
 ("[(1,'a'),(1,'b')]", "x takes the value 2 as well."),
],
explain="Generators work like nested loops: for x = 1, y runs over 'a','b'; then x = 2.",
ref="Later generators vary fastest and can use earlier variables. (Ch 4)",
check=("eval", "", "[(x,y) | x <- [1,2], y <- \"ab\"]")),

dict(id="H4-03", name="difference", topic="C4", tags=["comprehension"],
code="difference :: [Int] -> [Int] -> [Int]\ndifference as bs = [a | a <- as, notElem a bs]\n\n-- difference [1,2,1,3] [1]", prompt="What does difference [1,2,1,3] [1] evaluate to?",
options=[
 ("[2,3]", None),
 ("[2,1,3]", "that is [1,2,1,3] \\\\ [1], which removes only the FIRST 1. notElem drops every 1."),
 ("[1,2,1,3]", "the guard removes every element that is in bs."),
 ("[1,1]", "that keeps the elements that ARE in bs."),
 ("[3]", "2 is not in [1], so it stays."),
],
explain="The guard keeps a only if it is not an element of [1], so both 1s go: [2,3].",
ref="Data.List's \\\\ removes one occurrence per element of the second list; a notElem guard removes all of them. (Ch 4)",
check=("eval", "difference :: [Int] -> [Int] -> [Int]\ndifference as bs = [a | a <- as, notElem a bs]", "difference [1,2,1,3] [1]")),

dict(id="H4-04", name="list difference \\\\", topic="C4", tags=["list-basics"],
code=r"[1,2,1,3] \\ [1]", prompt=EV,
options=[
 ("[2,1,3]", None),
 ("[2,3]", "\\\\ removes only the first occurrence of each element of the second list."),
 ("[1,2,3]", "the first 1 is the one removed, so the order is 2, 1, 3."),
 ("[1,1]", "that keeps the matches."),
 ("[2,1,3,1]", "nothing is added."),
],
explain="Data.List's \\\\ deletes, for each element of the second list, its first occurrence in the first list. One 1 goes; the second 1 stays.",
ref="(\\\\) :: Eq a => [a] -> [a] -> [a] from Data.List. (Ch 4)",
check=("eval", "", r"[1,2,1,3] \\ [1 :: Int]")),

dict(id="H4-05", name="quicksort", topic="C4", tags=["comprehension"],
code="quicksort (x:xs) =\n  quicksort [u | u <- xs, u < x] ++ [x] ++ quicksort [u | u <- xs, XXXX]\nquicksort [] = []",
prompt="What would make quicksort [3,1,3,2] evaluate to [1,2,3,3]?",
options=[
 ("u >= x", None),
 ("u > x", "elements equal to x are then in neither half, so the duplicate 3 is lost."),
 ("u < x", "that puts the small elements in both halves."),
 ("u == x", "that loses every element bigger than x."),
 ("u /= x", "that copies the smaller elements into the right half too."),
],
explain="Every element except x must go into exactly one half. With u < x on the left, the right needs u >= x, so equal elements are kept.",
ref="quicksort [u | u <- xs, u < x] ++ [x] ++ quicksort [u | u <- xs, u >= x]. (Ch 4)",
check=("fill", "quicksort :: [Int] -> [Int]\nquicksort (x:xs) =\n  quicksort [u | u <- xs, u < x] ++ [x] ++ quicksort [u | u <- xs, XXXX]\nquicksort [] = []", "quicksort [3,1,3,2]", "[1,2,3,3]")),

dict(id="H4-06", name="conc", topic="C4", tags=["comprehension"],
code="conc :: [[Int]] -> [Int]\nconc xss = [x | XXXX]", prompt="What would make conc [[8,2,3],[4],[9,7]] evaluate to [8,2,3,4,9,7]?",
options=[
 ("xs <- xss, x <- xs", None),
 ("x <- xs, xs <- xss", "a generator can only use variables bound to its LEFT; xs is not defined yet."),
 ("x <- xss", "then each x is a whole inner list, and the type is wrong."),
 ("xs <- xss, x <- [xs]", "then x is a whole inner list again."),
 ("xs <- xss, x <- xss", "the inner generator must draw from xs, not the whole list again."),
],
explain="First take each inner list xs, then each element x of it: a list comprehension version of concat.",
ref="concat :: [[a]] -> [a]. (Ch 4)",
check=("fill", "conc :: [[Int]] -> [Int]\nconc xss = [x | XXXX]", "conc [[8,2,3],[4],[9,7]]", "[8,2,3,4,9,7]")),

dict(id="H4-07", name="evens type", topic="C4", tags=["reading-signatures"],
code="evens xs = [x | x <- xs, even x]", prompt="What is the most general type of evens?",
options=[
 ("Integral a => [a] -> [a]", None),
 ("[Int] -> [Int]", "correct for Ints but too specific."),
 ("Num a => [a] -> [a]", "even needs Integral, which is stronger than Num."),
 ("Integral a => [a] -> [Bool]", "the output expression is x, not even x."),
 ("Eq a => [a] -> [a]", "even needs Integral."),
],
explain="even :: Integral a => a -> Bool, and the kept elements have the same type as the input.",
ref="even, odd, div, mod need Integral. (Ch 4, Ch 7)",
check=("type", "evens xs = [x | x <- xs, even x]", "evens")),

dict(id="H4-08", name="prime 1", topic="C4", tags=["comprehension"],
code=PRIME + "\n\n-- prime 1", prompt="What does prime 1 evaluate to?",
options=[
 ("False", None),
 ("True", "factors 1 is [1], which is not equal to [1,1]."),
 ("[1]", "prime compares lists; it returns a Bool."),
 ("an error", "factors 1 is a perfectly good list."),
 ("[1,1]", "that is what prime compares against."),
],
explain="factors 1 = [1], and [1] == [1,1] is False. So the definition correctly says 1 is not prime.",
ref="prime n = factors n == [1,n]. (Ch 4)", check=("eval", PRIME, "prime 1")),

# ======================= Ch 5 Tuples =======================
dict(id="H5-01", name="merge", topic="C5", tags=["tuples"],
code=MERGE + "\n\n-- merge [\"A\",\"B\",\"C\"] [1,2]", prompt="What does merge [\"A\",\"B\",\"C\"] [1,2] evaluate to?",
options=[
 ("[(\"A\",1),(\"B\",2)]", None),
 ("[(\"A\",1),(\"B\",2),(\"C\",0)]", "nothing is invented; when one list runs out the result ends."),
 ("[(\"A\",1),(\"B\",2),\"C\"]", "a list's elements all have the same type."),
 ("([\"A\",\"B\",\"C\"],[1,2])", "that is a pair of lists; merge makes a list of pairs."),
 ("an error", "the second base case, merge as [], handles the unequal lengths."),
],
explain="Pairs are made while both lists have elements. When [1,2] runs out, merge as [] = [] ends the list. This is zip.",
ref="merge = zip :: [a] -> [b] -> [(a,b)]; both base cases are needed. (Ch 5)",
check=("eval", MERGE, "merge [\"A\",\"B\",\"C\"] [1,2]")),

dict(id="H5-02", name="merge type", topic="C5", tags=["reading-signatures"],
code=MERGE, prompt="What is the most general type of merge (no signature given)?",
options=[
 ("[a] -> [b] -> [(a,b)]", None),
 ("[a] -> [a] -> [(a,a)]", "too specific: the two lists can hold different types."),
 ("[a] -> [b] -> ([a],[b])", "it returns a list of pairs, not a pair of lists."),
 ("[(a,b)] -> [a] -> [b]", "both arguments are plain lists."),
 ("Eq a => [a] -> [b] -> [(a,b)]", "nothing is compared, so there is no constraint."),
],
explain="Nothing is done to the elements except pairing them, so the two element types are independent.",
ref="Independent things get different type variables. (Ch 5, Ch 7)", check=("type", MERGE, "merge")),

dict(id="H5-03", name="unmerge", topic="C5", tags=["tuples"],
code=UNMERGE + "\n\n-- unmerge [(99,True),(88,False)]", prompt="What does unmerge [(99,True),(88,False)] evaluate to?",
options=[
 ("([99,88],[True,False])", None),
 ("[(99,88),(True,False)]", "the result is a pair of lists, not a list of pairs."),
 ("([99,True],[88,False])", "the first components are collected together, and the second ones together."),
 ("([99],[True])", "the where clause recurses through the whole list."),
 ("[99,88,True,False]", "a list cannot mix numbers and Bools."),
],
explain="The where pattern (as, bs) = unmerge xs takes apart the result of the recursion, then each pair's parts are added to the front. This is unzip.",
ref="unmerge = unzip :: [(a,b)] -> ([a],[b]). (Ch 5)", check=("eval", UNMERGE, "unmerge [(99,True),(88,False)]")),

dict(id="H5-04", name="fst and snd", topic="C5", tags=["tuples"],
code="snd (fst ((1,'a'), True))", prompt=EV,
options=[
 ("'a'", None),
 ("True", "fst is applied first, which throws True away."),
 ("1", "snd of (1,'a') is the second part."),
 ("(1,'a')", "snd is then applied to that pair."),
 ("an error", "fst and snd both receive pairs here."),
],
explain="fst ((1,'a'), True) = (1,'a'); snd (1,'a') = 'a'.",
ref="fst :: (a,b) -> a; snd :: (a,b) -> b. They work only on pairs. (Ch 5)",
check=("eval", "", "snd (fst ((1,'a'), True))")),

dict(id="H5-05", name="tuple or list", topic="C5", tags=["tuples"],
code="x = XXXX", prompt="Which right-hand side makes this definition compile?",
options=[
 ("(1, \"a\", True)", None),
 ("[1, \"a\", True]", "a list's elements must all have the same type."),
 ("[(1,'a'), (2,True)]", "the two pairs have different types, so they cannot share a list."),
 ("fst (1, 2, 3)", "fst works only on pairs, not triples."),
 ("(1, 2) : [3]", "the list's elements would have to be pairs, but 3 is a number."),
],
explain="A tuple has a fixed number of items, each of which may have a different type. A list holds any number of items, all of the same type.",
ref="(Int, String, Bool) is a triple; fst and snd only work on pairs. (Ch 5)",
check=("only", "x = XXXX")),

dict(id="H5-06", name="divMod pattern", topic="C5", tags=["tuples"],
code="let (q, r) = 17 `divMod` 5 in q * 10 + r", prompt=EV,
options=[
 ("32", None),
 ("23", "divMod gives (quotient, remainder) = (3, 2), so q is 3."),
 ("5", "q * 10 + r uses both parts."),
 ("(3,2)", "the let takes the pair apart; the result is a number."),
 ("17", "that is 3 * 5 + 2, not q * 10 + r."),
],
explain="17 divMod 5 = (3, 2). The tuple pattern names q = 3 and r = 2, so 3 * 10 + 2 = 32.",
ref="Tuple patterns work in let, where, arguments and generators. (Ch 5)",
check=("eval", "", "let (q, r) = 17 `divMod` 5 in q * 10 + r")),

dict(id="H5-07", name="pattern in generator", topic="C5", tags=["comprehension", "tuples"],
code="[a + b | (a, b) <- [(1,2),(3,4),(5,6)], a > 1]", prompt=EV,
options=[
 ("[7,11]", None),
 ("[3,7,11]", "the guard a > 1 drops the pair (1,2)."),
 ("[(3,4),(5,6)]", "the output expression adds the two parts."),
 ("[18]", "each pair gives its own result; they are not summed together."),
 ("[3,4,5,6]", "the output is a + b."),
],
explain="Each pair is taken apart into a and b; (1,2) fails a > 1; 3+4 = 7 and 5+6 = 11.",
ref="A tuple pattern on the left of <- takes each element apart. (Ch 5)",
check=("eval", "", "[a + b | (a, b) <- [(1,2),(3,4),(5,6)], a > 1]")),

# ======================= Ch 6 Design pattern =======================
dict(id="H6-01", name="Polya order", topic="C6", tags=["concepts"], kind="text",
code="", prompt="What are Pólya's four steps, in order?",
options=[
 ("understand the problem, devise a plan, carry out the plan, look back and reflect", None),
 ("devise a plan, understand the problem, carry out the plan, look back and reflect", "you must understand the problem before planning."),
 ("understand the problem, carry out the plan, devise a plan, look back and reflect", "the plan is devised before it is carried out."),
 ("generate, select, test, reflect", "that mixes in the generate-and-select design pattern."),
 ("understand the problem, devise a plan, look back and reflect, carry out the plan", "reflection comes last."),
],
explain="Pólya (1945): 1 understand the problem; 2 devise a plan; 3 carry out the plan; 4 look back and reflect.",
ref="Pólya's heuristic strategies, 4 steps. (Ch 6)", check=None),

dict(id="H6-02", name="Polya questions", topic="C6", tags=["concepts"], kind="text",
code="", prompt="\"Could you use a related problem, solved before?\" belongs to which of Pólya's steps?",
options=[
 ("devise a plan", None),
 ("understand the problem", "those questions are about restating it, pictures, the words used."),
 ("carry out the plan", "those questions ask whether each step is correct."),
 ("look back and reflect", "that step asks whether the result or method can be used for ANOTHER problem."),
 ("none: it is a design pattern question", "it is one of Pólya's own questions."),
],
explain="Devise a plan asks: did you use all the data, the whole condition, a related problem solved before? The slides tie this to design patterns: a pattern is a solution to a related problem.",
ref="Devise a plan ↔ design patterns. (Ch 6)", check=None),

dict(id="H6-03", name="generator role", topic="C6", tags=["concepts"], kind="text",
code="", prompt="In the generate-and-select design pattern, what does the generator do?",
options=[
 ("It constructs a large number of items that might be solutions to a search problem.", None),
 ("It keeps only the items that are solutions.", "that is the selector."),
 ("It prints the answer.", "that is main."),
 ("It proves the solution is unique.", "the pattern searches; it doesn't prove uniqueness."),
 ("It sorts the candidates.", "ordering is not its job."),
],
explain="The generator lists candidate solutions; the selector is a predicate used with filter to keep the real ones: main = print (filter selector generator).",
ref="generator :: [Candidate]; selector :: Candidate -> Bool. (Ch 6)", check=None),

dict(id="H6-04", name="generate and select", topic="C6", tags=["comprehension", "higher-order"],
code="filter (\\(a,b) -> a + b == 10) [(a,b) | a <- [1..9], b <- [a+1..9]]", prompt=EV,
options=[
 ("[(1,9),(2,8),(3,7),(4,6)]", None),
 ("[(1,9),(2,8),(3,7),(4,6),(5,5)]", "b starts at a+1, so (5,5) is never generated."),
 ("[(1,9),(2,8),(3,7),(4,6),(6,4),(7,3),(8,2),(9,1)]", "b > a, so each pair appears only once."),
 ("[(4,6)]", "filter keeps every pair that passes."),
 ("4", "filter returns the pairs, not how many there are."),
],
explain="The generator makes pairs with a < b; the selector keeps those adding up to 10.",
ref="main = print (filter selector generator). (Ch 6)",
check=("eval", "", r"filter (\(a,b) -> a + b == 10) [(a,b) | a <- [1..9], b <- [a+1..9]]")),

dict(id="H6-05", name="permutations", topic="C6", tags=["list-basics"],
code="length (permutations [1..4])", prompt=EV,
options=[
 ("24", None),
 ("16", "that is 4 × 4; each position has one fewer choice: 4 × 3 × 2 × 1."),
 ("4", "permutations gives every ordering, not the elements."),
 ("10", "that is 1 + 2 + 3 + 4."),
 ("256", "that is 4 to the power 4 (repeats allowed)."),
],
explain="A list of n different elements has n! orderings: 4! = 24. The Sakuro generator uses permutations [1..9] (362,880 candidates).",
ref="permutations :: [a] -> [[a]] from Data.List. (Ch 6)", check=("eval", "", "length (permutations [1..4])")),

dict(id="H6-06", name="look back", topic="C6", tags=["concepts"], kind="text",
code="", prompt="\"Can you use the result or method for some other problem?\" belongs to which step?",
options=[
 ("look back and reflect", None),
 ("devise a plan", "that step asks about a related problem solved BEFORE."),
 ("carry out the plan", "that step asks whether each step is correct."),
 ("understand the problem", "that step asks what you are asked to find."),
 ("generate", "that is part of the design pattern, not Pólya's steps."),
],
explain="Look back and reflect: can you check the result, check the argument, and use the result or method for some other problem?",
ref="Look back ↔ reuse the method. (Ch 6)", check=None),

# ======================= Ch 8 Higher-order functions =======================
dict(id="H8-01", name="twice", topic="C8", tags=["higher-order"],
code=TWICE + "\n\n-- twice increment 5", prompt="What does twice increment 5 evaluate to?",
options=[
 ("7", None),
 ("6", "twice applies the function two times."),
 ("10", "twice applies increment twice; it doesn't double."),
 ("25", "nothing is multiplied."),
 ("an error", "increment :: Int -> Int fits (a -> a)."),
],
explain="twice f x = f (f x), so increment (increment 5) = 7.",
ref="A higher-order function takes a function as an argument and/or returns one. (Ch 8)",
check=("eval", TWICE, "twice increment 5")),

dict(id="H8-02", name="twice type", topic="C8", tags=["reading-signatures"],
code="twice f x = f (f x)", prompt="What is the most general type of twice?",
options=[
 ("(a -> a) -> a -> a", None),
 ("(a -> b) -> a -> b", "f's result is fed back into f, so it must have the same type as its argument."),
 ("a -> a -> a", "f is a function, so it needs brackets: (a -> a)."),
 ("(a -> a) -> a", "twice also takes x."),
 ("(a -> b) -> a -> a", "the result is f (...), of f's result type, which must equal a."),
],
explain="f is applied to x and then to its own result, so f :: a -> a, x :: a, result :: a.",
ref="twice :: (a -> a) -> a -> a. (Ch 8)", check=("type", "twice f x = f (f x)", "twice")),

dict(id="H8-03", name="foldr minus", topic="C8", tags=["higher-order"],
code="foldr (-) 0 [1, 2, 3]", prompt=EV,
options=[
 ("2", None),
 ("-6", "that is ((0 - 1) - 2) - 3, folding from the left."),
 ("0", "the subtraction is nested: 1 - (2 - (3 - 0))."),
 ("6", "that would be foldr (+)."),
 ("-4", "work from the right: 3 - 0 = 3, 2 - 3 = -1, 1 - (-1) = 2."),
],
explain="foldr f z (x:xs) = f x (foldr f z xs), so it is 1 - (2 - (3 - 0)) = 1 - (2 - 3) = 1 - (-1) = 2.",
ref="foldr :: (a -> b -> b) -> b -> [a] -> b; foldr f z [] = z. (Ch 8)",
check=("eval", "", "foldr (-) 0 [1, 2, 3]")),

dict(id="H8-04", name="partial application", topic="C8", tags=["higher-order"],
code=BAND + "\n\n-- highpass 120", prompt="What does highpass 120 evaluate to?",
options=[
 ("100", None),
 ("120", "120 > high (100), so the second guard gives high."),
 ("50", "120 is not below low."),
 ("an error: bandpass needs three arguments", "highpass already supplies 50 and 100; 120 is the third."),
 ("Int -> Int", "with 120 supplied, all three arguments are there and the result is an Int."),
],
explain="highpass = bandpass 50 100 is a partial application waiting for val. highpass 120 = bandpass 50 100 120 = 100.",
ref="Currying: any function can be seen as taking one argument and returning a function for the rest. (Ch 8)",
check=("eval", BAND, "highpass 120")),

dict(id="H8-05", name="partial type", topic="C8", tags=["reading-signatures"],
code="bandpass :: Int -> Int -> Int -> Int\n\n-- bandpass 50", prompt="What is the type of bandpass 50?",
options=[
 ("Int -> Int -> Int", None),
 ("Int", "only one of the three arguments has been given."),
 ("Int -> Int", "two arguments are still missing."),
 ("(Int -> Int) -> Int", "the remaining arguments are plain Ints, not a function."),
 ("Int -> Int -> Int -> Int", "one argument has been supplied, so one arrow goes."),
],
explain="-> associates to the right: Int -> (Int -> (Int -> Int)). Supplying the first Int leaves Int -> Int -> Int.",
ref="a -> b -> c means a -> (b -> c). (Ch 8)", check=("type", BAND, "bandpass 50")),

dict(id="H8-06", name="ors", topic="C8", tags=["higher-order"],
code="ors :: [Bool] -> Bool\nors = foldr XXXX False", prompt="What would make ors [False,True,False] evaluate to True (and ors [] to False)?",
options=[
 ("(||)", None),
 ("(&&)", "that gives True only if EVERY element is True (and)."),
 ("(:)", "that would build a list, not a Bool."),
 ("not", "foldr needs a function of two arguments."),
 ("(+)", "Bools cannot be added."),
],
explain="foldr (||) False [False,True,False] = False || (True || (False || False)) = True. This is or from the Prelude.",
ref="or = foldr (||) False; any p = or . map p. (Ch 8)",
check=("fill", "ors :: [Bool] -> Bool\nors = foldr XXXX False", "(ors [False,True,False], ors [])", "(True,False)")),

dict(id="H8-07", name="anys", topic="C8", tags=["higher-order"],
code="anys :: (a -> Bool) -> [a] -> Bool\nanys p = or . XXXX", prompt="What would make anys odd [2,4,6,8] evaluate to False and anys odd [2,3] to True?",
options=[
 ("map p", None),
 ("filter p", "that keeps the odd numbers themselves, which or cannot combine."),
 ("p", "p works on one element; the list needs map."),
 ("map", "map needs the predicate first: map p."),
 ("foldr p", "p has one argument; foldr needs a two-argument function and a start value."),
],
explain="map p turns each element into a Bool, and or says whether any of them is True. This is any from the Prelude.",
ref="any p = or . map p. (Ch 8)",
check=("fill", "anys :: (a -> Bool) -> [a] -> Bool\nanys p = or . XXXX", "(anys odd [2,4,6,8::Int], anys odd [2,3::Int])", "(False,True)")),

dict(id="H8-08", name="sections", topic="C8", tags=["higher-order", "brackets"],
code="map (2^) [1, 2, 3]", prompt=EV,
options=[
 ("[2,4,8]", None),
 ("[1,4,9]", "that is map (^2): the missing argument is on the other side."),
 ("[2,4,6]", "^ is a power, not multiplication."),
 ("[3,4,5]", "^ is a power, not addition."),
 ("8", "map gives one result per element."),
],
explain="(2^) is a section waiting for its right-hand argument: (2^) x = 2 ^ x, giving 2, 4, 8.",
ref="(op x) and (x op) are sections: (2^) y = 2 ^ y, (^2) y = y ^ 2. (Ch 8)",
check=("eval", "", "map (2^) [1, 2, 3]")),

dict(id="H8-09", name="zipWith", topic="C8", tags=["higher-order"],
code="zipWith (+) [1, 2, 3] [10, 20]", prompt=EV,
options=[
 ("[11,22]", None),
 ("[11,22,3]", "zipWith stops when the shorter list runs out."),
 ("[(1,10),(2,20)]", "that is zip; zipWith applies the function to each pair."),
 ("36", "zipWith makes a list; it doesn't add everything up."),
 ("[11,21,12,22]", "elements are paired by position, not every combination."),
],
explain="zipWith f applies f to elements in the same position: 1+10, 2+20. The 3 has no partner.",
ref="zipWith :: (a -> b -> c) -> [a] -> [b] -> [c]. (Ch 8)", check=("eval", "", "zipWith (+) [1, 2, 3] [10, 20]")),

dict(id="H8-10", name="why higher-order", topic="C8", tags=["concepts"], kind="text",
code="", prompt="Which benefits of higher-order functions does Lecture 8 list?",
options=[
 ("reusability, maintainability and readability", None),
 ("speed, memory use and parallelism", "these are not the benefits on the slide."),
 ("type safety, laziness and purity", "these are language properties, not the listed benefits."),
 ("encapsulation, inheritance and polymorphism", "those are object-oriented ideas."),
 ("fewer bugs, types as structure and productivity", "those are the Ch 18 benefits of FP in finance."),
],
explain="Recurring patterns become one function (reusability); improving it improves every use (maintainability); code is more concise (readability).",
ref="HOFs: reusability, maintainability, readability. (Ch 8)", check=None),

# ======================= Ch 9 Conditionals =======================
dict(id="H9-01", name="absolute type", topic="C9", tags=["reading-signatures"],
code=ABSOLUTE, prompt="What is the most general type of absolute?",
options=[
 ("(Num a, Ord a) => a -> a", None),
 ("Num a => a -> a", ">= needs Ord as well."),
 ("Ord a => a -> a", "negation and the literal 0 need Num as well."),
 ("Int -> Int", "too specific."),
 ("(Num a, Ord a) => a -> Bool", "the result is n or -n, not the test."),
],
explain="n >= 0 needs Ord; 0 and -n need Num; both branches have n's type. Several constraints go in brackets before =>.",
ref="absolute :: (Num a, Ord a) => a -> a. (Ch 9)", check=("type", ABSOLUTE, "absolute")),

dict(id="H9-02", name="case", topic="C9", tags=["conditionals"],
code=PIANO + "\n\n-- piano 9", prompt="What does piano 9 evaluate to?",
options=[
 ("\"ERROR\"", None),
 ("\"Clavinet\"", "that is piano 8."),
 ("an exception: no case for 9", "the wildcard _ matches anything left over."),
 ("\"\"", "the _ branch gives \"ERROR\"."),
 ("Nothing", "piano returns a String, not a Maybe."),
],
explain="No numbered alternative matches 9, so the wildcard alternative _ -> \"ERROR\" is chosen.",
ref="case e of p1 -> r1; ...; _ -> default. (Ch 9)", check=("eval", PIANO, "piano 9")),

dict(id="H9-03", name="first match wins", topic="C9", tags=["conditionals", "patterns"],
code="g :: Int -> String\ng n = case n of\n  _ -> \"any\"\n  1 -> \"one\"\n\n-- g 1", prompt="What does g 1 evaluate to?",
options=[
 ("\"any\"", None),
 ("\"one\"", "alternatives are tried top to bottom, and _ matches first."),
 ("an error: overlapping patterns", "GHC only warns; the program runs."),
 ("[\"any\",\"one\"]", "case picks exactly one alternative."),
 ("\"\"", "the first alternative's result is used."),
],
explain="Patterns are tried in order and the first match wins. The wildcard matches everything, so the 1 alternative is never reached.",
ref="Put the wildcard LAST. (Ch 9)",
check=("eval", "g :: Int -> String\ng n = case n of\n  _ -> \"any\"\n  1 -> \"one\"", "g 1")),

dict(id="H9-04", name="if needs else", topic="C9", tags=["conditionals"],
code="sign x = XXXX", prompt="Which right-hand side makes this definition compile?",
options=[
 ("if x > 0 then \"pos\" else \"not pos\"", None),
 ("if x > 0 then \"pos\"", "if is an expression, so the else branch is compulsory."),
 ("if x > 0 then \"pos\" else 0", "both branches must have the same type."),
 ("if x > 0 \"pos\" else \"not pos\"", "then is missing."),
 ("if x > 0 then \"pos\" else if x < 0 then \"neg\"", "the inner if has no else."),
],
explain="A conditional expression always gives a value, so it needs both then and else, and the two branches must have the same type.",
ref="if b then e1 else e2: e1 and e2 have the same type. (Ch 9)", check=("only", "sign x = XXXX")),

dict(id="H9-05", name="days", topic="C9", tags=["conditionals"],
code=DAYS + "\n\n-- map days [2, 9, 12]", prompt="What does map days [2, 9, 12] evaluate to?",
options=[
 ("[28,30,31]", None),
 ("[28,30,30]", "12 is not in the list of 30-day months, so it reaches _ -> 31."),
 ("[29,30,31]", "the case gives 28 for February."),
 ("[31,31,31]", "2 and 9 have their own alternatives."),
 ("[28,31,31]", "9 (September) has 30 days."),
],
explain="2 -> 28, 9 -> 30, and 12 falls through to the wildcard, 31.",
ref="\"Thirty days hath September, April, June and November...\" (Ch 9)", check=("eval", DAYS, "map days [2, 9, 12]")),

dict(id="H9-06", name="case on lookup", topic="C9", tags=["conditionals"],
code="case lookup 2 [(1,\"a\"),(2,\"b\")] of\n  Nothing -> \"?\"\n  Just s  -> s", prompt=EV,
options=[
 ("\"b\"", None),
 ("Just \"b\"", "the Just s pattern takes the value out of the Just."),
 ("\"?\"", "2 is a key in the list, so lookup gives Just \"b\"."),
 ("\"a\"", "lookup finds the pair whose FIRST part is 2."),
 ("2", "lookup returns the value, not the key."),
],
explain="lookup 2 gives Just \"b\"; the case matches Just s with s = \"b\".",
ref="lookup :: Eq a => a -> [(a,b)] -> Maybe b. (Ch 9)",
check=("eval", "", "case lookup 2 [(1,\"a\"),(2,\"b\")] of { Nothing -> \"?\"; Just s -> s }")),

dict(id="H9-07", name="ph", topic="C9", tags=["conditionals"],
code="ph :: Int -> String\nph n = if n < 7 then \"acidic\" else if n > 7 then \"alkaline\" else \"neutral\"\n\n-- ph 7", prompt="What does ph 7 evaluate to?",
options=[
 ("\"neutral\"", None),
 ("\"acidic\"", "7 < 7 is False."),
 ("\"alkaline\"", "7 > 7 is False."),
 ("an error", "the final else covers the remaining case."),
 ("\"acidic alkaline neutral\"", "only one branch is chosen."),
],
explain="Neither 7 < 7 nor 7 > 7 holds, so the last else gives \"neutral\".",
ref="Nested if ... else if ... else. (Ch 9)",
check=("eval", "ph :: Int -> String\nph n = if n < 7 then \"acidic\" else if n > 7 then \"alkaline\" else \"neutral\"", "ph 7")),

dict(id="H9-08", name="nub", topic="C9", tags=["list-basics"],
code="nub [3, 1, 3, 2, 1]", prompt=EV,
options=[
 ("[3,1,2]", None),
 ("[1,2,3]", "nub keeps the first occurrences in their original order; it does not sort."),
 ("[2]", "nub keeps one copy of each, not only the unrepeated ones."),
 ("[3,1,3,2,1]", "nub removes repeats."),
 ("3", "nub returns a list."),
],
explain="nub keeps the first occurrence of each element: 3, 1, then 2. The light-show teaser uses it to test that digits are all different.",
ref="nub :: Eq a => [a] -> [a] from Data.List. (Ch 9)", check=("eval", "", "nub [3, 1, 3, 2, 1]")),

# ======================= Ch 11 Data types =======================
dict(id="H11-01", name="area", topic="C11", tags=["data-types"],
code=SHAPE + "\n\n-- area (Rectangle 3 4)", prompt="What does area (Rectangle 3 4) evaluate to?",
options=[
 ("12.0", None),
 ("7.0", "the rectangle equation multiplies h and w."),
 ("Rectangle 12.0", "area returns a Float, not a Shape."),
 ("28.274334", "that is pi * 3 * 3, the Circle equation."),
 ("an error", "Rectangle has two Float fields, both given."),
],
explain="Pattern matching picks the Rectangle equation with h = 3, w = 4: 3 * 4 = 12.0 (a Float).",
ref="Pattern matching on constructors gets at their components. (Ch 11)", check=("eval", SHAPE, "area (Rectangle 3 4)")),

dict(id="H11-02", name="legal data", topic="C11", tags=["data-types"],
code="XXXX", prompt="Which declaration compiles?",
options=[
 ("data Colour = Red | Green | Blue", None),
 ("data colour = Red | Green | Blue", "the type name must begin with a capital letter."),
 ("data Colour = red | green | blue", "constructor names must begin with a capital letter."),
 ("data Colour = Red | Green; data Light = Red | Amber", "a constructor can only be part of one data type."),
 ("data Colour = Red | Green | Red", "the same constructor cannot appear twice."),
],
explain="Both the type and its constructors start with capitals, and each constructor belongs to only one data type.",
ref="data T = C1 | C2 ... deriving (Eq, Ord, Show). (Ch 11)", check=("only", "XXXX")),

dict(id="H11-03", name="no Show", topic="C11", tags=["data-types", "classes"], kind="text",
code="data Colour = Red | Green | Blue\n\n-- show Red", prompt="What happens with show Red?",
options=[
 ("It is rejected: Colour has no Show instance, because nothing was derived.", None),
 ("It gives \"Red\".", "it would, with deriving Show."),
 ("It gives \"0\".", "constructors are not numbers."),
 ("It crashes at runtime.", "the type checker rejects it before the program runs."),
 ("It gives \"Colour\".", "show prints the value, not the type, and only with a Show instance."),
],
explain="Values of a data type are only printable once the type is an instance of Show, usually with deriving Show. Without it, the compiler reports that there is no Show instance for Colour.",
ref="deriving Show / Eq / Ord makes the type an instance of those classes. (Ch 11)",
check=("err", "data Colour = Red | Green | Blue", "show Red", "No instance for (Show Colour)")),

dict(id="H11-04", name="derived Ord", topic="C11", tags=["data-types", "classes"],
code="data Colour = Red | Green | Blue deriving (Eq, Ord, Show)\n\n-- (Blue > Red, maximum [Green, Red])", prompt="What does (Blue > Red, maximum [Green, Red]) evaluate to?",
options=[
 ("(True,Green)", None),
 ("(False,Green)", "a derived Ord puts constructors in the order they are written: Red < Green < Blue."),
 ("(True,Red)", "Green comes after Red, so it is the larger."),
 ("(False,Red)", "both parts are reversed."),
 ("an error", "Ord is derived, so > and maximum work."),
],
explain="Derived Ord orders constructors as they appear in the declaration, so Red < Green < Blue.",
ref="deriving (Eq, Ord, Show). (Ch 11)",
check=("eval", "data Colour = Red | Green | Blue deriving (Eq, Ord, Show)", "(Blue > Red, maximum [Green, Red])")),

dict(id="H11-05", name="tree size", topic="C11", tags=["data-types", "recursion"],
code=TREE + "\n\n-- size t", prompt="What does size t evaluate to?",
options=[
 ("5", None),
 ("3", "the right subtree has three nodes of its own (19, 16, 37)."),
 ("6", "Leaf counts 0, not 1."),
 ("94", "that is the sum of the values; size counts nodes."),
 ("11", "Leaves are not counted."),
],
explain="Nodes 14, 8, 19, 16, 37: five Nodes. Each Leaf adds 0.",
ref="data Tree a = Leaf | Node (Tree a) a (Tree a). (Ch 11)", check=("eval", TREE, "size t")),

dict(id="H11-06", name="flatten tree", topic="C11", tags=["data-types", "recursion"],
code=TREE + "\n\n-- flatten t", prompt="What does flatten t evaluate to?",
options=[
 ("[8,14,16,19,37]", None),
 ("[14,8,19,16,37]", "flatten puts the left subtree BEFORE the node's value."),
 ("[8,16,37,19,14]", "the value goes between the two subtrees, not after them."),
 ("[14,8,16,19,37]", "the left subtree [8] comes first."),
 ("[37,19,16,14,8]", "nothing reverses the order."),
],
explain="flatten l ++ [x] ++ flatten r visits left, node, right (in order): [8] ++ [14] ++ [16,19,37].",
ref="In-order: flatten l ++ [x] ++ flatten r. (Ch 11)", check=("eval", TREE, "flatten t")),

dict(id="H11-07", name="transpose", topic="C11", tags=["list-basics"],
code="transpose [[1,2,3],[4,5,6]]", prompt=EV,
options=[
 ("[[1,4],[2,5],[3,6]]", None),
 ("[[1,2,3],[4,5,6]]", "transpose turns rows into columns."),
 ("[[4,5,6],[1,2,3]]", "that reverses the rows."),
 ("[1,4,2,5,3,6]", "the result is still a list of lists."),
 ("[[1,4,2],[5,3,6]]", "each new row is one column of the old one."),
],
explain="The first new row is the first column (1,4), then (2,5), then (3,6). The patchwork teaser uses it to get the columns of a blanket.",
ref="transpose :: [[a]] -> [[a]] from Data.List. (Ch 11)", check=("eval", "", "transpose [[1,2,3],[4,5,6]]")),

dict(id="H11-08", name="group", topic="C11", tags=["list-basics"],
code="group \"RROOORR\"", prompt=EV,
options=[
 ("[\"RR\",\"OOO\",\"RR\"]", None),
 ("[\"RRRR\",\"OOO\"]", "group only joins ADJACENT equal elements."),
 ("[\"R\",\"O\"]", "group keeps every element, in runs."),
 ("[2,3,2]", "group returns the runs themselves, not their lengths."),
 ("[\"RROOORR\"]", "a new group starts whenever the element changes."),
],
explain="group splits a list into runs of adjacent equal elements. The teaser keeps the red runs and checks their lengths.",
ref="group :: Eq a => [a] -> [[a]] from Data.List. (Ch 11)", check=("eval", "", "group \"RROOORR\"")),

dict(id="H11-09", name="splitAt", topic="C11", tags=["list-basics", "tuples"],
code="splitAt 4 \"GDAFCEHB\"", prompt=EV,
options=[
 ("(\"GDAF\",\"CEHB\")", None),
 ("[\"GDAF\",\"CEHB\"]", "splitAt returns a pair, not a list."),
 ("(\"GDA\",\"FCEHB\")", "the first part has exactly 4 elements."),
 ("\"GDAF\"", "that is take 4; splitAt also returns the rest."),
 ("('F','C')", "it splits the list, not picking elements."),
],
explain="splitAt n xs = (take n xs, drop n xs). The teaser splits the 8 rows into a top and a bottom half.",
ref="splitAt :: Int -> [a] -> ([a],[a]). (Ch 11)", check=("eval", "", "splitAt 4 \"GDAFCEHB\"")),

# ======================= Ch 12 Type classes =======================
dict(id="H12-01", name="overloading", topic="C12", tags=["classes"], kind="text",
code="", prompt="How does Lecture 12 describe overloading?",
options=[
 ("The same name stands for different implementations, and the compiler picks one from the types of the arguments.", None),
 ("A function is applied to fewer arguments than it takes.", "that is partial application (Ch 8)."),
 ("A type variable stands for any type at all.", "that is parametric polymorphism: one implementation for every type."),
 ("A function calls itself.", "that is recursion."),
 ("Several constructors belong to one data type.", "that is a data type with alternatives (Ch 11)."),
],
explain="Overloading is a form of polymorphism in which one function name or operator represents different implementations, chosen by type. Type classes are one way to support it.",
ref="class declares the overloaded names; instance gives each type's implementation. (Ch 12)", check=None),

dict(id="H12-02", name="serialize", topic="C12", tags=["classes"],
code=SER + "\n\n-- serialize True", prompt="What does serialize True evaluate to?",
options=[
 ("\"true\"", None),
 ("True", "serialize turns a value INTO a String."),
 ("\"True\"", "this instance writes lower-case \"true\", not show True."),
 ("[\"true\"]", "a single Bool becomes a single String."),
 ("an ambiguity error", "the argument True fixes the instance to Bool."),
],
explain="The Bool instance's equation serialize True = \"true\" is used, because the argument has type Bool.",
ref="class Serializable a where serialize :: a -> String; deserialize :: String -> a. (Ch 12)",
check=("eval", SER, "serialize True")),

dict(id="H12-03", name="deserialize annotation", topic="C12", tags=["classes"],
code=SER + "\n\nb = XXXX", prompt="Which right-hand side makes the definition of b compile?",
options=[
 ("deserialize \"true\" :: Bool", None),
 ("deserialize \"true\"", "nothing says which instance's deserialize to use, so the type is ambiguous."),
 ("deserialize True", "deserialize takes a String."),
 ("serialize \"true\" :: Bool", "serialize returns a String, and there is no instance for String here."),
 ("(deserialize :: Bool) \"true\"", "deserialize is a function, so it cannot have type Bool."),
],
explain="deserialize :: String -> a returns a type that the argument doesn't fix. The annotation :: Bool tells the compiler which instance to use (the slide does it with deserializedBool :: Bool).",
ref="Fix a return-type-overloaded result with a type annotation. (Ch 12)", check=("only", SER + "\n\nb = XXXX")),

dict(id="H12-04", name="list instance", topic="C12", tags=["classes"],
code=SERLIST + "\n\n-- serialize [True, False]", prompt="What does serialize [True, False] evaluate to (as GHCi prints it)?",
options=[
 ("\"[\\\"true\\\",\\\"false\\\"]\"", None),
 ("\"[true,false]\"", "show of a list of Strings keeps each String's quotes."),
 ("[\"true\",\"false\"]", "the list instance shows that list, so the result is one String."),
 ("\"[True,False]\"", "each element is serialized first, giving lower-case strings."),
 ("\"truefalse\"", "show puts brackets and commas around the list."),
],
explain="map serialize gives [\"true\",\"false\"]; show turns that into the String [\"true\",\"false\"], quotes included. GHCi shows a String in quotes and escapes the inner quotes.",
ref="instance (Serializable a) => Serializable [a]: lists are serializable when their elements are. (Ch 12)",
check=("eval", SERLIST, "serialize [True, False]")),

dict(id="H12-05", name="constrained instance", topic="C12", tags=["classes"], kind="text",
code="instance (Serializable a) => Serializable [a] where ...", prompt="What does the instance head say?",
options=[
 ("A list is serializable whenever its elements are serializable.", None),
 ("Every type is serializable.", "only lists, and only when their elements are."),
 ("Only lists of Bool are serializable.", "a is any type with a Serializable instance."),
 ("Serializable is a subclass of lists.", "classes are not subclasses of types."),
 ("A serializable value can be turned into a list.", "it says when a list type is an instance."),
],
explain="The context (Serializable a) => is a condition: [a] is an instance provided a is. That is why [Bool] works: Bool has an instance.",
ref="instance (C a) => C [a]. (Ch 12)", check=None),

dict(id="H12-06", name="threeOrFour", topic="C12", tags=["classes"],
code=THREE + "\n\n-- (threeOrFour (4 :: Int), threeOrFour '5')", prompt="What does this evaluate to?",
options=[
 ("(True,False)", None),
 ("(False,False)", "the Int instance tests x == 3 || x == 4, and 4 matches."),
 ("(True,True)", "the Char instance only accepts '3' and '4'."),
 ("an error: threeOrFour cannot take a Char", "there is a Char instance."),
 ("(4,'5')", "threeOrFour returns a Bool."),
],
explain="The Int instance is used for 4 (True) and the Char instance for '5' (False): one name, two implementations.",
ref="One class method, one implementation per instance. (Ch 12)",
check=("eval", THREE, "(threeOrFour (4 :: Int), threeOrFour '5')")),

dict(id="H12-07", name="class in a type", topic="C12", tags=["classes", "reading-signatures"],
code=THREE + "\n\nboth x y = threeOrFour x && threeOrFour y", prompt="What is the most general type of both?",
options=[
 ("(ThreeOrFour a, ThreeOrFour b) => a -> b -> Bool", None),
 ("ThreeOrFour a => a -> a -> Bool", "too specific: x and y are never compared, so their types can differ."),
 ("a -> b -> Bool", "calling threeOrFour needs the ThreeOrFour constraint."),
 ("Int -> Char -> Bool", "too specific."),
 ("(ThreeOrFour a, ThreeOrFour b) => a -> b -> (Bool, Bool)", "&& combines the two answers into one Bool."),
],
explain="Each argument is passed to threeOrFour separately, so each needs its own ThreeOrFour constraint, and they can be different types.",
ref="Using a class method on a value adds that class constraint. (Ch 12)", check=("type", THREE + "\n\nboth x y = threeOrFour x && threeOrFour y", "both")),

dict(id="H12-08", name="squares", topic="C12", tags=["numbers"],
code=SQUARES + "\n\n-- squares 10", prompt="What does squares 10 evaluate to?",
options=[
 ("(9,16)", None),
 ("(3,4)", "f and c are squared before being returned."),
 ("(100,100)", "squares returns the squares on either side of n, not n squared."),
 ("(9,9)", "ceiling of sqrt 10 is 4."),
 ("an error: sqrt needs a Float", "fromIntegral converts n first."),
],
explain="sqrt 10 ≈ 3.16, floor = 3, ceiling = 4, so (3*3, 4*4) = (9,16). fromIntegral is needed because Haskell never converts numbers on its own.",
ref="sqrt (fromIntegral n); floor and ceiling round down and up. (Ch 12)", check=("eval", SQUARES, "squares 10")),

dict(id="H12-09", name="instance syntax", topic="C12", tags=["classes"],
code="class Describe a where\n  describe :: a -> String\n\nXXXX", prompt="Which declaration compiles?",
options=[
 ("instance Describe Bool where describe b = if b then \"yes\" else \"no\"", None),
 ("instance Describe Bool where describe :: Bool -> Bool", "describe must return a String, and the instance needs an equation."),
 ("instance Describe where describe b = show b", "the instance must name the type it is for."),
 ("class Describe Bool where describe b = \"yes\"", "class declares the class; instance gives an implementation."),
 ("instance describe Bool where describe b = \"yes\"", "class names start with a capital letter."),
],
explain="instance ClassName Type where gives the type's implementation of each method.",
ref="class C a where m :: a -> T; instance C Type where m x = ... (Ch 12)",
check=("only", "class Describe a where\n  describe :: a -> String\n\nXXXX")),

# ======================= Ch 13 Arrays =======================
dict(id="H13-01", name="array access", topic="C13", tags=["arrays"],
code=SQARR + "\n\n-- squares ! 7", prompt="What does squares ! 7 evaluate to?",
options=[
 ("49", None),
 ("64", "indices start at 0 here, and index 7 holds 7*7."),
 ("7", "the array maps i to i*i."),
 ("36", "that is index 6."),
 ("Just 49", "(!) returns the value itself."),
],
explain="The association list pairs each index i in 0..9 with i*i, so index 7 holds 49.",
ref="array :: Ix i => (i,i) -> [(i,v)] -> Array i v; (!) :: Ix i => Array i v -> i -> v. (Ch 13)",
check=("eval", SQARR, "squares ! 7")),

dict(id="H13-02", name="out of bounds", topic="C13", tags=["arrays"], kind="text",
code=SQARR + "\n\n-- squares ! 10", prompt="What happens when squares ! 10 is evaluated?",
options=[
 ("It crashes: 10 is outside the bounds (0,9).", None),
 ("It gives 100.", "only indices 0 to 9 exist."),
 ("It gives 0.", "there is no default value."),
 ("It gives Nothing.", "(!) does not return a Maybe."),
 ("It is rejected at compile time.", "bounds are only checked when the program runs."),
],
explain="The bounds (0,9) are part of the array; asking for index 10 raises an array-index error at runtime.",
ref="An array is a function from a finite range of indices. (Ch 13)", check=("crash", SQARR, "squares ! 10")),

dict(id="H13-03", name="monolithic", topic="C13", tags=["arrays"], kind="text",
code="", prompt="What is a monolithic array?",
options=[
 ("One built all at once, from a pair of bounds and an association list of index-value pairs.", None),
 ("One built by starting with an empty array and changing copies of it.", "that is the incremental approach."),
 ("One whose elements can be updated in place.", "Haskell's arrays are not updated in place."),
 ("One that can only hold numbers.", "an Array i v can hold any type v."),
 ("One stored as a linked list.", "it is an array with constant-time indexing."),
],
explain="Lecture 13 contrasts incremental arrays (copy and change) with monolithic ones, created at once with array bounds assocs.",
ref="array (lo,hi) [(i, v) | i <- ...]. (Ch 13)", check=None),

dict(id="H13-04", name="nfib2", topic="C13", tags=["arrays", "recursion"],
code=NFIB + "\n\n-- nfib2 5", prompt="What does nfib2 5 evaluate to?",
options=[
 ("15", None),
 ("8", "that is the 6th Fibonacci number; nfib adds 1 at each step too."),
 ("9", "that is nfib2 4."),
 ("5", "a!5 is built from a!4 and a!3."),
 ("101", "a has bounds (0,100); the answer is the element at 5."),
],
explain="a!0 = a!1 = 1, a!2 = 1+1+1 = 3, a!3 = 1+3+1 = 5, a!4 = 1+5+3 = 9, a!5 = 1+9+5 = 15.",
ref="An array defined in terms of itself works because its elements are evaluated lazily. (Ch 13)",
check=("eval", NFIB, "nfib2 5")),

dict(id="H13-05", name="range of pairs", topic="C13", tags=["arrays"],
code="range ((0,0),(1,2))", prompt=EV,
options=[
 ("[(0,0),(0,1),(0,2),(1,0),(1,1),(1,2)]", None),
 ("[(0,0),(1,1)]", "range lists every index between the bounds."),
 ("[(0,0),(1,0),(0,1),(1,1),(0,2),(1,2)]", "the second component changes fastest."),
 ("[(0,0),(1,2)]", "those are just the two bounds."),
 ("[0,1,2]", "the bounds are pairs, so the indices are pairs."),
],
explain="For pair bounds, range gives every (i,j) with 0 ≤ i ≤ 1 and 0 ≤ j ≤ 2, in row order. The memo table uses this for its 2D index.",
ref="range :: Ix i => (i,i) -> [i]. (Ch 13)", check=("eval", "", "range ((0,0),(1,2)) :: [(Int,Int)]")),

dict(id="H13-06", name="bounds", topic="C13", tags=["arrays"],
code=SQARR + "\n\n-- bounds squares", prompt="What does bounds squares evaluate to?",
options=[
 ("(0,9)", None),
 ("(0,81)", "bounds gives the lowest and highest INDEX, not values."),
 ("10", "bounds returns a pair."),
 ("[0,1,2,3,4,5,6,7,8,9]", "that is range (bounds squares)."),
 ("(1,10)", "the array was created with bounds (0,9)."),
],
explain="bounds returns the pair of bounds the array was created with.",
ref="bounds :: Array i e -> (i,i). (Ch 13)", check=("eval", SQARR, "bounds squares")),

dict(id="H13-07", name="tabulate type", topic="C13", tags=["arrays", "reading-signatures"],
code="tabulate f bnds = array bnds [(x, f x) | x <- range bnds]", prompt="What is the most general type of tabulate?",
options=[
 ("Ix a => (a -> e) -> (a, a) -> Array a e", None),
 ("(a -> e) -> (a, a) -> Array a e", "range and array need the Ix constraint."),
 ("Ix a => (a -> e) -> [a] -> Array a e", "bnds is a pair of bounds, not a list."),
 ("Ix a => (a -> a) -> (a, a) -> Array a a", "too specific: f's result need not be an index."),
 ("Ix a => a -> e -> (a, a) -> Array a e", "f is one argument that is a function, so it needs brackets."),
],
explain="Every index x is paired with f x, so f :: a -> e; bnds is a pair of indices; range and array need Ix.",
ref="tabulate turns a function into a lazily filled array: memoisation. (Ch 13)",
check=("type", "tabulate f bnds = array bnds [(x, f x) | x <- range bnds]", "tabulate")),

dict(id="H13-08", name="why fast", topic="C13", tags=["arrays", "laziness"], kind="text",
code="", prompt="Why is nfib2 (the array version) so much faster than nfib1 (plain recursion)?",
options=[
 ("Each array element is computed at most once and then looked up, instead of being recomputed.", None),
 ("Arrays use machine integers, which are faster.", "both versions use Int."),
 ("nfib2 runs in parallel.", "nothing is sparked."),
 ("nfib2 computes a different, smaller function.", "they compute the same numbers."),
 ("The compiler unrolls the recursion in nfib1.", "nfib1 stays exponential."),
],
explain="nfib1 recomputes the same calls exponentially often. In nfib2 each element of a is a lazy expression that, once evaluated, is reused by every later element.",
ref="Lazy arrays give memo tables. (Ch 13)", check=None),

# ======================= Ch 14 Lazy evaluation =======================
dict(id="H14-01", name="definition", topic="C14", tags=["laziness"], kind="text",
code="", prompt="How does Lecture 14 define lazy evaluation?",
options=[
 ("Arguments of functions and constructors are evaluated only when necessary to give a result, and only as far as necessary.", None),
 ("Every argument is evaluated before the function is called.", "that is strict (eager) evaluation."),
 ("Expressions are evaluated in parallel on idle processors.", "that is parallelism (Ch 17)."),
 ("Only constructor arguments are delayed; function arguments are evaluated first.", "both are delayed."),
 ("The programmer marks which expressions to delay.", "a lazy language does it for every argument."),
],
explain="A lazy functional language evaluates the arguments of functions and constructors only when necessary to give a result, and then only as far as necessary.",
ref="Lazy evaluation → producer/consumer behaviour (coroutines). (Ch 14)", check=None),

dict(id="H14-02", name="Turner's sieve", topic="C14", tags=["laziness"],
code=SIEVE + "\n\n-- take 5 primes", prompt="What does take 5 primes evaluate to?",
options=[
 ("[2,3,5,7,11]", None),
 ("[2,3,5,7,9]", "9 is removed when p = 3."),
 ("[1,2,3,5,7]", "the sieve starts at 2."),
 ("it never finishes", "take 5 only demands five elements of the infinite list."),
 ("[2,4,6,8,10]", "multiples of 2 are removed, not kept."),
],
explain="primes is infinite, but take 5 forces only the first five elements, so evaluation stops.",
ref="Turner's sieve is a trial-division sieve, not a Sieve of Eratosthenes. (Ch 14)",
check=("eval", SIEVE, "take 5 primes")),

dict(id="H14-03", name="not Eratosthenes", topic="C14", tags=["laziness"], kind="text",
code="", prompt="What do the slides say kind of sieve Turner's sieve is?",
options=[
 ("A trial-division sieve, not a Sieve of Eratosthenes.", None),
 ("A Sieve of Eratosthenes.", "the slide says explicitly that it is NOT one."),
 ("A parallel sieve.", "nothing is sparked."),
 ("A finite sieve up to a fixed limit.", "it produces an infinite list."),
 ("A sieve that uses an array.", "it filters lists with a comprehension."),
],
explain="Each prime p filters the rest of the list by testing x mod p > 0, i.e. trial division of every remaining number.",
ref="sieve (p:xs) = p : sieve [x | x <- xs, x mod p > 0]. (Ch 14)", check=None),

dict(id="H14-04", name="head of infinite", topic="C14", tags=["laziness"],
code="head (filter even [1..])", prompt=EV,
options=[
 ("2", None),
 ("it never finishes", "head needs only the first element that passes, which is 2."),
 ("[2,4,6,...]", "head gives one element."),
 ("1", "1 is odd, so filter drops it."),
 ("an error: infinite list", "infinite lists are fine as long as only part is used."),
],
explain="filter produces its output only as fast as head consumes it. As soon as 2 appears, head returns. This is why main uses head (filter selector generator) in the sakuro benchmark.",
ref="Producer/consumer: the consumer drives how much is produced. (Ch 14)",
check=("eval", "", "head (filter even [1..])")),

dict(id="H14-05", name="unused argument", topic="C14", tags=["laziness"],
code="fst (1, undefined)", prompt=EV,
options=[
 ("1", None),
 ("an exception: undefined", "fst never looks at the second component, so undefined is never evaluated."),
 ("(1,undefined)", "fst returns the first component."),
 ("undefined", "the first component is 1."),
 ("it never finishes", "nothing loops."),
],
explain="Constructor arguments are evaluated only when needed. The pair's second part is never needed, so its error never happens.",
ref="Only as far as necessary. (Ch 14)", check=("eval", "", "fst (1, undefined)")),

dict(id="H14-06", name="length of undefineds", topic="C14", tags=["laziness"],
code="length [undefined, undefined]", prompt=EV,
options=[
 ("2", None),
 ("an exception: undefined", "length counts the elements without evaluating them."),
 ("0", "the list has two elements."),
 ("it never finishes", "the list is finite."),
 ("[2]", "length returns an Int."),
],
explain="length walks the list's structure only; the elements themselves are never needed.",
ref="Evaluated only as far as necessary. (Ch 14)", check=("eval", "", "length [undefined, undefined]")),

dict(id="H14-07", name="sakuro speed", topic="C14", tags=["laziness"], kind="text",
code="", prompt="With main = print (head (filter selector generator)), why does the first sakuro puzzle run much faster than the second?",
options=[
 ("Its answer comes early in the list of permutations (0.36% in), and laziness stops there.", None),
 ("Its selector has fewer conditions.", "both selectors have seven conditions; the position of the answer is what matters."),
 ("The first puzzle has fewer permutations.", "both search permutations of [1..9]: 362,880 each."),
 ("The second puzzle is run in parallel.", "neither is."),
 ("The first puzzle's answer is unique.", "uniqueness is not the reason."),
],
explain="The generator produces permutations only as fast as the selector consumes them. The first answer is found after 1,321 of 362,880 permutations; the second after 357,629 (98.5%).",
ref="Lazy generators stop as soon as the consumer is satisfied. (Ch 14)", check=None),

dict(id="H14-08", name="takeWhile", topic="C14", tags=["laziness"],
code="takeWhile (< 10) (map (*2) [1..])", prompt=EV,
options=[
 ("[2,4,6,8]", None),
 ("[2,4,6,8,10]", "10 < 10 is False, so takeWhile stops before it."),
 ("[1,2,3,4]", "map (*2) doubles each number first."),
 ("it never finishes", "takeWhile stops at the first element that fails."),
 ("[2,4,6,8,12,14,16,18]", "takeWhile stops at the first failure; it doesn't skip."),
],
explain="map (*2) [1..] is infinite, but takeWhile demands elements only until one fails the test.",
ref="No limit needs to appear in the producer: limits need not appear in interfaces. (Ch 14)",
check=("eval", "", "takeWhile (< 10) (map (*2) [1..])")),

dict(id="H14-09", name="choices", topic="C14", tags=["comprehension"],
code=PERMS + "\n\n-- choices [1,2,3]", prompt="What does choices [1,2,3] evaluate to?",
options=[
 ("[(1,[2,3]),(2,[1,3]),(3,[1,2])]", None),
 ("[(1,[2,3]),(2,[3]),(3,[])]", "each choice keeps ALL the other elements: x is put back in front of ys."),
 ("[1,2,3]", "choices pairs each element with the rest."),
 ("[(1,[2,3])]", "the comprehension adds a choice for every other element too."),
 ("[(3,[1,2]),(2,[1,3]),(1,[2,3])]", "the first element's choice comes first."),
],
explain="choices picks each element in turn, paired with the list of the others. perms uses it to build permutations.",
ref="perms (x:xs) = [y:p | (y,ys) <- choices (x:xs), p <- perms ys]. (Ch 14)",
check=("eval", PERMS, "choices [1,2,3]")),

dict(id="H14-10", name="perms", topic="C14", tags=["comprehension", "recursion"],
code=PERMS + "\n\n-- perms \"abc\"", prompt="What does perms \"abc\" evaluate to?",
options=[
 ("[\"abc\",\"acb\",\"bac\",\"bca\",\"cab\",\"cba\"]", None),
 ("[\"abc\",\"bca\",\"cab\"]", "those are only the rotations."),
 ("[\"abc\",\"acb\",\"bac\",\"bca\",\"cba\",\"cab\"]", "for first letter c, choices gives (c,\"ab\"), so \"cab\" comes before \"cba\"."),
 ("[\"abc\"]", "every ordering is produced."),
 ("[\"a\",\"b\",\"c\"]", "perms makes whole orderings, not single letters."),
],
explain="For each choice of first letter (a, b, c), the rest is permuted: abc, acb; bac, bca; cab, cba.",
ref="perms :: [a] -> [[a]]. (Ch 14)", check=("eval", PERMS, "perms \"abc\"")),

# ======================= Ch 15 Monads =======================
dict(id="H15-01", name="safeDiv", topic="C15", tags=["monads"],
code=SAFE.split("\n\ndivide")[0] + "\n\n-- (safeDiv 7 2, safeDiv 7 0)", prompt="What does (safeDiv 7 2, safeDiv 7 0) evaluate to?",
options=[
 ("(Just 3,Nothing)", None),
 ("(3,Nothing)", "the successful case is wrapped in Just."),
 ("(Just 3.5,Nothing)", "div is whole-number division."),
 ("(Just 3,Just 0)", "dividing by zero gives Nothing, not a number."),
 ("an exception: divide by zero", "the guard y == 0 catches it first."),
],
explain="safeDiv returns Nothing instead of crashing when y is 0, and Just the quotient otherwise.",
ref="data Maybe a = Just a | Nothing. (Ch 15)", check=("eval", SAFE, "(safeDiv 7 2, safeDiv 7 0)")),

dict(id="H15-02", name="bind Just", topic="C15", tags=["monads"],
code=SAFE.split("\n\ndivide")[0] + "\n\n-- Just 6 >>= (\\x -> safeDiv x 2)", prompt="What does Just 6 >>= (\\x -> safeDiv x 2) evaluate to?",
options=[
 ("Just 3", None),
 ("Just (Just 3)", "the function already returns a Maybe, and >>= does not wrap it again."),
 ("3", ">>= keeps the result inside Maybe."),
 ("Nothing", "6 is passed to the function because the input is a Just."),
 ("Just 6", "the function is applied to 6."),
],
explain="For Maybe, (Just t) >>= f = f t, so this is safeDiv 6 2 = Just 3.",
ref="Nothing >>= f = Nothing; Just t >>= f = f t. (Ch 15)",
check=("eval", SAFE, r"Just 6 >>= (\x -> safeDiv x 2)")),

dict(id="H15-03", name="bind Nothing", topic="C15", tags=["monads"],
code=SAFE.split("\n\ndivide")[0] + "\n\n-- Nothing >>= (\\x -> safeDiv x 2)", prompt="What does Nothing >>= (\\x -> safeDiv x 2) evaluate to?",
options=[
 ("Nothing", None),
 ("Just 0", "the function is never called."),
 ("an exception", "Nothing is handled by >>= without calling the function."),
 ("Just Nothing", ">>= does not wrap Nothing."),
 ("0", "the result stays a Maybe."),
],
explain="A Nothing short-circuits: >>= returns Nothing without calling the function. That is how the monad replaces the nested case ladders.",
ref="Errors propagate automatically through >>=. (Ch 15)",
check=("eval", SAFE, r"Nothing >>= (\x -> safeDiv x 2) :: Maybe Int")),

dict(id="H15-04", name="divide in do", topic="C15", tags=["monads"],
code=SAFE + "\n\n-- (divide (Just 10) (Just 0), divide (Just 10) (Just 3))", prompt="What does this evaluate to?",
options=[
 ("(Nothing,Just 3)", None),
 ("(Just 0,Just 3)", "safeDiv 10 0 gives Nothing."),
 ("(Nothing,Just (Just 3))", "the last line safeDiv t u is already a Maybe Int; it is not wrapped again."),
 ("(Nothing,3)", "the do block's result is a Maybe Int."),
 ("an exception", "safeDiv never divides by zero."),
],
explain="Both arguments are Just, so t and u are extracted; the last step safeDiv t u gives Nothing for 0 and Just 3 for 3.",
ref="do t <- x; u <- y; e. (Ch 15)", check=("eval", SAFE, "(divide (Just 10) (Just 0), divide (Just 10) (Just 3))")),

dict(id="H15-05", name="multiply in do", topic="C15", tags=["monads"],
code="multiply :: Maybe Int -> Maybe Int -> Maybe Int\nmultiply x y = do { t <- x; u <- y; XXXX }", prompt="What would make multiply (Just 3) (Just 4) evaluate to Just 12?",
options=[
 ("return (t * u)", None),
 ("t * u", "the last line of a Maybe do block must be a Maybe Int; t * u is a plain Int."),
 ("return t * u", "that is (return t) * u: a Maybe Int times an Int."),
 ("Just t * u", "that is (Just t) * u: brackets are needed round t * u."),
 ("safeDiv t u", "that divides; and safeDiv is not defined here."),
],
explain="return wraps the plain product in the monad: for Maybe, return x = Just x.",
ref="return :: a -> m a; for Maybe, return x = Just x. (Ch 15)",
check=("fill", "multiply :: Maybe Int -> Maybe Int -> Maybe Int\nmultiply x y = do { t <- x; u <- y; XXXX }", "multiply (Just 3) (Just 4)", "Just 12")),

dict(id="H15-06", name="desugar", topic="C15", tags=["monads"], kind="text",
code="do t <- x\n   return (t + 1)", prompt="What does this do block desugar to?",
options=[
 ("x >>= \\t -> return (t + 1)", None),
 ("return (x + 1)", "x is a Maybe; t is the value taken out of it."),
 ("x >>= return (t + 1)", "t must be bound by a lambda."),
 ("(\\t -> return (t + 1)) x", "the value is passed through >>=, not by plain application."),
 ("return x >>= \\t -> t + 1", "x is not wrapped again, and the last step must give a monadic value."),
],
explain="desugar(do { p <- e; s }) = e >>= \\p -> desugar(do { s }), and desugar(do { e }) = e.",
ref="do { e } = e; do { p <- e; s } = e >>= \\p -> do { s }. (Ch 15)", check=None),

dict(id="H15-07", name="lambda", topic="C15", tags=["higher-order"],
code="(\\x -> x + 1) 42", prompt=EV,
options=[
 ("43", None),
 ("42", "the lambda adds 1 to its argument."),
 ("x + 1", "the lambda is applied to 42."),
 ("an error: the function has no name", "a lambda is an anonymous function; it needs no name."),
 ("1", "x is 42."),
],
explain="A lambda expression is an anonymous function: x is bound to 42 and the body gives 43.",
ref="\\x -> body is an anonymous function. (Ch 15)", check=("eval", "", r"(\x -> x + 1) 42")),

dict(id="H15-08", name="return trap", topic="C15", tags=["monads"],
code=SAFE.split("\n\ndivide")[0] + "\n\n-- do { t <- Just 6; u <- Just 2; return (safeDiv t u) }", prompt="What does this do block evaluate to?",
options=[
 ("Just (Just 3)", None),
 ("Just 3", "safeDiv t u is already a Maybe Int, and return wraps it again."),
 ("Nothing", "nothing fails here."),
 ("3", "the result is inside Maybe."),
 ("a type error", "Maybe (Maybe Int) is a perfectly good type."),
],
explain="return (safeDiv 6 2) = Just (Just 3). When the last step already gives a Maybe, write it without return.",
ref="Don't wrap a monadic value in return. (Ch 15)",
check=("eval", SAFE, "do { t <- Just 6; u <- Just 2; return (safeDiv t u) }")),

dict(id="H15-09", name="Monad class", topic="C15", tags=["monads", "reading-signatures"],
code="class Monad m where\n  return :: a -> m a\n  (>>=)  :: XXXX", prompt="Which type completes the Monad class from the slides?",
options=[
 ("m a -> (a -> m b) -> m b", None),
 ("m a -> (a -> b) -> m b", "the function itself returns a monadic value: a -> m b."),
 ("a -> (a -> m b) -> m b", "the first argument is already inside the monad."),
 ("m a -> (m a -> m b) -> m b", "the function receives the plain value a."),
 ("m a -> m b -> m b", "that loses the value; the function needs the a."),
],
explain=">>= takes a monadic value, a function from the plain value to a new monadic value, and gives that new monadic value.",
ref="(>>=) :: m a -> (a -> m b) -> m b. (Ch 15)", check=None),

# ======================= Ch 16 The IO monad =======================
dict(id="H16-01", name="world passing", topic="C16", tags=["io"], kind="text",
code="", prompt="In Lecture 16's model, what is a value of type IO a?",
options=[
 ("A function from the world to a pair of a result and a changed world: World -> (a, World)", None),
 ("A value of type a that was read from the keyboard", "an IO action is something that can be performed, not its result."),
 ("A list of characters waiting to be printed", "that is a String."),
 ("A Maybe a that is Nothing if input fails", "that is the Maybe monad (Ch 15)."),
 ("A pair (a, World)", "it is a FUNCTION that produces such a pair."),
],
explain="type IO a = World -> (a, World): performing the action may do input/output, then delivers a value of type a and a changed world.",
ref="type IO a = World -> (a, World). (Ch 16)", check=None),

dict(id="H16-02", name="putChar type", topic="C16", tags=["io", "reading-signatures"],
code="putChar", prompt="What is the type of putChar?",
options=[
 ("Char -> IO ()", None),
 ("IO Char", "that is getChar: an action that delivers a character."),
 ("Char -> ()", "printing is a side effect, so the result is an IO action."),
 ("IO () -> Char", "putChar takes the character to print."),
 ("String -> IO ()", "that is putStr / putStrLn; putChar prints one character."),
],
explain="putChar takes a character and returns an I/O action that, when performed, prints it and returns the trivial value ().",
ref="getChar :: IO Char; putChar :: Char -> IO (). (Ch 16)", check=("type", "", "putChar")),

dict(id="H16-03", name="getChar type", topic="C16", tags=["io", "reading-signatures"],
code="getChar", prompt="What is the type of getChar?",
options=[
 ("IO Char", None),
 ("Char", "reading input is a side effect, so it is an action."),
 ("() -> Char", "getChar is not a function; it is an action."),
 ("Char -> IO ()", "that is putChar."),
 ("IO String", "it reads ONE character."),
],
explain="getChar is an I/O action that, when performed, reads a character from standard input and delivers it.",
ref="getChar :: IO Char. (Ch 16)", check=("type", "", "getChar")),

dict(id="H16-04", name="sticky", topic="C16", tags=["io"], kind="text",
code="", prompt="What does it mean that the IO monad is \"sticky\"?",
options=[
 ("No operation takes an argument with an IO type and returns a result with a non-IO type.", None),
 ("IO actions run in parallel.", "stickiness is about types, not scheduling."),
 ("IO actions can be undone.", "the world cannot be duplicated or discarded."),
 ("Once a value is printed, it stays on the screen.", "it is a property of the types."),
 ("You can always extract a pure value from an IO action.", "the opposite: there is no IO a -> a."),
],
explain="IO is an abstract type: every operation except >>= has an IO action as its result without taking one, and nothing turns IO a into a. So impure code cannot leak into pure functions.",
ref="IO is abstract; the only operation combining actions is >>=. (Ch 16)", check=None),

dict(id="H16-05", name="neighbours", topic="C16", tags=["comprehension"],
code=LIFE + "\n\n-- length (neighbours (5,5))", prompt="What does length (neighbours (5,5)) evaluate to?",
options=[
 ("8", None),
 ("9", "the guard (dx,dy) /= (0,0) leaves out the cell itself."),
 ("3", "dx and dy each take 3 values, so there are 3 × 3 pairs before the guard."),
 ("4", "diagonal cells count as neighbours too."),
 ("25", "only offsets -1, 0, 1 are used."),
],
explain="3 × 3 = 9 offsets, minus (0,0): 8 neighbours.",
ref="Game of life: each cell has 8 neighbours. (Ch 16)", check=("eval", LIFE, "length (neighbours (5,5))")),

dict(id="H16-06", name="cells to check", topic="C16", tags=["comprehension"],
code=LIFE + "\n\n-- length (nub (concatMap neighbours [(0,0),(1,0)]))", prompt="What does this evaluate to?",
options=[
 ("12", None),
 ("16", "nub removes the cells both live cells share."),
 ("8", "each cell has 8 neighbours, but they are not all shared."),
 ("10", "each live cell is also a neighbour of the other, so all 4 × 3 cells count."),
 ("14", "count the 4 × 3 block from (-1,-1) to (2,1)."),
],
explain="The neighbours of (0,0) and (1,0) together cover the 4 × 3 block x = -1..2, y = -1..1: 12 cells, each once after nub. These are the cells next considers.",
ref="next b = filter (keep b) (nub (concatMap neighbours b)). (Ch 16)",
check=("eval", LIFE, "length (nub (concatMap neighbours [(0,0),(1,0)]))")),

dict(id="H16-07", name="life rules", topic="C16", tags=["concepts"], kind="text",
code="", prompt="Under the game of life rules on the slides, what happens to a live cell with four live neighbours?",
options=[
 ("It dies, as if by overpopulation.", None),
 ("It lives on.", "only two or three live neighbours keep a live cell alive."),
 ("It dies, as if by underpopulation.", "underpopulation is fewer than two neighbours."),
 ("It reproduces.", "reproduction is a DEAD cell with exactly three live neighbours."),
 ("Nothing changes until the next-but-one generation.", "the rules apply every generation."),
],
explain="Rules: fewer than 2 → dies; 2 or 3 → lives; more than 3 → dies; a dead cell with exactly 3 → becomes live.",
ref="survives b c n = c elem b && (n == 2 || n == 3); born n = n == 3. (Ch 16)", check=None),

dict(id="H16-08", name="separation", topic="C16", tags=["io"], kind="text",
code="main = mapM_ putStrLn (map display simulation)", prompt="What design idea does Lecture 16's game of life program show?",
options=[
 ("Separate the (functional) computation from the (imperative) input/output.", None),
 ("Put the I/O inside every function so each can print its progress.", "the opposite: only main does I/O."),
 ("Avoid I/O entirely.", "main still prints the boards."),
 ("Use mutable arrays for the board.", "the board is a list of coordinates."),
 ("Run each generation in parallel.", "nothing is parallel here."),
],
explain="simulation, next and display are pure; only main performs I/O, with mapM_ putStrLn printing each board.",
ref="Keep most of the program pure; a thin IO shell at main. (Ch 16)", check=None),

# ======================= Ch 17 Parallelism =======================
dict(id="H17-01", name="par value", topic="C17", tags=["parallelism"],
code="par undefined 5", prompt=EV,
options=[
 ("5", None),
 ("an exception: undefined", "par x y = y: x is only sparked, so an error in it is not seen."),
 ("(undefined,5)", "par returns its second argument."),
 ("undefined", "the value is y."),
 ("it waits forever", "par does not wait for x."),
],
explain="par x y = y. x is sparked for evaluation on another processor if possible, but the result is always y.",
ref="par :: a -> b -> b; par x y = y. (Ch 17)", check=("eval", "", "par undefined (5 :: Int)")),

dict(id="H17-02", name="seq bottom", topic="C17", tags=["parallelism"], kind="text",
code="seq undefined 5", prompt="What happens when this is evaluated?",
options=[
 ("It crashes: seq evaluates its first argument before returning the second.", None),
 ("It gives 5.", "seq x y evaluates x first; here x is undefined."),
 ("It gives (undefined, 5).", "seq returns its second argument, if it returns at all."),
 ("It is rejected at compile time.", "it type checks; it fails when run."),
 ("It gives undefined lazily, without crashing.", "seq forces x, so the error happens."),
],
explain="seq ⊥ y = ⊥ and seq x y = y otherwise: seq makes evaluation of x happen first.",
ref="seq :: a -> b -> b; seq ⊥ y = ⊥; seq x y = y. (Ch 17)", check=("crash", "", "seq undefined (5 :: Int)")),

dict(id="H17-03", name="parmap", topic="C17", tags=["parallelism", "higher-order"],
code=PAR.split("\n\ndc_sum")[0] + "\n\n-- parmap (*2) [1,2,3]", prompt="What does parmap (*2) [1,2,3] evaluate to?",
options=[
 ("[2,4,6]", None),
 ("[6,4,2]", "fx : fxs keeps the original order."),
 ("12", "parmap gives a list, like map."),
 ("[1,2,3]", "f is applied to every element."),
 ("[2,2,2]", "each element gets f of ITSELF."),
],
explain="parmap computes the same result as map; it only adds par and seq annotations, which never change the value.",
ref="parmap f (x:xs) = par fx (seq fxs (fx:fxs)). (Ch 17)", check=("eval", PAR, "parmap (*2) [1,2,3]")),

dict(id="H17-04", name="dc_sum", topic="C17", tags=["parallelism", "recursion"],
code=PAR.split("parmap f [] = []\n\n")[1] + "\n\n-- dc_sum 1 10",
prompt="What does dc_sum 1 10 evaluate to?",
options=[
 ("55", None),
 ("10", "dc_sum adds every number from lo to hi."),
 ("45", "1 is included as well."),
 ("11", "the halves are summed, not just the ends."),
 ("it never finishes", "each call halves the range until lo == hi."),
],
explain="Divide and conquer: split 1..10 into 1..5 and 6..10, sum each (in parallel), add: 15 + 40 = 55.",
ref="dc_sum lo hi = par pu (pt + pu). (Ch 17)", check=("eval", PAR, "dc_sum 1 10")),

dict(id="H17-05", name="abundance", topic="C17", tags=["parallelism"], kind="text",
code="", prompt="Why are functional programs \"blessed with an abundance of parallelism\"?",
options=[
 ("They lack side effects, so e1 and e2 in e1 + e2 can be evaluated in parallel without interfering.", None),
 ("Haskell automatically runs every expression in parallel.", "that is the 'embarrassment': could does not mean should."),
 ("They use fewer variables.", "the reason is the absence of side effects."),
 ("They are compiled to multi-threaded code.", "nothing is said about compilation."),
 ("They avoid recursion.", "recursion is everywhere in them."),
],
explain="In an imperative language evaluating e1 may alter e2. Without side effects, both can be evaluated at once and then added.",
ref="Abundance (no side effects) vs embarrassment (could ≠ should). (Ch 17)", check=None),

dict(id="H17-06", name="conservative", topic="C17", tags=["parallelism"], kind="text",
code="", prompt="What is a conservative parallelism regime?",
options=[
 ("One that sparks tasks only for results that will be needed.", None),
 ("One that sparks tasks for results that may or may not be needed.", "that is speculative parallelism."),
 ("One that never sparks tasks.", "that is just sequential evaluation."),
 ("One that sparks only small tasks.", "small tasks are the ones to AVOID (overhead)."),
 ("One that keeps tasks on the processor that created them.", "that is about placement/locality."),
],
explain="Question 1, 'will the result be useful?': conservative parallelism sparks only tasks whose results will be needed; speculative also sparks ones that might be.",
ref="Four questions: useful? large enough? spare capacity? which task next? (Ch 17)", check=None),

dict(id="H17-07", name="granularity", topic="C17", tags=["parallelism"], kind="text",
code="", prompt="Why should a task that does only a small amount of computation not be sparked?",
options=[
 ("Sparking a task has an administrative overhead that a small task cannot repay.", None),
 ("Small tasks give wrong answers in parallel.", "par never changes the result."),
 ("Small tasks cannot be evaluated lazily.", "laziness is not the issue."),
 ("The machine refuses tasks under a minimum size.", "it is a cost trade-off, not a rule."),
 ("Small tasks always deadlock.", "nothing on the slides says that."),
],
explain="Question 2, 'is the computation large enough?': overhead makes tiny tasks a loss. The choice can come from compiler analysis or programmer annotation.",
ref="Is the computation large enough? (Ch 17)", check=None),

dict(id="H17-08", name="placement", topic="C17", tags=["parallelism"], kind="text",
code="", prompt="What tension does task placement involve?",
options=[
 ("Good processor utilisation needs tasks to migrate to idle processors; good locality needs them to stay near their data.", None),
 ("Speed against correctness.", "par never changes correctness."),
 ("Laziness against strictness.", "that is about evaluation order, not placement."),
 ("Memory use against disk use.", "not on the slides."),
 ("Using seq against using par.", "those are annotations, not placement policies."),
],
explain="To use idle processors, tasks must migrate from busy ones; for spatial locality, they should not move far from the expression they evaluate.",
ref="Utilisation vs spatial locality. (Ch 17)", check=None),

dict(id="H17-09", name="spare capacity", topic="C17", tags=["parallelism"], kind="text",
code="", prompt="According to the slides, when should the system refrain from creating new tasks?",
options=[
 ("When the machine load is greater than some threshold.", None),
 ("When the program has no recursion.", "not the condition given."),
 ("When the result might not be needed.", "that is question 1 (speculative tasks), not spare capacity."),
 ("Whenever par is used inside seq.", "parmap does exactly that."),
 ("Never: more tasks are always better.", "a saturated machine gains nothing from more tasks."),
],
explain="Question 3, 'is there spare capacity?': there is no point sparking a task when the machine is already saturated with work.",
ref="Is there spare capacity? (Ch 17)", check=None),

# ======================= Ch 18 Financial applications =======================
dict(id="H18-01", name="call option", topic="C18", tags=["finance"], kind="text",
code="", prompt="What does a call option give its buyer?",
options=[
 ("The right to buy an underlying asset at a fixed strike price on or before an expiration date.", None),
 ("The right to sell an asset at a fixed strike price.", "that is a put option."),
 ("The obligation to buy an asset at the market price.", "an option is a right, not an obligation."),
 ("A fixed payment on a fixed date.", "that is a zero-coupon bond (zcb)."),
 ("A share of the company's profits.", "that is a share, not an option."),
],
explain="A call option: pay a premium up front for the right to buy at the strike price. If the price rises well above the strike, you buy cheap and profit.",
ref="Call = right to buy; put = right to sell; both cost a premium. (Ch 18)", check=None),

dict(id="H18-02", name="put option", topic="C18", tags=["finance"], kind="text",
code="", prompt="When does the holder of a put option profit?",
options=[
 ("When the price falls well below the strike price, because they can sell at the higher strike price.", None),
 ("When the price rises well above the strike price.", "that is when a CALL option profits."),
 ("Only on the expiration date, whatever the price.", "the slide's options can be exercised on or before expiry."),
 ("When the premium is refunded.", "the premium is paid up front and kept."),
 ("When interest rates fall.", "not what the slide says."),
],
explain="A put gives the right to sell at the strike price, so it pays off when the market price falls below it.",
ref="Put = right to sell at the strike price. (Ch 18)", check=None),

dict(id="H18-03", name="zcb", topic="C18", tags=["finance"], kind="text",
code="zcb :: Date -> Double -> Currency -> Contract\nzcb t x k = XXXX", prompt="How is the zero-coupon bond zcb defined in terms of other combinators?",
options=[
 ("when (at t) (scale (konst x) (one k))", None),
 ("scale (konst x) (one k)", "this pays immediately; when (at t) delays it to date t."),
 ("when (at t) (one k)", "this pays only one unit; scale (konst x) multiplies it by x."),
 ("give (when (at t) (scale (konst x) (one k)))", "give would turn receiving into paying."),
 ("and (one k) (konst x)", "and combines two contracts; konst x is an observable, not a contract."),
],
explain="one k is one unit of currency k; scale (konst x) makes it x units; when (at t) makes it happen at date t. Each combinator adds one distinct piece of functionality.",
ref="zcb t x k = when (at t) (scale (konst x) (one k)). (Ch 18)", check=None),

dict(id="H18-04", name="give", topic="C18", tags=["finance"], kind="text",
code="c4 = c1 `and` give c2", prompt="What does give c2 do in this contract?",
options=[
 ("It reverses c2's rights and obligations, giving them to the counter-party: what c2 would pay you, you now pay.", None),
 ("It gives the holder c2 for free.", "give swaps the two parties' roles."),
 ("It cancels c2.", "the contract remains, with the roles reversed."),
 ("It doubles c2.", "that would be scale."),
 ("It lets the holder choose c2 or not.", "that is or."),
],
explain="The holder receives payments and makes choices; give reverses that situation by giving these rights to the counter-party.",
ref="give :: Contract -> Contract. (Ch 18)", check=None),

dict(id="H18-05", name="or combinator", topic="C18", tags=["finance"], kind="text",
code="c1 `or` c2", prompt="If you acquire this contract, what do you get?",
options=[
 ("Immediately, your choice of either c1 or c2, but not both.", None),
 ("Both c1 and c2.", "that is and."),
 ("Whichever is worth more, chosen automatically.", "the holder makes the choice."),
 ("c1 now and c2 later.", "or acquires one contract immediately."),
 ("Nothing until the expiry date.", "acquisition is immediate."),
],
explain="and acquires both immediately; or acquires your choice of one of them immediately; zero has no rights and no obligations.",
ref="zero, one, and, or, give, when, scale. (Ch 18)", check=None),

dict(id="H18-06", name="combinator advantages", topic="C18", tags=["finance"], kind="text",
code="", prompt="What two advantages of expressing contracts as combinators do the slides give?",
options=[
 ("Many contracts can be described with a few combinators, and a contract's value can be computed automatically.", None),
 ("Contracts run faster and use less memory.", "not the advantages listed."),
 ("Contracts become legally binding and cannot be changed.", "not a programming claim on the slides."),
 ("Fewer bugs and types as structure.", "those are among the advantages of FP at Standard Chartered, a different slide."),
 ("No currency conversion is needed.", "not on the slides."),
],
explain="A large variety of contracts from a small number of combinators, and automatic valuation from a contract description.",
ref="Peyton Jones & Eber, How to write a financial contract. (Ch 18)", check=None),

dict(id="H18-07", name="Mu evaluation", topic="C18", tags=["finance"], kind="text",
code="", prompt="How does Mu, Standard Chartered's Haskell dialect, differ from Haskell?",
options=[
 ("It is mostly strict, with a whole-program compiler producing bytecode for a small interpreter.", None),
 ("It is fully lazy, exactly like Haskell.", "the slide says Mu is mostly strict."),
 ("It has a completely different syntax from Haskell.", "you often cannot tell Mu and Haskell apart by looking."),
 ("It compiles each module separately to native code.", "it is a whole-program compiler that targets bytecode."),
 ("It calls C++ through a foreign function interface (FFI).", "C++ is called natively through a unified interface: there is no FFI."),
],
explain="Mu is mostly strict (some constructs lazy, pragmas can make others so); the Mu compiler is a whole-program compiler generating bytecode for a small runtime interpreter.",
ref="Mu: Haskell-like syntax, mostly strict, whole-program bytecode, no FFI. (Ch 18)", check=None),

dict(id="H18-08", name="Mu recursion", topic="C18", tags=["finance"], kind="text",
code="", prompt="Why is direct recursion discouraged (and disabled by default) in Mu?",
options=[
 ("There is no tail-call optimisation, which is hard to implement when calls can go between Mu and C++.", None),
 ("Recursion is too slow in bytecode.", "the stated reason is the lack of tail-call optimisation."),
 ("Mu is lazy, so recursion never terminates.", "Mu is mostly strict."),
 ("Spreadsheets cannot call recursive functions.", "not the reason given."),
 ("Recursion breaks the type system.", "types are not the issue."),
],
explain="Recursive calls can occur between Mu and C++, which makes tail-call optimisation hard; without it deep recursion would overflow the stack.",
ref="Direct recursion disabled by default in Mu. (Ch 18)", check=None),
]
