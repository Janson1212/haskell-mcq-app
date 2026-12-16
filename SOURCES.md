# Sources

Where the knowledge comes from. COM2413 Haskell (the Ch 7 and Basics papers) is first; [ECM2419 Databases](#ecm2419-database-theory-and-design) follows. Every link below was opened on 2026-12-16,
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
