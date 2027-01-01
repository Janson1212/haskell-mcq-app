# Sources

Where the knowledge comes from. COM2413 Haskell (the Ch 7 and Basics papers) is first; [ECM2419 Databases](#ecm2419-database-theory-and-design) follows, then the Haskell Chapters paper, ECM2414 and ECM2426 (added 2026-12-19, at the end). Every link below was opened on 2026-12-16,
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

---

# ECM2419 Database Theory and Design

The questions are written from the 2026 lecture slides (L01–L21). Every question and every knowledge card says which slides it comes from (`L12 s24` = lecture 12, slide 24), and each one was checked against those slides.
Each card also links to one public page that says the same thing. Every link below was opened on 2026-12-16 and checked to be about the card's topic.

## How the answers were checked

- **Machine-checked (68 questions).** `src/db/dbcheck.py` recomputes the answer and runs the check on **every** option. The options it accepts must be exactly the answer key, or the build fails:
  - SQL runs on real tables (SQLite 3.45).
  - Relational algebra is evaluated.
  - Keys, closures and normal forms are computed from the FDs.
  - Schedules are tested for conflicts, serializability and recoverability.
  - It also covers the locking and timestamp rules, wait-for graphs, recovery redo/undo lists, backup restore chains, Bell-LaPadula and parity.
- **Self-test.** The build also breaks every checked question on purpose and confirms the checker notices: 75 broken versions, all caught.
- **Read-checked (the other 100).** These are definitions and judgements with nothing to compute. They are listed at the end with their slides.
- **MySQL behaviour that SQLite does not share.** These five points were checked in the MySQL 8.0 manual instead:
  - **D7-10:** `=` with a subquery that returns several rows stops with "Subquery returns more than 1 row" ([Subquery Errors](https://dev.mysql.com/doc/refman/8.0/en/subquery-errors.html)).
  - **D7-09:** with `ONLY_FULL_GROUP_BY` (on by default), MySQL rejects a non-grouped column in the SELECT list ([Handling of GROUP BY](https://dev.mysql.com/doc/refman/8.0/en/group-by-handling.html)).
  - **M1-15:** a view's definition is "frozen" when it is created, so `SELECT *` does not pick up columns added later ([CREATE VIEW](https://dev.mysql.com/doc/refman/8.0/en/create-view.html)).
  - **D8-06:** CHECK constraints are enforced from MySQL 8.0.16 on; before that they were parsed and ignored ([CHECK Constraints](https://dev.mysql.com/doc/refman/8.0/en/create-table-check-constraints.html)).
  - **D8-10:** a view with GROUP BY or an aggregate is not updatable ([Updatable Views](https://dev.mysql.com/doc/refman/8.0/en/view-updatability.html)).
- **The foreign-key default (D8-04).** The slides (L13) say the default action is RESTRICT. The manual says an unspecified ON DELETE is NO ACTION, which InnoDB treats exactly like RESTRICT ([FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.0/en/create-table-foreign-keys.html)). The question gives both names.
- **The explanation of every wrong SQL or algebra option was run too.** For example, "all 8 customers come back" and "Grand, Moor and Quay" are the real results on the question's tables.
- **Past papers.** Questions that say "like Jan 2024 Q57" were checked against the paper. The mock questions are new and not copied from the papers.

## Knowledge-card links (56 pages)

- [Database](https://en.wikipedia.org/wiki/Database) (Wikipedia): Database, DBMS, database application; Advantages and disadvantages of a DBMS
- [Flat-file database](https://en.wikipedia.org/wiki/Flat-file_database) (Wikipedia): Why file-based systems cause trouble
- [Database administrator](https://en.wikipedia.org/wiki/Database_administrator) (Wikipedia): Roles in the database environment
- [ANSI-SPARC Architecture](https://en.wikipedia.org/wiki/ANSI-SPARC_Architecture) (Wikipedia): ANSI-SPARC three-level architecture
- [Data independence](https://en.wikipedia.org/wiki/Data_independence) (Wikipedia): Logical vs physical data independence
- [Database schema](https://en.wikipedia.org/wiki/Database_schema) (Wikipedia): Schema vs state
- [Database model](https://en.wikipedia.org/wiki/Database_model) (Wikipedia): Conceptual, logical and physical data models
- [Entity–relationship model](https://en.wikipedia.org/wiki/Entity%E2%80%93relationship_model) (Wikipedia): Entities, relationships, degree; Attributes in UML ER notation; Cardinality and participation; Multiplicity of a ternary relationship; Fan traps and chasm traps
- [Candidate key](https://en.wikipedia.org/wiki/Candidate_key) (Wikipedia): Candidate, primary, alternate, foreign keys
- [Weak entity](https://en.wikipedia.org/wiki/Weak_entity) (Wikipedia): Strong and weak entities; Mapping recursive, complex, weak and multi-valued
- [Class diagram](https://en.wikipedia.org/wiki/Class_diagram) (Wikipedia): Reading multiplicity
- [Conceptual schema](https://en.wikipedia.org/wiki/Conceptual_schema) (Wikipedia): Steps of conceptual database design
- [Enhanced entity–relationship model](https://en.wikipedia.org/wiki/Enhanced_entity%E2%80%93relationship_model) (Wikipedia): Specialisation, generalisation and their constraints; Aggregation; Mapping superclass and subclasses
- [Relation (database)](https://en.wikipedia.org/wiki/Relation_(database)) (Wikipedia): Relation, tuple, degree, cardinality; Properties of a relation
- [Referential integrity](https://en.wikipedia.org/wiki/Referential_integrity) (Wikipedia): Integrity constraints
- [View (SQL)](https://en.wikipedia.org/wiki/View_(SQL)) (Wikipedia): Base relations and views
- [Associative entity](https://en.wikipedia.org/wiki/Associative_entity) (Wikipedia): Mapping binary relationships to relations
- [Database normalization](https://en.wikipedia.org/wiki/Database_normalization) (Wikipedia): Update anomalies; 1NF, 2NF, 3NF, BCNF
- [Functional dependency](https://en.wikipedia.org/wiki/Functional_dependency) (Wikipedia): Functional dependencies
- [Third normal form](https://en.wikipedia.org/wiki/Third_normal_form) (Wikipedia): How each step decomposes
- [Relational algebra](https://en.wikipedia.org/wiki/Relational_algebra) (Wikipedia): Selection, projection, rename; Union, intersection, difference, product; Joins
- [SELECT Statement](https://dev.mysql.com/doc/refman/8.0/en/select.html) (MySQL 8.0 manual): SELECT basics
- [Working with NULL Values](https://dev.mysql.com/doc/refman/8.0/en/working-with-null.html) (MySQL 8.0 manual): WHERE conditions
- [Aggregate Function Descriptions](https://dev.mysql.com/doc/refman/8.0/en/aggregate-functions.html) (MySQL 8.0 manual): Aggregate functions
- [MySQL Handling of GROUP BY](https://dev.mysql.com/doc/refman/8.0/en/group-by-handling.html) (MySQL 8.0 manual): GROUP BY and HAVING
- [Subqueries](https://dev.mysql.com/doc/refman/8.0/en/subqueries.html) (MySQL 8.0 manual): Subqueries
- [JOIN Clause](https://dev.mysql.com/doc/refman/8.0/en/join.html) (MySQL 8.0 manual): Joins in SQL
- [DELETE Statement](https://dev.mysql.com/doc/refman/8.0/en/delete.html) (MySQL 8.0 manual): INSERT, UPDATE, DELETE
- [Data Definition Statements](https://dev.mysql.com/doc/refman/8.0/en/sql-data-definition-statements.html) (MySQL 8.0 manual): DDL vs DML
- [CREATE TABLE Statement](https://dev.mysql.com/doc/refman/8.0/en/create-table.html) (MySQL 8.0 manual): Column and table constraints
- [FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.0/en/create-table-foreign-keys.html) (MySQL 8.0 manual): ON DELETE / ON UPDATE actions
- [ALTER TABLE Statement](https://dev.mysql.com/doc/refman/8.0/en/alter-table.html) (MySQL 8.0 manual): ALTER TABLE and DROP TABLE
- [CREATE INDEX Statement](https://dev.mysql.com/doc/refman/8.0/en/create-index.html) (MySQL 8.0 manual): AUTO_INCREMENT and indexes
- [The View WITH CHECK OPTION Clause](https://dev.mysql.com/doc/refman/8.0/en/view-check-option.html) (MySQL 8.0 manual): Views in SQL
- [Physical schema](https://en.wikipedia.org/wiki/Physical_schema) (Wikipedia): Physical database design
- [CREATE TABLE and Generated Columns](https://dev.mysql.com/doc/refman/8.0/en/create-table-generated-columns.html) (MySQL 8.0 manual): Representing derived data
- [Clustered and Secondary Indexes](https://dev.mysql.com/doc/refman/8.0/en/innodb-index-types.html) (MySQL 8.0 manual): File organisations and indexes
- [Denormalization](https://en.wikipedia.org/wiki/Denormalization) (Wikipedia): Denormalisation
- [ACID](https://en.wikipedia.org/wiki/ACID) (Wikipedia): Transactions and ACID
- [Precedence graph](https://en.wikipedia.org/wiki/Precedence_graph) (Wikipedia): Conflict serializability
- [Database transaction schedule](https://en.wikipedia.org/wiki/Database_transaction_schedule) (Wikipedia): Recoverable schedules
- [Two-phase locking](https://en.wikipedia.org/wiki/Two-phase_locking) (Wikipedia): Shared and exclusive locks; Two-phase locking (2PL)
- [Deadlock prevention algorithms](https://en.wikipedia.org/wiki/Deadlock_prevention_algorithms) (Wikipedia): Deadlock: timeouts, detection, prevention
- [Timestamp-based concurrency control](https://en.wikipedia.org/wiki/Timestamp-based_concurrency_control) (Wikipedia): Basic timestamp ordering
- [Optimistic concurrency control](https://en.wikipedia.org/wiki/Optimistic_concurrency_control) (Wikipedia): Pessimistic vs optimistic concurrency control
- [Incremental backup](https://en.wikipedia.org/wiki/Incremental_backup) (Wikipedia): Full, differential, incremental backups
- [Transaction log](https://en.wikipedia.org/wiki/Transaction_log) (Wikipedia): Log files and checkpoints
- [Write-ahead logging](https://en.wikipedia.org/wiki/Write-ahead_logging) (Wikipedia): Deferred vs immediate update recovery
- [Shadow paging](https://en.wikipedia.org/wiki/Shadow_paging) (Wikipedia): Shadow paging
- [Information security](https://en.wikipedia.org/wiki/Information_security) (Wikipedia): Threats, authentication, authorisation
- [Discretionary access control](https://en.wikipedia.org/wiki/Discretionary_access_control) (Wikipedia): DAC and MAC
- [Bell–LaPadula model](https://en.wikipedia.org/wiki/Bell%E2%80%93LaPadula_model) (Wikipedia): Bell-LaPadula
- [Standard RAID levels](https://en.wikipedia.org/wiki/Standard_RAID_levels) (Wikipedia): RAID
- [CAP theorem](https://en.wikipedia.org/wiki/CAP_theorem) (Wikipedia): NoSQL and the CAP theorem
- [NoSQL](https://en.wikipedia.org/wiki/NoSQL) (Wikipedia): The four NoSQL types

Two pages were replaced after opening them. `Participation_constraint` and `Schedule_(computer_science)` are disambiguation or redirect pages. The cards now use the Entity–relationship model and Database transaction schedule articles.

## Read-checked questions (100)

- D1-01 DBMS definition: L01 s15; L02 s13
- D1-02 file-based disadvantages: L02 s6-7
- D1-03 data dependence scenario: L02 s9
- D1-04 incompatible formats: L02 s10
- D1-05 DBMS advantage: L02 s17-18
- D1-06 DBMS disadvantages: L02 s30-31
- D1-07 greater impact of failure: L02 s31
- D1-08 application developer: L02 s15
- D1-09 data independence advantage: L02 s27
- D2-01 internal level: L03 s5-7
- D2-02 closest to users: L03 s4-5
- D2-03 two objectives: L03 s9
- D2-04 physical independence: L03 s10-11
- D2-05 logical independence: L03 s11-12
- D2-06 schema vs state: L03 s14
- D2-07 hierarchical model: L03 s19-21
- D2-08 logical data models: L03 s16-18, s25
- D2-09 relationship degree: L04 s11-14
- D2-10 derived attribute: L04 s18
- D2-11 alternate key: L04 s19-20
- D2-12 weak entity: L04 s23
- D2-13 null in candidate key: L04 s19; L07 s16
- D3-01 reading 1:1: L05 s5
- D3-02 participation: L05 s10-11
- D3-03 tutors 0..8: L05 s6
- D3-04 ternary multiplicity: L05 s8
- D3-05 fan trap: L05 s14
- D3-06 chasm trap: L05 s15-16
- D3-07 design steps order: L05 s17
- D3-08 specialisation: L06 s3-4
- D3-09 {Mandatory, Or}: L06 s5-6
- D3-10 {Optional, And}: L06 s5
- D3-11 aggregation: L06 s9-13
- D4-02 properties of relations: L07 s9-10
- D4-03 entity integrity: L07 s15-16
- D4-04 referential integrity: L07 s17
- D4-05 features of views: L07 s22-25
- D4-06 1:* mapping: L08 s7-8
- D4-07 *:* mapping: L08 s16-17
- D4-08 1:1 mandatory both: L08 s9-14
- D4-09 1:1 mandatory one side: L08 s12-13
- D4-10 weak entity key: L08 s28
- D4-11 multi-valued & derived: L08 s29-30
- D4-12 *:* recursive: L08 s19-23
- D4-13 subclass mapping: L08 s26
- D5-01 deletion anomaly: L09 s4-5
- D5-07 BCNF vs 3NF: L09 s21-23
- D5-08 3NF decomposition: L09 s17-18
- D5-12 union compatible: L10 s18, s21
- D5-16 theta join definition: L10 s24-27
- D7-01 clause order: L11 s6; L12 s4
- D7-08 WHERE vs HAVING: L12 s4, s7-8
- D7-09 grouping SELECT list: L12 s6
- D7-15 evaluation order: L12 s4
- D8-01 not DDL: L11 s5; L13 s2
- D8-02 PRIMARY KEY means: L13 s14
- D8-07 ALTER TABLE ADD: L13 s19
- D8-09 index trade-off: L14 s5; L15 s4
- D8-10 grouped view insert: L14 s15
- D8-11 WITH CHECK OPTION: L14 s16-17
- D8-12 AUTO_INCREMENT: L14 s3-4
- D8-13 DROP VIEW: L14 s18
- D9-01 what is PDD: L15 s7-8
- D9-02 PDD prerequisites: L15 s9-10
- D9-03 clustered index: L15 s21-23
- D9-04 file organisation: L15 s20
- D9-05 generated columns: L15 s15
- D9-06 denormalisation: L15 s24
- D9-08 isolation: L16 s9-10
- D10-06 restart timestamps: L17 s21, s25
- D10-08 pessimistic methods: L17 s4, s28
- D10-10 differential: L18 s6-10
- D10-11 checkpoint actions: L18 s14-15
- D10-13 shadow paging: L18 s25-27
- D10-14 deferred update: L18 s18
- D11-01 authn vs authz: L19 s8
- D11-02 DAC vs MAC: L19 s9-12
- D11-04 REVOKE cascade: L19 s11
- D11-07 RAID levels: L19 s24-28
- D11-08 CAP: L20 s8-9
- D11-09 which store: L20 s12, s16
- D11-10 BASE: L20 s9
- D11-11 scale out: L20 s4-6
- M1-01 system catalogue: L02 s27
- M1-02 ER is conceptual: L03 s16-18
- M1-03 [1..3] attribute: L04 s18
- M1-04 generalisation: L06 s3-4
- M1-05 Staff 1..* Has 1 Branch: L05 s5-6; L06 s8
- M1-15 view columns fixed: L14 s14
- M1-16 pages: L15 s18
- M2-01 viewings list: L01 s10-12
- M2-02 performance: L02 s30-31
- M2-03 data model is: L03 s16
- M2-04 supervises: L04 s15-16
- M2-05 {Optional, Or}: L06 s5, s7
- M2-06 relation instance: L07 s12-13
- M2-07 1:1 optional both: L08 s9-15
- M2-13 general constraints: L15 s16
- M2-15 key-value limits: L20 s12
- M2-16 indexes: L14 s5-8

# COM2413 Chapters paper (added 2026-12-19)

133 questions, one set per lecture chapter (Ch 1-6, 8, 9, 11-18), written from the 2026/27 lecture slides (`Downloads\functional program notes\1-Introduction.pdf` ... `18-Financial-Applications.pdf`). Ch 7 keeps its own paper; Ch 10 (AI assistants) is not examined. Exam style: 5 options, exactly one correct, every wrong option has a why. Each question's reference card ends with the chapter it comes from.

## How the answers were checked

- **Machine-checked with GHC 9.4.7 (96).** `python src/build.py --ghc` runs `src/hscheck.py`. Every module starts with list-only `length`, `sum`, `foldr`, `elem` ... as the course teaches them. Kinds:
  - `eval`: GHCi's output must equal the marked option, and no wrong option may print the same.
  - `type`: the marked type must be exactly as general as GHC's (checked both ways), and no wrong option may be.
  - `fill`: EVERY option is put in place of `XXXX`; only the marked one may make the example print the expected value.
  - `only`: every option is put in place of `XXXX`; only the marked one may compile.
  - `crash` / `err`: the expression must throw at runtime / fail to compile with the stated error.
- **Self-test.** Every checked question is broken on purpose (a wrong option marked correct, or the crash/error expression replaced); the checker must reject all of them.
- **Read-checked (37).** Facts from the slides with nothing to run (definitions, Pólya, laziness, parallelism trade-offs, Mu). Listed below with their chapter.

| Question | Chapter source |
|---|---|
| H1-01 models of computing | Ch 1 |
| H1-02 imperative basic action | Ch 1 |
| H1-03 reasoning | Ch 1 |
| H1-04 why FP for multiprocessors | Ch 1, Ch 17 |
| H2-09 Int range | Ch 2 |
| H3-09 at least two | Ch 3 |
| H6-01 Polya order | Ch 6 |
| H6-02 Polya questions | Ch 6 |
| H6-03 generator role | Ch 6 |
| H6-06 look back | Ch 6 |
| H8-10 why higher-order | Ch 8 |
| H12-01 overloading | Ch 12 |
| H12-05 constrained instance | Ch 12 |
| H13-03 monolithic | Ch 13 |
| H13-08 why fast | Ch 13 |
| H14-01 definition | Ch 14 |
| H14-03 not Eratosthenes | Ch 14 |
| H14-07 sakuro speed | Ch 14 |
| H15-06 desugar | Ch 15 |
| H15-09 Monad class | Ch 15 |
| H16-01 world passing | Ch 16 |
| H16-04 sticky | Ch 16 |
| H16-07 life rules | Ch 16 |
| H16-08 separation | Ch 16 |
| H17-05 abundance | Ch 17 |
| H17-06 conservative | Ch 17 |
| H17-07 granularity | Ch 17 |
| H17-08 placement | Ch 17 |
| H17-09 spare capacity | Ch 17 |
| H18-01 call option | Ch 18 |
| H18-02 put option | Ch 18 |
| H18-03 zcb | Ch 18 |
| H18-04 give | Ch 18 |
| H18-05 or combinator | Ch 18 |
| H18-06 combinator advantages | Ch 18 |
| H18-07 Mu evaluation | Ch 18 |
| H18-08 Mu recursion | Ch 18 |

# ECM2414 Software Development (added 2026-12-19)

Written from the 2026/27 slides in `Downloads\software dev` (SDLC ... RMI2), the Jan 2023 and Jan 2024 papers and the 2026/27 class test. Past-paper questions are marked in their explanation ("Jan 2023 Q7"). The papers were published without answers; their keys were worked out from the slides, and only questions a slide answers directly are used. Class-test keys are official. Mock marks: 4 per MCQ, from the class test's instructions (not yet confirmed for the exam).

**Machine-checked:** `python src/build.py --java` compiles and runs the Java behind every code question (`src/sd/javacheck.py`) on every option; one coverage question is checked in Python. Without `--java` these are reported as skipped, never as passed.

- Machine-checked: 8 (S1-08, S2-03, S3-03, S3-08, S7-07, S8-06, S9-04, S9-07).
- Read-checked: 88, listed below with their slides.

## Knowledge-card links (25 pages, all opened on 2026-12-19)

| Card | Slides | Link |
|---|---|---|
| Waterfall, prototyping and RAD | SDLC s12-14; class test Q1 | https://en.wikipedia.org/wiki/Waterfall_model |
| Agile, Scrum and pair programming | SDLC s15-18; class test Q2, Q8 | https://en.wikipedia.org/wiki/Scrum_(software_development) |
| Static nested and inner classes | Nested classes s8-14; class test Q3, Q9 | https://docs.oracle.com/javase/tutorial/java/javaOO/nested.html |
| Local and anonymous classes, enums | Nested classes s15-23 | https://docs.oracle.com/javase/tutorial/java/javaOO/anonymousclasses.html |
| Threads: creating, starting, stopping | Concurrency1 s6-16 | https://docs.oracle.com/javase/tutorial/essential/concurrency/runthread.html |
| Race conditions and synchronized | Concurrency1 s17-29 | https://docs.oracle.com/javase/tutorial/essential/concurrency/sync.html |
| Deadlock, starvation, livelock | Concurrency2 s3-7 | https://docs.oracle.com/javase/tutorial/essential/concurrency/liveness.html |
| wait, notify, sleep, yield, join, Lock | Concurrency2 s8-22 | https://docs.oracle.com/javase/tutorial/essential/concurrency/guardmeth.html |
| Stale data, atomic variables, volatile, confinement | Concurrency3 s3-15 | https://docs.oracle.com/javase/tutorial/essential/concurrency/atomicvars.html |
| V-model and levels of testing | Testing s4-14 | https://en.wikipedia.org/wiki/V-model_(software_development) |
| Static, dynamic, white, black and grey box; coverage | Testing s15-27 | https://en.wikipedia.org/wiki/Code_coverage |
| Unit tests and JUnit 4 | JUnit s5-19 | https://junit.org/junit4/ |
| Mock objects, suites, TDD | Test Suites s3-16 | https://en.wikipedia.org/wiki/Mock_object |
| Version control | VC s4-20 | https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control |
| Events and listeners | Events s4-15 | https://docs.oracle.com/javase/tutorial/uiswing/events/intro.html |
| Design patterns: principles and categories | Design Patterns1 s3-6 | https://refactoring.guru/design-patterns/factory-method |
| Factory and Abstract Factory | Design Patterns1 s14-25 | https://refactoring.guru/design-patterns/abstract-factory |
| Builder and Singleton | Design Patterns2 s3-19 | https://refactoring.guru/design-patterns/builder |
| Decorator and Command | Design Patterns3 s3-20; class test Q7 | https://refactoring.guru/design-patterns/decorator |
| Generics | Generics s2-18; class test Q5 | https://docs.oracle.com/javase/tutorial/java/generics/inheritance.html |
| Collections | Collections s4-18 | https://docs.oracle.com/javase/tutorial/collections/interfaces/set.html |
| Reflection | Reflection s2-14 | https://docs.oracle.com/javase/tutorial/reflect/member/ctorInstance.html |
| TCP, UDP and sockets | Sockets s5-12; class test Q11 | https://docs.oracle.com/javase/tutorial/networking/sockets/readingWriting.html |
| RMI: components and steps | RMI s2-6 | https://docs.oracle.com/javase/tutorial/rmi/overview.html |
| RMI architecture and the remote object model | RMI2 s2-9 | https://docs.oracle.com/javase/9/docs/specs/rmi/objmodel.html |

## Read-checked questions (88)

| Question | Slides |
|---|---|
| S1-01 waterfall | SDLC s12 |
| S1-02 when waterfall | SDLC s12; class test Q1 |
| S1-03 RAD | SDLC s14 |
| S1-04 prototyping | SDLC s13 |
| S1-05 Scrum | SDLC s16; class test Q2 |
| S1-06 navigator | SDLC s17; class test Q8 |
| S1-07 inner vs static nested | Nested classes s8-12; class test Q3 |
| S1-09 local classes | Nested classes s15-16 |
| S1-10 anonymous classes | Nested classes s17-21 |
| S2-01 threads | Concurrency1 s6-8 |
| S2-02 race condition | Concurrency1 s17-28 |
| S2-04 liveness | Concurrency1 s11; Concurrency2 s3-7 |
| S2-05 starvation | Concurrency2 s5 |
| S2-06 wait vs sleep | Concurrency2 s15 |
| S2-07 thread lifecycle | Concurrency2 s16, s23 |
| S2-08 yield | Concurrency2 s18 |
| S2-09 notify | Concurrency2 s9-12 |
| S2-10 Lock interface | Concurrency2 s21-22 |
| S3-01 thread confinement | Concurrency3 s14 |
| S3-02 volatile | Concurrency3 s10-11 |
| S3-04 publishing | Concurrency3 s12-13, s20 |
| S3-05 V-model unit tests | Testing s4, s7 |
| S3-06 testing levels | Testing s8-12 |
| S3-07 white vs black box | Testing s16 |
| S3-09 static testing | Testing s15 |
| S4-01 Right-BICEP | JUnit s5-7 |
| S4-02 good tests | JUnit s8 |
| S4-03 failing tests | JUnit s14, s18 |
| S4-04 annotations | JUnit s11, s19; Test Suites s11 |
| S4-05 when to mock | Test Suites s4 |
| S4-06 TDD | Test Suites s14-15; class test Q6 |
| S4-07 categories | Test Suites s12-13 |
| S4-08 mock steps | Test Suites s4-7 |
| S5-01 why version control | VC s5, s8 |
| S5-02 centralised vs distributed | VC s6, s10 |
| S5-03 VCS good practice | VC s20 |
| S5-04 strict locking | VC s17 |
| S5-05 merging | VC s13-16 |
| S5-06 polling vs events | Events s5 |
| S5-07 delegation model | Events s9 |
| S5-08 listeners | Events s9, s12-13 |
| S5-09 notification signature | Events s13, s15 |
| S7-01 design patterns | Design Patterns1 s4-5 |
| S7-02 creational | Design Patterns1 s6 |
| S7-03 factory vs abstract factory | Design Patterns1 s25 |
| S7-04 builder | Design Patterns2 s12-13 |
| S7-05 singleton | Design Patterns2 s14-15; class test Q4 |
| S7-06 factory roles | Design Patterns1 s20 |
| S7-08 factory vs builder | Design Patterns2 s12 |
| S8-01 decorator features | Design Patterns3 s8-16; class test Q7 |
| S8-02 decorators | Design Patterns3 s16 |
| S8-03 structural | Design Patterns1 s6 |
| S8-04 command roles | Design Patterns3 s17-19 |
| S8-05 generics advantages | Generics s3; class test Q5 |
| S8-07 type erasure | Generics s15-16 |
| S8-08 generic types | Generics s7-14 |
| S9-01 set bulk operations | Collections s5-7 |
| S9-02 set implementations | Collections s8 |
| S9-03 queue methods | Collections s14-15 |
| S9-05 what reflection can do | Reflection s2, s13 |
| S9-06 getFields | Reflection s6 |
| S9-08 newInstance | Reflection s9 |
| S10-01 TCP | Sockets s5 |
| S10-02 TCP and UDP | Sockets s5-6 |
| S10-03 socket steps | Sockets s9; class test Q11 |
| S10-04 ports | Sockets s7-8 |
| S10-05 RMI application | RMI s2 |
| S10-06 RMI components | RMI s4 |
| S10-07 remote service steps | RMI s6 |
| S10-08 remote interface | RMI s5, s10 |
| S11-01 RMI layers | RMI2 s7 |
| S11-02 passing references | RMI2 s8 |
| S11-03 copy or reference | RMI2 s9 |
| S11-04 stubs | RMI2 s7, s11 |
| S11-05 class loaders | RMI2 s3 |
| S11-06 dynamic code loading | RMI2 s2 |
| SM1-01 V-model drawbacks | Testing s14 |
| SM1-02 anonymous classes | Nested classes s17-21 |
| SM1-03 volatile vs atomic | Concurrency3 s5-11 |
| SM1-04 mock objects | Test Suites s3-4 |
| SM1-05 abstract factory | Design Patterns1 s21-25 |
| SM1-06 remote vs local | RMI2 s9 |
| SM2-01 agile advantages | SDLC s18 |
| SM2-02 deadlock | Concurrency2 s3-4 |
| SM2-03 JUnit lifecycle | JUnit s19 |
| SM2-04 decorator roles | Design Patterns3 s9-18 |
| SM2-05 heap pollution | Generics s17-18 |
| SM2-06 server sockets | Sockets s7-8, s12 |

# ECM2426 Network and Computer Security (added 2026-12-19)

A recall and calculation drill: the real exam is written (4 × 25 marks, no MCQs). Written from the 2026 handouts in `Downloads\security` (H01-H20, chapters 05-06), the Jan 2023 paper with commentary and the Jan 2024 paper. The week-4 handouts (H07 hash functions and signatures, H08 certificates and PKI) arrived on 2027-01-01; see "Week-4 handouts" below. The older hashing, signature and PKI questions (SC2-15, SC2-17 to SC2-20) were written from the past papers and standard definitions, and were re-read against H07 and H08 that day: all agree.

**Machine-checked:** numeric answers (PIN and repeated-attempt probabilities, RBAC compositions, Bell-LaPadula dominance and access, XOR, Vigenère, Feistel, RSA key/encrypt/decrypt/homomorphism, key counts, DAST likelihoods) are computed in Python on every option.

- Machine-checked: 16 (SC1-06, SC1-07, SC1-10, SC1-11, SC1-13, SC1-14, SC2-02, SC2-05, SC2-07, SC2-10, SC2-11, SC2-12, SC2-13, SC2-16, SC4-31, SC4-32).
- Read-checked: 83, listed below with their slides.

## Knowledge-card links (14 pages, all opened on 2026-12-19)

| Card | Slides | Link |
|---|---|---|
| CIA and authentication | H01; H03 part 1 | https://en.wikipedia.org/wiki/Information_security |
| Access control: matrix, DAC, RBAC | H03 part 2 | https://en.wikipedia.org/wiki/Role-based_access_control |
| MAC and Bell-LaPadula | H03 part 2 | https://en.wikipedia.org/wiki/Bell%E2%80%93LaPadula_model |
| Classical ciphers and the one-time pad | H04 | https://en.wikipedia.org/wiki/One-time_pad |
| Feistel, DES, AES and modes | H05 | https://en.wikipedia.org/wiki/Feistel_cipher |
| RSA | H06 | https://en.wikipedia.org/wiki/RSA_cryptosystem |
| Hashes, signatures, certificates | H07 s8, s10-11, s16-17; H08 s5, s10; Jan 2023/2024 papers | https://en.wikipedia.org/wiki/Cryptographic_hash_function |
| Protocol design and attacks | Ch05 | https://en.wikipedia.org/wiki/Needham%E2%80%93Schroeder_protocol |
| AnB, Dolev-Yao and OFMC | Ch06 | https://en.wikipedia.org/wiki/Dolev%E2%80%93Yao_model |
| Software security, SDL and secure design | H13 | https://cwe.mitre.org/about/index.html |
| Threat modelling and STRIDE | H14 | https://en.wikipedia.org/wiki/STRIDE_model |
| Injection and access-control flaws | H15-16 | https://owasp.org/Top10/2025/A05_2025-Injection/ |
| SAST, DAST and fuzzing | H17-18 | https://en.wikipedia.org/wiki/Fuzzing |
| Supply chain, AI and disclosure | H19-20 | https://en.wikipedia.org/wiki/Coordinated_vulnerability_disclosure |

## Read-checked questions (83)

| Question | Slides |
|---|---|
| SC1-01 integrity | H01 |
| SC1-02 lockout | H01; Jan 2023 Q1 |
| SC1-03 authentication | H03 part 1 |
| SC1-04 two-factor | H03 part 1 |
| SC1-05 biometrics | H03 part 1 |
| SC1-08 Unix permissions | H03 part 2 |
| SC1-09 DAC | H03 part 2 |
| SC1-12 RH direction | H03 part 2 |
| SC1-15 why no write down | H03 part 2 |
| SC1-16 privacy | H01; H03 part 1 |
| SC1-17 break-glass | H03 part 2 |
| SC1-18 MAC vs DAC | H03 part 2 |
| SC2-01 OTP conditions | H04 |
| SC2-03 key reuse | H04 |
| SC2-04 OTP integrity | H04 |
| SC2-06 transposition | H04 |
| SC2-08 DES and AES | H05 |
| SC2-09 ECB | H05 |
| SC2-14 encrypt for Bob | H06 |
| SC2-15 sign | H06 |
| SC2-17 collision resistance | Jan 2023/2024 papers |
| SC2-18 password storage | Jan 2023 paper; H15-16 |
| SC2-19 HTTPS padlock | Jan 2024 paper |
| SC2-20 certificate | Jan 2023/2024 papers |
| SC2-21 substitution | H04 |
| SC3-01 intruder | Ch05 |
| SC3-02 nonce | Ch05 |
| SC3-03 Lowe's fix | Ch05 |
| SC3-04 Denning-Sacco | Ch05 |
| SC3-05 AnB goals | Ch06 |
| SC3-06 minimal knowledge | Ch06 |
| SC3-07 DecSym | Ch06 |
| SC3-08 OpenSig | Ch06 |
| SC3-09 OFMC results | Ch06 |
| SC3-10 reflection | Ch05 |
| SC3-11 type flaw | Ch05 |
| SC3-12 Diffie-Hellman | Ch05 |
| SC3-13 Rice | Ch06 |
| SC3-14 infinite state | Ch06 |
| SC3-15 OFMC trace | Ch06 |
| SC3-16 PKI limits | Ch05 |
| SC3-17 Abadi-Needham | Ch05 |
| SC3-18 binding names | Ch05 |
| SC4-01 CWE CVE CVSS | H13 |
| SC4-02 weakness vs vulnerability | H13 |
| SC4-03 SDL design phase | H13 |
| SC4-04 shift left | H13 |
| SC4-05 good requirement | H13 |
| SC4-06 design principles | H13 |
| SC4-07 complete mediation | H13; H15-16 |
| SC4-08 STRIDE spoofing | H14 |
| SC4-09 STRIDE repudiation | H14 |
| SC4-10 STRIDE mapping | H14 |
| SC4-11 risk treatment | H14 |
| SC4-12 trust boundary | H14 |
| SC4-13 defence in depth | H13 |
| SC4-14 threat modelling output | H14 |
| SC4-15 SQLi fix | H15-16 |
| SC4-16 payloads | H15-16; Jan 2024 Q4 |
| SC4-17 int can't inject | H15-16; Jan 2023 Q4(d) |
| SC4-18 stored XSS | H15-16 |
| SC4-19 IDOR | H15-16 |
| SC4-20 path traversal | H15-16 |
| SC4-21 SSRF | H15-16 |
| SC4-22 client-side price | H15-16 |
| SC4-23 reset tokens | H15-16 |
| SC4-24 fail open | H15-16 |
| SC4-25 pickle | H15-16 |
| SC4-26 debug in production | H15-16 |
| SC4-27 code review method | H15-16; Jan 2023 commentary |
| SC4-28 logging | H15-16 |
| SC4-29 SAST branch | H17-18 |
| SC4-30 false positives | H17-18 |
| SC4-33 fuzzing kinds | H17-18 |
| SC4-34 sanitisers | H17-18 |
| SC4-35 testing risks | H17-18 |
| SC4-36 SCA | H15-16 |
| SC4-37 slopsquatting | H19 |
| SC4-38 AI agents | H19 |
| SC4-39 CVD | H20 |
| SC4-40 markets | H20 |
| SC4-41 SDL response | H20 |
| SC4-42 deny-list | H17-18; Jan 2024 Q4 |

# Flashcards (added 2026-12-19)

One Cards deck per course: COM2413 132, ECM2419 139, ECM2414 79, ECM2426 53 (403 cards in `src/cards/`).
No card brings in a new fact. Each one restates a single source the app already has, and is shown under that source's reference:
- **Databases, Software Dev, Security:** one "knowledge you need" card. The card shows its slide or handout refs and its link, the same links listed above.
- **Haskell:** one question from the Ch 7, Basic functions or Chapters paper (its answer, explanation, reference line and the checked side claims in its whys), or the Ch 7 paper's method steps. The card shows the question id and whether GHC checked it.

How the cards were checked:
1. **Word check, run on every build** (`src/cards/check.py`): every content word on a card, front and back, must appear in its source (any word form). Words that only phrase a question ("what", "which", "type"...) are allowed. Fact-carrying words ("not", "only", "all", "first", "same") are checked too. While the decks were written, the check caught words with no source behind them ("paid", "made", "might", "only", "same", "does not"), and those cards were reworded.
2. **Self-test, run on every build:** a made-up fact is planted on every card, and the check must catch all 403.
3. **Coverage:** every knowledge card of the three MCQ courses has at least one flashcard, and every topic has at least three.
4. **Read by hand:** a word check cannot see a fact turned round using words the source also uses, so every card was read against its source. That reading caught one card ("a greedy thread keeps the resource"), which was reworded to the slide's meaning.

The older hashing, signature and PKI cards were written from the past papers; they were re-read against H07 and H08 on 2027-01-01 and agree.

## Clarity rewrite (2026-12-19, later)

Cards such as "DAC vs RBAC?" (answer: a formula) and "How should passwords be stored?" (store them how, and why?) could not be understood without the course in your head. Cards come up in random order, so each one must stand on its own.

- **Clarity check, run on every build** (`src/cards/clarity.py`): a front has at least 6 words and says what kind of answer is wanted; a back has at least 8 words, so it is an answer and not a fragment; every acronym on a card is spelled out **on that same card**. A capitalised term the check doesn't know fails the build until it is added to the glossary or to the list of plain words (SQL keywords, proper names such as RSA and ANSI-SPARC). The self-test plants a bare label, a fragment answer and an unknown acronym on every card, and must catch all three on all 403.
- **Before the rewrite**, the check failed 200 of 403 cards (Haskell 40, Databases 72, Software Dev 46, Security 42). **After**, it fails none. 302 cards got new text. Card ids are unchanged (checked against the previous commit), so saved progress stays attached.
- **Knowledge cards rewritten in plain language** (all 14 Security cards; additions to the Software Dev and Databases cards). The additions explain facts the cards already stated. The word check still holds every flashcard to its knowledge card, so the knowledge cards and the MCQ feedback became clearer too.
- **Question-framing words** ("Java", "pattern", "steps", "in order", "database", "relational algebra"...) were added to the word check's allowed list in `src/cards/check.py`. They name the subject or shape of a question and carry no fact. Fact-carrying words ("not", "only", "all", "same", "both", "every", "never", "must") are still checked.

### Flashcard glossary (52 acronyms)

`GLOSS` in `src/cards/clarity.py` holds names only (what the letters stand for). A card may use the words of its acronyms' full names on top of its own source. Most are standard textbook names, and the knowledge-card pages above use them: Role-based access control (DAC, MAC, RBAC), ACID, CAP theorem (CAP, BASE), Standard RAID levels, Database normalization (1NF to BCNF), Two-phase locking, Feistel cipher / RSA pages (DES, AES), Needham–Schroeder protocol (NSPK), STRIDE model, CWE about page (CWE, CVE). These pages were **not** reopened for the rewrite.

Opened and checked for the rewrite (2026-12-19):
- OFMC = **Open-source Fixed-point Model Checker**: Mödersheim & Viganò, "The Open-Source Fixed-Point Model Checker for Symbolic Analysis of Security Protocols", FOSAD 2009 ([researchr](https://researchr.org/publication/ModersheimV09-0/authors), [author's PDF](https://www.imm.dtu.dk/~samo/ofmc-fosad.pdf)). It succeeded the older "On-the-Fly Model Checker" of the same initials.

### New explanations in the Security knowledge cards, and where they were checked
| Added explanation | Page opened 2026-12-19 | Result |
|---|---|---|
| Store passwords salted and slowly hashed (Argon2id, bcrypt), never in plain text; a salt is a unique random value per password; a slow hash makes each guess expensive | [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) | confirmed |
| Reflected cross-site scripting (XSS) comes back in the response to a crafted request; stored XSS is saved on the server and shown to other users | [OWASP: Cross Site Scripting](https://owasp.org/www-community/attacks/xss/) | confirmed |
| CWE-22 path traversal = reaching files outside the intended folder | [CWE-22](https://cwe.mitre.org/data/definitions/22.html) | confirmed |
| CWE-918 Server-Side Request Forgery (SSRF) = making the server send requests the attacker chooses | [CWE-918](https://cwe.mitre.org/data/definitions/918.html) | confirmed |
| IDOR (CWE-639): the server must still check authorisation | [CWE-639](https://cwe.mitre.org/data/definitions/639.html) | confirmed. "Random IDs don't fix it" is **not** on that page: it comes from the course handout (H15-16) and was on the original card. |
| A nonce is a fresh random number, used once (stops replays) | [Cryptographic nonce](https://en.wikipedia.org/wiki/Cryptographic_nonce) | confirmed |
| AI assistants hallucinate package names; attackers can register those names | [Slopsquatting](https://en.wikipedia.org/wiki/Slopsquatting) | confirmed. The first draft said "with malicious code"; the page doesn't say that, so it was removed. |
| Two-factor = two different categories: know (password), have (phone/token), are (fingerprint) | [Multi-factor authentication](https://en.wikipedia.org/wiki/Multi-factor_authentication) | confirmed |

Other additions are restatements of facts the cards already had: worked examples such as "100 users need 4,950 keys" and "Secret {Army} does not dominate Confidential {Navy}", one-line meanings of the five secure design principles and of the AnB channel arrows, and the trust-boundary example. Read-checked only.

# Term cards, Names decks and gap questions (added 2026-12-29)

The student could explain mechanisms but not name them in the exam's words, so cards that ask for a named list became **term cards**: the back shows the names only, "More detail" shows each name with its meaning, and every term also becomes a reverse card in the course's **Names** deck (meaning on the front, the name on the back). Like every card, each name and meaning passes the word check against its knowledge card, so where a meaning needed words the card lacked, the knowledge card was extended **from the 2026/27 slides themselves** (text extracted with `pdftotext` and read on 2026-12-29). Slide wording was kept, including the slides' own names where they differ from the Java API: the thread lifecycle is **New, Runnable, Running, Terminated (Dead)** plus **Waiting, Sleeping, Blocking**. Concurrency2 s16 writes Dead; its s17 state diagram (an image, rendered and read on 2026-12-30) writes **Terminated (Dead)**, Waiting (Blocked) and Timed Waiting, so since 2026-12-30 the app says Terminated (Dead), as the student asked.

## Slide audit (2026-12-30)

The student asked that every ECM2414 question follow what was taught. All 25 PDFs in `Downloads\software dev` were extracted with PyMuPDF; every bold term in `sd/know.py` and every term-card name was searched for in the slide text, image-only slides were rendered and read, and all 90 weekly and 12 mock questions were reread against their slide refs. Changes:
- Thread lifecycle: Dead → **Terminated (Dead)** (knowledge card, term card, S2-07 why, S2-11 explanation).
- Version control: "optimistic control" → **optimistic locking** (VC s17, the slide's own name).
- Lambdas: Oracle's names "parameter list", "arrow token" and "functional interface" are not on the slides and were removed; the card now uses the slides' `(arguments) -> {body}` (arguments, arrow, body) and the slides' own uses with `Runnable` (Concurrency1 s10, s13) and `IntegerMath` (Concurrency3 s19). The term card "Where can a lambda be used" became a plain card, so its two Names cards (`F-sd-lambda-3.0`, `.1`) are gone.
- SDLC: SDLC s9-10 list five phases (requirements analysis, design, implementation, testing, evolution) and no deployment, but the **official mark scheme** of the Jan 2025 exam (`Downloads\25-26 Jan-ECM2414 - Solutions.pdf`, header "ECM2414-24-25 Jan", read 2026-12-30), Section B Q1 (12 marks), gives 2 marks each to six: Requirements Analysis, System Design, Implementation, Testing, **Deployment**, Evolution – Maintenance. The SDLC term card (`F-sd-sdlc-6`) now lists those six; Deployment and Evolution are its terms 5 and 6 (no synced progress was on `.5`, so nothing moved).
- Thread lifecycle, mark scheme: the same paper's Section B Q2 (18 marks: 2 per state, 1 per explanation) wants New, Runnable, Blocked, Waiting, Timed Waiting, Terminated, with its one-line explanations. New card `F-sd-wait-sleep-6` ("Exam answer") gives them; the slide card `F-sd-wait-sleep-5` stays, its front now saying it is the lecture slide's diagram. Its Section A Q5 also lists "Terminated state".
- Left as they are: British spellings (behavioural, favour) of the slides' American ones.

## Knowledge cards extended from the slides

| Card | What was added | Slides |
|---|---|---|
| sd-nested | the four kinds of nested class | Nested classes s3, s8 |
| sd-wait-sleep | the lifecycle states and what each means | Concurrency1 s15-16 |
| sd-testing-kinds | function/method coverage; edge and corner cases; limits of testing; the five testing categories | Testing s15, s20, s24, s26 |
| sd-mock-tdd | test suites, JUnit 4 categories, invariants | Test Suites s11-15 |
| sd-generics | upper and lower bounds, wildcard, raw type, non-reifiable types, heap pollution | Generics s13-18 |
| sd-collections | core interfaces, List implementations | Collections s4-12 |
| sd-patterns | the five OO design principles; what each category deals with | Design Patterns1 s6; Design Patterns3 s21 |
| sd-factory, sd-builder-singleton, sd-decorator-command | the roles of Factory method, Builder, Decorator and Command | Design Patterns1 s18-19; Design Patterns2 s5-9; Design Patterns3 s9-19 |
| sd-rmi2 | what each RMI layer and class loader does | RMI2 s3, s7 |
| sd-sdlc | the SDLC broad categories; the four methodologies | SDLC s10-11 |
| eer, ra-set, cc-families, backup, nosql (Databases) | Optional participation; "set operations"; the optimistic phases in order; "a full backup copies the whole database"; partition tolerance | L06, L10, L17, L18, L20 (partition tolerance is the standard CAP definition: [CAP theorem](https://en.wikipedia.org/wiki/CAP_theorem), not reopened) |
| sec-cia | context as the fourth factor (your current location) | H03 part 1 s7 |
| sec-sdl | the slide definitions of the five secure design principles | H13 s15 |
| sec-stride | the four risk treatments and what each means | H14 s12, s24 |
| sec-formal | what each Dolev-Yao rule derives | Ch06 p237-238 |
| sec-injection | what CWE-862 means | H15-16 s6 |

## New knowledge cards (links opened 2026-12-29)

| Card | Slides | Link | Checked |
|---|---|---|---|
| sd-lambda: Lambda expressions | Concurrency3 s16-20 | https://docs.oracle.com/javase/tutorial/java/javaOO/lambdaexpressions.html | The page lists the three parts (a comma-separated parameter list in parentheses, the arrow token `->`, a body that is a single expression or a statement block), says statements must be in braces with `return`, and defines a functional interface as "any interface that contains only one abstract method". Since 2026-12-30 the card uses only the slides' words (see "Slide audit"); this link backs the Java facts. |
| sec-owasp: OWASP Top 10:2025 | H15-16 | https://owasp.org/Top10/2025/ (redirects to top10.owasp.org/2025/) | The A01-A10 list and order match the handout; the About page gives the name "Open Worldwide Application Security Project". The site calls A09 "Security Logging and Alerting Failures"; the handout writes "&". |

Glossary additions: OWASP (confirmed above), SDLC, JVM, IP, AP, PA, UA, RH: standard names already used in the slides and knowledge cards.

## New questions (13): one machine-checked, the rest read-checked

| Question | Slides | Check |
|---|---|---|
| S2-11 lifecycle state names | Concurrency1 s15-16 | read |
| S3-10 lambda syntax | Concurrency3 s17-19 | **Java**: every option compiled against `IntegerMath` (`--java`) |
| S3-11 edge vs corner case | Testing s24-25 (the slide's own activity) | read |
| S4-09 invariants | Test Suites s15 | read |
| S8-09 generics terms | Generics s13-18 | read |
| S8-10 decorator roles | Design Patterns3 s9-14 | read |
| SC4-43 to SC4-46 OWASP categories, failing open | H15-16 (A02, A06, A09, A10 slides with their CWEs) | read |
| SC4-47 risk treatment | H14 s24 | read |
| SC4-48 design principles | H13 s15 | read |
| SC3-19 Dolev-Yao rule names | Ch06 p237 | read |

# UML class diagram cards (added 2026-12-30)

The ECM2414 exam can ask for a diagram drawn by hand, marked on the right classes, responsibilities and relationships. Four Cards-deck cards ask for the class diagram of a pattern; the back says what to draw and shows the diagram, drawn by `src/cards/uml.py` from the slide's own **generic** diagram (the same class names, compartments, methods and line styles). The slides were rendered to images with PyMuPDF and looked at on 2026-12-30. Every class name, method and label in a diagram passes the word check against its knowledge card, and each knowledge card was extended from the slide:

| Card | Diagram | Slide | Differences from the slide |
|---|---|---|---|
| sd-factory | Factory method | Design Patterns1 s20 | none |
| sd-builder-singleton | Builder | Design Patterns2 s4 | none |
| sd-decorator-command | Decorator | Design Patterns3 s11 | the lines from ConcreteComponent1, ConcreteComponent2 and Decorator to the `<<interface>>` Component are dashed (realization) where the slide draws them solid; the slide's example labels (Beverage, Mocha...) are left out, since the roles cards cover them |
| sd-decorator-command | Command | Design Patterns3 s18 | ConcreteCommand to the `<<interface>>` Command is dashed (realization) where the slide draws it solid; the example labels (Light, Remote Controller...) are left out |

**Abstract Factory** (Design Patterns1 s24) also has a diagram on the slides. It was left out: its nine classes and crossing lines could not be drawn legibly at phone size.

The key under each diagram (which line means which relationship) is not on the slides. It was checked against [Class diagram](https://en.wikipedia.org/wiki/Class_diagram) (Wikipedia, opened 2026-12-30), "Relationships": generalization/inheritance is a hollow triangle at the superclass end; realization is a dashed line with a hollow triangle at the interface end; an association is a solid line, an open arrowhead showing it can be navigated that way; a dependency is a dashed line with an open arrow from client to supplier; aggregation is a hollow diamond at the containing class. That page does not say abstract classes are written in italics; that convention is taken from the slides, which put the abstract Creator and Product in italics (Design Patterns1 s18, s20).

# Knowledge page keywords (added 2026-12-31)

664 keywords (Databases 229, Software Dev 202, Security 233) in `src/kw/`. Each one shows the slides it comes from and the link of its knowledge card, listed in the sections above.

**How they were checked:**
- `python build.py --slides` compares every content word of a keyword's name, meaning, pros and cons with the text of the slides it cites and its knowledge card. All 652 keywords of 2026-12-31 pass, and a fact planted on each one is caught. The 12 added on 2027-01-01 ("Protocol attacks and fixes by name", below) have not been through it yet.
- 154 entries also use words that are not on their slides. Those words were read against the slide one by one and are listed on the entry's `!` line.
- This is a word check, not a meaning check. The arrow labels, box titles and "Picture it" comparisons are not covered by it; they were checked by reading.
- Pros and cons are given only where the slides or a knowledge card support them, so many keywords have none.

**Outside source:** *Social engineering* (H03 part 1 s9 is only a video link) was written from [Social engineering (security)](https://en.wikipedia.org/wiki/Social_engineering_(security)) (Wikipedia, opened 2026-12-31).

**Hash functions, signatures, certificates and key length** cite H07 and H08 since 2027-01-01.

# Week-4 handouts: hashing, signatures, certificates, key length (added 2027-01-01)

From `2026-ecm2426-handout-07 Hash functions and digital signatures.pdf` and `...-08 Certificates, PKI and practical trust.pdf` in `Downloads\security`.

| Card | Slides | Link (opened 2027-01-01) | Checked |
|---|---|---|---|
| sec-hashfn: Hash functions and checksums | H07 s6-10 | https://en.wikipedia.org/wiki/Secure_Hash_Algorithms | The page lists SHA-1 as no longer approved, SHA-2 (SHA-256) and SHA-3. The LRC example is computed |
| sec-integrity: Hash, MAC or signature; hybrid encryption | H07 s3-5, s14-20 | https://en.wikipedia.org/wiki/Message_authentication_code | The page says MACs do not offer non-repudiation with a shared key, while signatures do. Hybrid encryption: also https://en.wikipedia.org/wiki/Hybrid_cryptosystem |
| sec-pki: Certificates and PKI in practice | H08 s3-12 | https://en.wikipedia.org/wiki/Public_key_infrastructure | The page describes the roles of the CA and RA. Reasons to revoke: also https://en.wikipedia.org/wiki/Certificate_revocation_list. Short lifetimes: the Jan 2023 official answer |
| sec-keysearch: Key length and exhaustive key search | H08 s13-15 | https://en.wikipedia.org/wiki/Brute-force_attack | Every time in the card was recomputed from 2^(k-1) / r |

**Questions (13):** machine-checked on every option: SC2-25 (RSA signature), SC2-28 (LRC), SC2-33 (extra key bits), SC2-34 (average search time). Read-checked: SC2-22, SC2-23, SC2-24, SC2-26, SC2-27, SC2-29, SC2-30, SC2-31, SC2-32.

**Flashcards:** 13 new ones, two of them term cards (9 more in the Names deck). **Knowledge page:** 13 new keywords.

Glossary additions: CRL, PKI, RA, LRC, SHA, MD5, and a second full name for MAC (message authentication code, next to mandatory access control).

# Protocol attacks and fixes by name (added 2027-01-01)

The Knowledge page's Security topic *Attacks and fixes by name*: 12 new keywords (3 of them in *Formal analysis*), and the matching lines in the knowledge cards sec-protocols and sec-formal. Written in a cloud session **without the lecture PDFs**, so the facts come from questions already in the bank, which were written from the handout, and from Mödersheim's [Protocol Security Verification Tutorial](https://www.imm.dtu.dk/~samo/OFMC-tutorial.pdf) ("the tutorial", opened 2027-01-01). Checked by reading only: **run `python build.py --slides` on the PC, and add slide numbers to these 12 entries.**

| Keyword | From | Handout |
|---|---|---|
| Lowe's attack | SC3-03, SC3-04, SC3-15 | Ch05, Ch06 |
| Needham-Schroeder (NSCK), Denning-Sacco attack, Denning-Sacco fix | SC3-04; the tutorial p13-15 shows the protocol (as NSSK), the attack and Denning and Sacco's own fix with B's nonce | Ch05 |
| Signed half-keys | SC3-12 | Ch05 |
| Type tags | SC3-11 | Ch05 |
| Name or direction marker | SC3-10 | Ch05 |
| Abadi-Needham principle | SC3-17 | Ch05 |
| Attack trace | SC3-15, the tutorial p6-12 | Ch06 |
| secrets, weak_auth, strong_auth | the tutorial p6, p9-12 (OFMC's output) and its description of the three kinds of goal | not checked against a handout |

*Denning-Sacco fix*, *Signed half-keys*, *Type tags* and *Name or direction marker* are this app's short labels for the fixes, not names seen on a slide.

# Exam techniques for Security Question 4 code (added 2027-01-01)

Seven entries in the last Security topic of the Knowledge page, and 17 questions (SC4-49 to SC4-65).

**Where the method comes from:** the ECM2426 past papers and the official 2023 commentary, as summed up by the student. It is exam method, not slide text, and the app says so on each entry. **The 2020, 2024 and 2025 answers behind it are the student's own worked ones: those papers have no official key.** The papers were not open in the session that wrote this section.

**Slides cited as support:** H15-16 s5 and s10 (deny by default, next to allow-lists), s23-26 (injection, XSS, fixes) and H17-18 s17-27 (SAST, DAST). The page numbers are the ones existing keywords already cite for the same facts. The PDFs were not available in that session, so `--slides` has not been run on this section yet. Exam-method entries only have their pages looked up there, not their words.

**The programs are new**, written in the style of the papers. None is a past-paper program.

**Machine-checked on every option (15),** by `src/sec/codecheck.py`, which runs the program shown:

| Questions | Check |
|---|---|
| SC4-49 to SC4-55 (vulnerable or not) | Attacked through every input and through stored database text. SQL injection counts only if a query really reads a secret table; XSS only if a tag comes back unchanged |
| SC4-56 type hints | Called with the text: a TypeError on line 2, and no query run |
| SC4-57, SC4-58 tool likelihood | Counted by running the program over a smaller range: 2,048 values of `n`, and all 10 values of `level`. Static = 1 is the rule from H17-18, not a count |
| SC4-59 placeholder or `%` | Each line is run with normal input and with attacks (`%s` is translated to SQLite's `?`) |
| SC4-61 XSS fix | Each expression is run on three attack tags |
| SC4-62 filter | Each nickname is run through the filter |
| SC4-63 login bypass | The query is run, and the rows it matches are counted |
| SC4-65 `range(0, n)` | Each call is run |

**Checked only by reading (2):** SC4-60 (why `?` is secure) and SC4-64 (the page that answers late). For SC4-64, the same string was also run once on SQLite with a stand-in `SLEEP`: the joined query called it, and the `?` version did not.

**The side claims in the explanations** were run too: the fixed version of each vulnerable program passes the attacks, `^[a-z0-9]+$` stops `bob<script>`, and SC4-56 without line 2 does send `1 OR 1=1` to the database.

**One detail left out of the app:** in Python, `$` also matches just before a newline at the very end, so `^([a-z0-9]*)$` accepts `bob` plus one newline. `<script>` still can't pass. `re.fullmatch` has no such gap.
