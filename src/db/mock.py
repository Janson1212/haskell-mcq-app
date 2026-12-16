"""ECM2419 mock papers in the Jan 2027 Section A format: 20 questions x 2 marks, some with
more than one correct answer (all-or-nothing). Original questions, not copied from past
papers, and not repeats of the weekly bank. Same question format as weekly_a.py."""
import sqlite3
from collections import Counter
from dbcheck import (ra, ra_rows, sql_try, sql_after, closure, keys, nf, fdset, implies, serializable,
                     to_run, recover, restore_chain, blp_read)
from fixtures import HOTEL_DB, HOTEL_SQL, SHOP
from weekly_a import Q, strip
from weekly_b import SQL, SHOP_CUSTOMERS

HOTEL_TABLES = """Hotel                     Room
hotelNo hotelName city    roomNo hotelNo type          price
1       Grand     Exeter  101    1       Premier Suite 300
2       Quay      Bristol 102    1       Double        120
3       Moor      Exeter  201    2       Double        90
                          202    2       Single        60
Guest                     301    3       Premier Suite 280
guestNo guestName
7       Adam Jones        Booking
8       Bea Lee           hotelNo guestNo dateFrom   roomNo
10      Cara Ng           1       7       2026-01-03 101
                          2       7       2026-02-10 202
                          3       8       2026-02-11 301"""


def HRA(expected):
    """Option is an RA expression over the hotel tables; correct iff it gives `expected`."""
    return lambda t: ra_rows(HOTEL_DB, strip(t)) == expected


def _fd_opt(t):
    l, r = strip(t).replace("→", "->").split("->")
    return l, r


def _fd_list(text):
    """'A → B, B → C' or 'A, B → C' -> fdset string handling commas inside left sides."""
    parts, cur = [], []
    for tok in text.replace("→", "->").split(","):
        cur.append(tok)
        if "->" in tok:
            parts.append(",".join(cur)); cur = []
    return fdset(";".join(parts))


def _schedule3():
    """L17 schedule 3 and both serial orders, X=20, Y=30 at the start."""
    X, Y = 20, 30
    t1y = Y                      # T1: R1(Y)
    t2x = X                      # T2: R2(X)
    Y = t2x + Y                  # T2: R2(Y); Y := X + Y; W2(Y)
    X = X + t1y                  # T1: R1(X); X := X + Y (its own copy of Y)
    s3 = (X, Y)
    a = (20 + 30, (20 + 30) + 30)          # T1 then T2
    b = (20 + (30 + 20), 30 + 20)          # T2 then T1
    return s3, a, b


def _session_rollback():
    """L16 s15: insert + commit, then update + rollback, read inside the same session."""
    con = sqlite3.connect(":memory:", isolation_level=None)
    con.execute("CREATE TABLE EMP(empNo INT PRIMARY KEY, ename TEXT, job TEXT, sal INT)")
    con.execute("BEGIN"); con.execute("INSERT INTO EMP VALUES (1012,'MILLER','CLERK',3000)"); con.execute("COMMIT")
    con.execute("BEGIN"); con.execute("UPDATE EMP SET sal = 3500, job = 'MANAGER' WHERE empNo = 1012")
    before = con.execute("SELECT sal, job FROM EMP WHERE empNo = 1012").fetchone()
    con.execute("ROLLBACK")
    after = con.execute("SELECT sal, job FROM EMP WHERE empNo = 1012").fetchone()
    return before, after


MAC_ROW = {"Name": ("Smith", "U"), "Salary": ("40000", "C"), "JobPerformance": ("Fair", "S")}


def _mac_view(clearance):
    return {k: (v if blp_read(clearance, c) else "NULL") for k, (v, c) in MAC_ROW.items()}


MOCK1 = [
Q(id="M1-01", topic="M1", name="system catalogue", tags=["dbms"],
  prompt="When the structure of the stored data changes, the DBMS can keep application programs working by providing the mapping between programs and stored data. Which DBMS component holds the descriptions it uses for this?",
  options=[("The system catalogue", "Right (L02 s27): the catalogue holds the metadata, i.e. the descriptions of the data."),
           ("The transaction log", "The log records changes for recovery, not data descriptions."),
           ("A clustered index", "An index speeds up access; it does not describe the schema."),
           ("Each application program's own file definitions", "That is the file-based approach, the cause of program-data dependence.")],
  ans=[0], explain="Improved maintenance through data independence: the DBMS separates data management from application programs.",
  know=["independence", "dbms-pros-cons"], src="L02 s27"),

Q(id="M1-02", topic="M1", name="ER is conceptual", tags=["architecture"],
  prompt="The Entity-Relationship model is the typical example of which category of data model?",
  options=[("Conceptual data model", "Right (L03 s17): it identifies the high-level data structure, independent of DBMS and physical considerations."),
           ("Logical data model", "Logical models are relational, hierarchical, network or object-oriented."),
           ("Physical data model", "Physical models describe how data is stored."),
           ("External data model", "External is a level of the three-level architecture, not a category of data model.")],
  ans=[0], explain="Three categories: conceptual (ER), logical (e.g. relational), physical.",
  know=["data-models"], src="L03 s16-18"),

Q(id="M1-03", topic="M1", name="[1..3] attribute", tags=["er-model"],
  code="Student\n  studentNo {PK}\n  telNumber [1..3]",
  prompt="In the UML notation used in the module, what does `telNumber [1..3]` mean?",
  options=[("telNumber is multi-valued: each student has from one to three telephone numbers", "Right (L04 s18)."),
           ("Each telephone number is shared by one to three students", "The multiplicity is on the attribute: values per entity."),
           ("telNumber is derived from three other attributes", "A derived attribute is shown with a slash, e.g. `/ageAtRegister`."),
           ("telNumber is a composite attribute made of three parts", "A composite attribute lists its parts underneath, like homeAddress (street, city, postcode).")],
  ans=[0], explain="Derived: `/name`. Multi-valued: `name [min..max]`. Composite: sub-attributes indented under it.",
  know=["er-attributes"], src="L04 s18"),

Q(id="M1-04", topic="M1", name="generalisation", tags=["eer"],
  prompt="*The process of minimising the differences between entities by identifying their common characteristics.* What is this?",
  options=[("Generalisation", "Right (L06 s4): a bottom-up view, e.g. finding Staff above Manager, SalesPersonnel and Secretary."),
           ("Specialisation", "Specialisation MAXIMISES the differences, by finding distinguishing characteristics (top-down)."),
           ("Aggregation", "Aggregation treats a relationship as a higher-level entity."),
           ("Normalisation", "Normalisation splits relations to remove redundancy.")],
  ans=[0], explain="Specialisation: maximise differences (top-down). Generalisation: minimise differences (bottom-up).",
  know=["eer"], src="L06 s3-4"),

Q(id="M1-05", topic="M1", name="Staff 1..* Has 1 Branch", tags=["er-model"],
  code="Staff  1..*  ---- Has ----  1  Branch",
  prompt="Which readings of this relationship are correct?",
  options=[("Each branch has one or more members of staff", "Correct: the 1..\\* next to Staff says how many staff one branch has."),
           ("Each member of staff belongs to exactly one branch", "Correct: the 1 next to Branch says how many branches one member of staff has."),
           ("A member of staff may belong to no branch", "The minimum next to Branch is 1, so every member of staff has a branch."),
           ("Each branch has exactly one member of staff", "That would need 1 next to Staff, not 1..\\*.")],
  ans=[0, 1], explain="In UML, read a multiplicity from the OTHER end: 'one Branch has 1..\\* Staff'.",
  know=["multiplicity"], src="L05 s5-6; L06 s8"),

Q(id="M1-06", topic="M1", name="Booking candidate keys", tags=["keys"],
  code="Booking(hotelNo, guestNo, dateFrom, roomNo)\nhotelNo, guestNo, dateFrom → roomNo\nhotelNo, dateFrom, roomNo → guestNo",
  prompt="Which are candidate keys of Booking?",
  options=[("{hotelNo, guestNo, dateFrom}", "A candidate key: it determines roomNo, and no smaller subset does."),
           ("{hotelNo, dateFrom, roomNo}", "A candidate key: it determines guestNo, and is minimal."),
           ("{hotelNo, guestNo}", "Not unique: the same guest can book the same hotel on different dates."),
           ("{hotelNo, guestNo, dateFrom, roomNo}", "Unique, but not MINIMAL: roomNo can be removed. It is a superkey, not a candidate key.")],
  ans=[0, 1], explain="Candidate key: the MINIMAL set of attributes whose values uniquely identify each tuple (L07 s7).",
  know=["keys", "fd"], src="L07 s7; L09 s8",
  check=lambda t: frozenset(a.strip() for a in strip(t).strip("{}").split(",")) in
        keys("hotelNo, guestNo, dateFrom, roomNo", fdset("hotelNo, guestNo, dateFrom -> roomNo; hotelNo, dateFrom, roomNo -> guestNo"))),

Q(id="M1-07", topic="M1", name="referential integrity", tags=["relational-model"],
  code=HOTEL_TABLES + "\n\nBooking.hotelNo → Hotel, Booking.guestNo → Guest, Booking.roomNo → Room",
  prompt="Which of these inserts into Booking VIOLATE referential integrity?",
  options=[("(4, 7, '2026-03-01', 101)", "Violates: there is no hotel 4."),
           ("(2, 9, '2026-03-02', 201)", "Violates: there is no guest 9."),
           ("(1, 8, '2026-03-01', 102)", "Fine: hotel 1, guest 8 and room 102 all exist."),
           ("(3, 10, '2026-03-03', 301)", "Fine: guest 10 exists; having no bookings yet doesn't matter.")],
  ans=[0, 1], explain="Referential integrity: a foreign key value must match an existing primary key value in the referenced relation (or be NULL).",
  know=["integrity"], src="L07 s17",
  check=lambda t: sql_after(HOTEL_SQL, [f"INSERT INTO Booking VALUES {strip(t)}"], "SELECT 1")[0] == "ERROR"),

Q(id="M1-08", topic="M1", name="attribute closure", tags=["normalisation"],
  code="R(A, B, C, D, E)\nA → B\nB → C\nC, D → E",
  prompt="What is the closure {A, D}⁺?",
  options=[("{A, B, C, D, E}", "Right: A gives B, B gives C, then C and D give E."),
           ("{A, B, D}", "Keep going: B → C applies once you have B."),
           ("{A, B, C, D}", "C and D are both in the set now, so C, D → E applies too."),
           ("{A, D}", "The closure adds everything the FDs let you derive.")],
  ans=[0], explain="So {A, D} is a key of R: its closure is every attribute.",
  know=["fd"], src="L09 s6",
  check=lambda t: frozenset(a.strip() for a in strip(t).strip("{}").split(",")) ==
        closure("A, D", fdset("A -> B; B -> C; C, D -> E"))),

Q(id="M1-09", topic="M1", name="RoomInfo normal form", tags=["normalisation"],
  code="RoomInfo(roomNo, hotelNo, hotelName, type, price)\nroomNo → hotelNo, type, price\nhotelNo → hotelName",
  prompt="What is the highest normal form RoomInfo satisfies?",
  options=[("2NF but not 3NF", "Right: the key roomNo is a single attribute (so no partial dependency), but roomNo → hotelNo → hotelName is transitive."),
           ("1NF but not 2NF", "A partial dependency needs a composite key; roomNo alone is the key."),
           ("3NF but not BCNF", "hotelNo is not a candidate key, and hotelName is not a key attribute, so 3NF fails."),
           ("BCNF", "hotelNo → hotelName has a determinant that is not a candidate key.")],
  ans=[0], explain="Fix: Room(roomNo, hotelNo, type, price) and Hotel(hotelNo, hotelName).",
  know=["normal-forms"], src="L09 s15-20",
  check=lambda t: {"2NF but not 3NF": "2NF", "1NF but not 2NF": "1NF", "3NF but not BCNF": "3NF", "BCNF": "BCNF"}[strip(t)]
        == nf("roomNo, hotelNo, hotelName, type, price", fdset("roomNo -> hotelNo, type, price; hotelNo -> hotelName"))),

Q(id="M1-10", topic="M1", name="Exeter doubles", tags=["relational-algebra"],
  code=HOTEL_TABLES,
  prompt="Which expressions give the names of hotels in Exeter that have a Double room?",
  options=[("`π_{hotelName}(σ_{city='Exeter' ∧ type='Double'}(Hotel ⋈ Room))`", "Correct: join on hotelNo, then keep Exeter doubles: Grand."),
           ("`π_{hotelName}(σ_{city='Exeter'}(Hotel) ⋈ σ_{type='Double'}(Room))`", "Correct: select first, then join. Same answer: Grand."),
           ("`π_{hotelName}(σ_{city='Exeter' ∨ type='Double'}(Hotel ⋈ Room))`", "∨ keeps every Exeter hotel AND every hotel with a double: Grand, Moor and Quay."),
           ("`π_{hotelName}(σ_{type='Double'}(Hotel × Room))`", "No join condition: the product pairs every hotel with every double room, so all three hotels appear.")],
  ans=[0, 1], explain="Pushing σ down before the join (option 2) gives the same result and works on smaller relations.",
  know=["ra-unary", "ra-join"], src="L10 s19, s25-30",
  check=HRA({("Grand",)})),

Q(id="M1-11", topic="M1", name="DISTINCT pairs", tags=["sql-query"],
  code=SHOP_CUSTOMERS,
  prompt="How many rows does `SELECT DISTINCT Country, City FROM Customers;` return?",
  options=[("6", "Right: the three London/UK rows collapse into one; the other five pairs are all different."),
           ("5", "5 is the number of different countries; DISTINCT applies to the PAIR (Country, City)."),
           ("8", "DISTINCT removes the duplicate (UK, London) rows."),
           ("3", "Only (UK, London) repeats.")],
  ans=[0], explain="DISTINCT works on the whole row of selected columns (L11 s10).",
  know=["sql-select"], src="L11 s10",
  check=lambda t: strip(t) == str(len(sql_try(SHOP, "SELECT DISTINCT Country, City FROM Customers")))),

Q(id="M1-12", topic="M1", name="above average", tags=["sql-query"],
  code="Products prices: 18, 19, 10, 22, 21.5, 25, 23.5, 6, 31, 15",
  prompt="How many rows does this return?\n`SELECT ProductName FROM Products WHERE Price > (SELECT AVG(Price) FROM Products);`",
  options=[("5", "Right: the average is 191 / 10 = 19.1, and 22, 21.5, 25, 23.5, 31 are above it."),
           ("6", "19 is just below the average of 19.1."),
           ("4", "Count again: 22, 21.5, 25, 23.5 and 31."),
           ("It raises an error", "A subquery that returns one value can be compared with `>`; this is the L12 example.")],
  ans=[0], explain="The inner query runs first and returns ONE value, so `>` is fine.",
  know=["sql-sub", "sql-aggregate"], src="L12 s13",
  check=lambda t: strip(t) == str(len(sql_try(SHOP, "SELECT ProductName FROM Products WHERE Price > (SELECT AVG(Price) FROM Products)")))),

Q(id="M1-13", topic="M1", name="three ways to join", tags=["sql-joins"],
  code="Orders(OrderID, CustomerID, OrderDate, ShipperID)\nCustomers(CustomerID, CustomerName, City, Country, Address)",
  prompt="Which queries list each order's ID with its customer's name (one row per order)?",
  options=[("`SELECT o.OrderID, c.CustomerName FROM Orders o, Customers c WHERE o.CustomerID = c.CustomerID;`", "Correct: join condition in WHERE (L12 s20 Option 1)."),
           ("`SELECT o.OrderID, c.CustomerName FROM Orders o INNER JOIN Customers c ON o.CustomerID = c.CustomerID;`", "Correct: explicit INNER JOIN."),
           ("`SELECT o.OrderID, c.CustomerName FROM Orders o NATURAL JOIN Customers c;`", "Correct here: CustomerID is the only column name the two tables share."),
           ("`SELECT o.OrderID, c.CustomerName FROM Orders o, Customers c;`", "No join condition: a Cartesian product, every order paired with every customer.")],
  ans=[0, 1, 2], explain="NATURAL JOIN matches on ALL same-named columns, which is why the lecture says it is always safer to be explicit.",
  know=["sql-join"], src="L12 s20-21",
  check=SQL(SHOP, [(10248, "Around the Horn"), (10249, "Eastern Connection"), (10250, "Around the Horn"),
                   (10251, "Ernst Handel"), (10252, "Alfreds Futterkiste")])),

Q(id="M1-14", topic="M1", name="UNIQUE constraints", tags=["sql-ddl"],
  code="CREATE TABLE Suppliers (\n  supplier_id INT PRIMARY KEY,\n  name    VARCHAR(255) NOT NULL,\n  phone   VARCHAR(15)  NOT NULL UNIQUE,\n  address VARCHAR(255) NOT NULL,\n  CONSTRAINT uc_name_address UNIQUE (name, address)\n);\nINSERT INTO Suppliers VALUES (1, 'Acme', '0139', '1 High St');",
  prompt="Which of these inserts are accepted?",
  options=[("`INSERT INTO Suppliers VALUES (2, 'Acme', '0140', '2 High St');`", "Accepted: the same name at a different address is a different (name, address) pair."),
           ("`INSERT INTO Suppliers VALUES (3, 'Beta', '0142', '1 High St');`", "Accepted: a different name at the same address is also a new pair."),
           ("`INSERT INTO Suppliers VALUES (4, 'Acme', '0141', '1 High St');`", "Rejected: ('Acme', '1 High St') already exists, breaking uc_name_address."),
           ("`INSERT INTO Suppliers VALUES (5, 'Gamma', '0139', '3 Low Rd');`", "Rejected: phone '0139' is already used, and phone is UNIQUE.")],
  ans=[0, 1], explain="A UNIQUE constraint on a GROUP of columns only forbids repeating the whole combination.",
  know=["constraints"], src="L13 s12, s15",
  check=lambda t: sql_after("CREATE TABLE Suppliers(supplier_id INT PRIMARY KEY, name VARCHAR(255) NOT NULL, phone VARCHAR(15) NOT NULL UNIQUE,"
                            " address VARCHAR(255) NOT NULL, CONSTRAINT uc_name_address UNIQUE (name, address));"
                            "INSERT INTO Suppliers VALUES (1, 'Acme', '0139', '1 High St');", [strip(t)], "SELECT COUNT(*) FROM Suppliers") == [(2,)]),

Q(id="M1-15", topic="M1", name="view columns fixed", tags=["views"],
  code="CREATE VIEW Emp_D20 AS\n  SELECT * FROM Emp WHERE deptNo = 20;\n\n-- later:\nALTER TABLE Emp ADD bonus INT;",
  prompt="In MySQL, does `SELECT * FROM Emp_D20;` now show the bonus column?",
  options=[("No: the view's output columns were fixed when it was created", "Right (L14 s14): MySQL expands the `*` at creation time. Recreate the view to include bonus."),
           ("Yes: a view is a saved query, so `*` always means every current column", "The rows are re-read each time, but the column list was frozen at CREATE VIEW."),
           ("No: adding a column to a base table deletes its views", "The view still works; it just doesn't show the new column."),
           ("The SELECT fails until the view is dropped", "The view keeps working with its original columns.")],
  ans=[0], explain="Views show current ROWS (they are re-evaluated), but their COLUMNS are fixed at creation in MySQL.",
  know=["sql-views"], src="L14 s14"),

Q(id="M1-16", topic="M1", name="pages", tags=["physical-design"],
  prompt="In InnoDB, what is the smallest unit of storage allocation and data transfer, 16KB by default?",
  options=[("A block (page)", "Right (L15 s18)."),
           ("A single record", "Records are stored inside pages; a narrower row fits more records on a page."),
           ("A whole table file", "InnoDB stores each table in its own file (by default), made up of many pages."),
           ("An index entry", "Index data is stored in pages too.")],
  ans=[0], explain="A database file is split into fixed-length blocks (pages); data moves between disk and memory one page at a time.",
  know=["files-indexes"], src="L15 s18"),

Q(id="M1-17", topic="M1", name="read your own update", tags=["transactions"],
  code="START TRANSACTION;\nINSERT INTO EMP (empNo, ename, job, sal)\n  VALUES (1012, 'MILLER', 'CLERK', 3000);\nCOMMIT;\n\nSTART TRANSACTION;\nUPDATE EMP SET sal = 3500, job = 'MANAGER'\n  WHERE empNo = 1012;\n-- (A) SELECT sal, job FROM EMP WHERE empNo = 1012;\nROLLBACK;\n-- (B) SELECT sal, job FROM EMP WHERE empNo = 1012;",
  prompt="All in ONE session. Which statements are correct?",
  options=[("(A) returns 3500, MANAGER", "Correct: a transaction sees its own uncommitted changes."),
           ("(B) returns 3000, CLERK", "Correct: ROLLBACK undoes the update; the committed insert stays."),
           ("(A) returns 3000, CLERK", "The session that made the update sees it before it is committed."),
           ("(B) returns 3500, MANAGER", "ROLLBACK discards the uncommitted update.")],
  ans=[0, 1], explain="This is the question on L16 s15. Other sessions would see 3000, CLERK at (A) too (isolation), but the same session sees its own work.",
  know=["acid"], src="L16 s15",
  check=lambda t: (lambda ba: {"(A)": ba[0], "(B)": ba[1]}[strip(t)[:3]] ==
        (int(strip(t).split()[2].rstrip(",")), strip(t).split()[3]))(_session_rollback())),

Q(id="M1-18", topic="M1", name="schedule 3", tags=["locking"],
  code="X = 20, Y = 30 at the start.\nT1: R1(Y); R1(X); X := X + Y; W1(X)\nT2: R2(X); R2(Y); Y := Y + X; W2(Y)\n\nSchedule 3 uses shared/exclusive locks but unlocks early:\nT1 reads Y and unlocks it; T2 then runs completely;\nthen T1 reads X and writes X.",
  prompt="Schedule 3 ends with X = 50, Y = 50. Why is it NOT serializable?",
  options=[("Its result matches neither serial order: T1 then T2 gives X = 50, Y = 80, and T2 then T1 gives X = 70, Y = 50", "Right (L17 s9-10): a serializable schedule must equal SOME serial schedule."),
           ("It ends in a deadlock", "Nobody waits for anybody here; the problem is the early unlock."),
           ("T1 writes X before T2 reads it", "T2 reads X BEFORE T1 writes it; T1 used an old Y."),
           ("Exclusive locks can never give a serializable schedule", "With 2PL the same locks DO give a serializable schedule (Schedule 4).")],
  ans=[0], explain="Shared/exclusive locks alone don't guarantee serializability; 2PL does (L17 s11-12).",
  know=["2pl", "serializability"], src="L17 s9-14",
  check=lambda t: strip(t).startswith("Its result") and _schedule3() == ((50, 50), (50, 80), (70, 50))),

Q(id="M1-19", topic="M1", name="differential restore", tags=["recovery"],
  code="Sun 8pm  full backup\nMon 8pm  differential\nTue 8pm  differential\nWed 8pm  differential\nThu 10am system failure",
  prompt="Which backups must be restored?",
  options=[("Sunday's full, then Wednesday's differential", "Right (L18 s10): restore = full + LATEST differential."),
           ("Sunday's full, then Monday's, Tuesday's and Wednesday's differentials", "Each differential already contains everything since the full backup."),
           ("Wednesday's differential only", "A differential holds only the changes since the full backup."),
           ("Sunday's full only", "That loses three days of backed-up changes.")],
  ans=[0], explain="Differential: restore 2 files. Incremental: restore the full and every incremental in order.",
  know=["backup"], src="L18 s6, s10",
  check=lambda t: strip(t) == ", then ".join(
        f"{d}'s {'full' if k == 'full' else 'differential'}" for _, k, d in
        restore_chain([(0, "full", "Sunday"), (1, "diff", "Monday"), (2, "diff", "Tuesday"), (3, "diff", "Wednesday")], 3.6))),

Q(id="M1-20", topic="M1", name="MAC filtering", tags=["security"],
  code="Employee    (each value has its own class)\nName      Salary     JobPerformance\nSmith U   40000 C    Fair S\n\nTS > S > C > U",
  prompt="Alice has clearance C. Which values does Alice see for Smith?",
  options=[("Salary 40000, JobPerformance NULL", "Right (L19 s15): Alice may read C and U values; the S value is shown as NULL."),
           ("Salary 40000, JobPerformance Fair", "Fair is classified S, above Alice's clearance."),
           ("Salary NULL, JobPerformance NULL", "That is what a U user (Bob) sees; Alice is cleared for C."),
           ("Nothing: the whole Smith row is hidden", "Smith's name is U, so the row is shown, with the values Alice can't see as NULL.")],
  ans=[0], explain="No read up: a subject reads an object only if class(subject) ≥ class(object).",
  know=["blp", "dac-mac"], src="L19 s13-15",
  check=lambda t: (lambda v: strip(t) == f"Salary {v['Salary']}, JobPerformance {v['JobPerformance']}")(_mac_view("C"))),
]


MOCK2 = [
Q(id="M2-01", topic="M2", name="viewings list", tags=["definitions"],
  code="viewTime      address         ... agentName  agentTel\n10am-02-06    66 Albany Rd    ... Mr Homes   02922430372\n11am-02-06    211 Cowbridge   ... Mr Homes   02922430372\n10am-03-06    13 North Rd     ... Darlows    02922430168\n12pm-03-06    82 Albany Rd    ... Mr Homes   02922430372\n03pm-03-06    16 Mermaid Quay ... CPS        03339873843",
  prompt="In this single list of property viewings, what goes wrong if we delete the 3rd row?",
  options=[("We also lose Darlows' telephone number, because it is stored only in that row", "Right (L01 s10): the motivating example for splitting agents into their own table."),
           ("Mr Homes' telephone number must be changed in three rows", "That is the problem with UPDATING Mr Homes' number."),
           ("We cannot add an agent who has no viewings", "That is the INSERT problem."),
           ("Nothing: each row is independent", "Facts about the agent are mixed into the viewing rows.")],
  ans=[0], explain="L01's 'better solution' splits the list into Property and Agent tables linked by agentNo.",
  know=["anomalies", "db-terms"], src="L01 s10-12"),

Q(id="M2-02", topic="M2", name="performance", tags=["dbms"],
  prompt="A custom file-based application written for one task can run faster than the same task on a general-purpose DBMS. Which DBMS disadvantage is this?",
  options=[("Performance", "Right (L02 s31): the DBMS is written for general use."),
           ("Size", "Size is about the memory and storage the DBMS itself needs."),
           ("Cost of conversion", "That is the cost of moving from files to a DBMS: data, hardware, training."),
           ("Complexity", "Complexity is about how hard the DBMS is to understand and use well.")],
  ans=[0], explain="Disadvantages (L02 s30-31): complexity, size, cost of DBMS, cost of conversion, performance, greater impact of failure.",
  know=["dbms-pros-cons"], src="L02 s30-31"),

Q(id="M2-03", topic="M2", name="data model is", tags=["architecture"],
  prompt="According to the lecture, a data model is a set of concepts to describe which of the following?",
  options=[("Data and the relationships among data", "Part of the definition (L03 s16)."),
           ("Data constraints", "Part of the definition."),
           ("The hardware the database runs on", "Not part of a data model."),
           ("The source code of the application programs", "Applications use the data; they are not part of the data model.")],
  ans=[0, 1], explain="Then three categories: conceptual, logical and physical data models.",
  know=["data-models"], src="L03 s16"),

Q(id="M2-04", topic="M2", name="supervises", tags=["er-model"],
  code="AcademicStaff (professor) supervises AcademicStaff (lecturer)",
  prompt="What kind of relationship is this?",
  options=[("A recursive relationship (degree one), with role names to tell the two sides apart", "Right (L04 s15)."),
           ("A binary relationship of degree two", "Only ONE entity type takes part, in two roles."),
           ("A multiple relationship", "A multiple relationship is two entities linked by more than one relationship (L04 s16)."),
           ("A ternary relationship", "Ternary needs three participating entity types.")],
  ans=[0], explain="Role names (e.g. Professor / Lecturer) show which part each occurrence plays.",
  know=["er-basics"], src="L04 s15-16"),

Q(id="M2-05", topic="M2", name="{Optional, Or}", tags=["eer"],
  code="EngineeringStudent\n   {Optional, Or}\nMechanical | Electronics | Civil | Materials | ...",
  prompt="What does {Optional, Or} allow?",
  options=[("An engineering student may belong to none of the subclasses", "Correct: Optional participation."),
           ("An engineering student can belong to at most one subclass", "Correct: Or means disjoint."),
           ("Every engineering student must belong to one of the subclasses", "That would be Mandatory."),
           ("An engineering student may belong to several subclasses", "That would be And (nondisjoint).")],
  ans=[0, 1], explain="Participation: Optional / Mandatory. Disjoint: Or (disjoint) / And (nondisjoint).",
  know=["eer"], src="L06 s5, s7"),

Q(id="M2-06", topic="M2", name="relation instance", tags=["relational-model"],
  prompt="Which of the following is a relation INSTANCE (state) of Student?",
  options=[("The set of tuples stored in Student right now", "Right (L07 s12): the actual content, r(R)."),
           ("Student(stdID, stdEmail, stdFstName, stdSecName, gender, programCode)", "That is the relation SCHEMA: the name and attributes."),
           ("Primary key: stdID; alternate key: stdEmail", "Keys are part of the schema description."),
           ("The ER diagram for the Student entity", "That is the conceptual design.")],
  ans=[0], explain="Schema = description; instance = actual content, which changes as data is inserted and deleted.",
  know=["relation-terms", "schema-state"], src="L07 s12-13"),

Q(id="M2-07", topic="M2", name="1:1 optional both", tags=["mapping"],
  code="Staff  0..1 --- Registers --- 0..1  Car",
  prompt="How should this 1:1 relationship be mapped, according to the lecture?",
  options=[("Post the primary key of either side into the other as a foreign key", "Right (L08 s14): with optional participation on both sides, 'foreign key in either side is fine'."),
           ("Combine Staff and Car into a single relation", "Combining is for MANDATORY participation on both sides."),
           ("Post foreign keys into both relations", "One foreign key is enough; two would store the link twice."),
           ("It cannot be mapped unless one side is mandatory", "It can; either side may take the foreign key.")],
  ans=[0], explain="Mandatory both: merge. Mandatory one side: that side gets the foreign key. Optional both: either side.",
  know=["map-binary"], src="L08 s9-15"),

Q(id="M2-08", topic="M2", name="which breaks 2NF", tags=["normalisation"],
  code="BookingInfo(hotelNo, guestNo, dateFrom, roomNo, guestName)\nhotelNo, guestNo, dateFrom → roomNo\nguestNo → guestName\nThe only candidate key is {hotelNo, guestNo, dateFrom}.",
  prompt="Which dependency stops BookingInfo being in 2NF?",
  options=[("guestNo → guestName", "Right: guestName depends on PART of the key: a partial dependency."),
           ("hotelNo, guestNo, dateFrom → roomNo", "roomNo depends on the WHOLE key: that is fine for 2NF."),
           ("hotelNo, guestNo, dateFrom → guestName", "This holds, but its left side is the whole key; the problem is that guestNo alone is enough."),
           ("guestName → guestNo", "Not given: two guests may share a name.")],
  ans=[0], explain="2NF: no non-key attribute depends on a proper subset of a candidate key. Fix: Guest(guestNo, guestName).",
  know=["normal-forms", "fd"], src="L09 s7-9, s15-16",
  check=lambda t: (lambda l, r, F, ks: implies(F, l, r) and any(set(a.strip() for a in l.split(",")) < k for k in ks)
                   and not any(r.strip() in k for k in ks))(
        *_fd_opt(t), fdset("hotelNo, guestNo, dateFrom -> roomNo; guestNo -> guestName"),
        keys("hotelNo, guestNo, dateFrom, roomNo, guestName", fdset("hotelNo, guestNo, dateFrom -> roomNo; guestNo -> guestName")))),

Q(id="M2-09", topic="M2", name="which are BCNF", tags=["normalisation"],
  prompt="Which relations are in BCNF?",
  options=[("R(A, B) with A → B", "BCNF: the only determinant, A, is a candidate key."),
           ("R(A, B, C) with A → B, A → C", "BCNF: A is the key and the only determinant."),
           ("R(A, B, C) with A → B, B → C", "Not BCNF: B is a determinant but not a candidate key (it is 2NF: transitive A → B → C)."),
           ("R(A, B, C) with A, B → C, C → B", "Not BCNF: C → B, and C is not a candidate key. It IS 3NF, because B is part of the key {A, B}.")],
  ans=[0, 1], explain="BCNF: every determinant is a candidate key. 3NF allows a non-key determinant only if the attribute it determines is part of a key.",
  know=["normal-forms"], src="L09 s19-23",
  check=lambda t: (lambda h, f: nf(h, f) == "BCNF")(strip(t)[strip(t).index("(") + 1:strip(t).index(")")],
                                                     _fd_list(strip(t).split(" with ")[1]))),

Q(id="M2-10", topic="M2", name="guests with no booking", tags=["relational-algebra"],
  code=HOTEL_TABLES,
  prompt="Which expressions give the guestNo of guests who have NO booking?",
  options=[("`π_{guestNo}(Guest) − π_{guestNo}(Booking)`", "Correct: all guests minus the guests who booked: {10}."),
           ("`π_{guestNo}(Guest − π_{guestNo, guestName}(Guest ⋈ Booking))`", "Correct: remove the guests who booked from Guest, then project: {10}."),
           ("`π_{guestNo}(Booking) − π_{guestNo}(Guest)`", "Backwards: guests in Booking but not in Guest, which is empty."),
           ("`π_{guestNo}(Guest ⋈ Booking)`", "That gives the guests WITH bookings: {7, 8}.")],
  ans=[0, 1], explain="Set difference needs union-compatible operands, so project to the same attributes first.",
  know=["ra-set"], src="L10 s17-18",
  check=HRA({(10,)})),

Q(id="M2-11", topic="M2", name="Room ⋈ Booking", tags=["relational-algebra"],
  code=HOTEL_TABLES,
  prompt="What are the degree and cardinality of `Room ⋈ Booking` (natural join)?",
  options=[("Degree 6, cardinality 3", "Right: they share hotelNo AND roomNo, kept once each: 4 + 4 − 2 = 6 columns; each booking matches its one room."),
           ("Degree 8, cardinality 3", "A natural join keeps one copy of each common attribute."),
           ("Degree 7, cardinality 3", "There are TWO common attributes, hotelNo and roomNo."),
           ("Degree 6, cardinality 15", "15 would be the Cartesian product; the join keeps only matching rows.")],
  ans=[0], explain="Natural join: an equijoin over ALL common attributes, keeping one copy of each.",
  know=["ra-join"], src="L10 s29-30; L12 s18",
  check=lambda t: (lambda e: strip(t) == f"Degree {len(e[0])}, cardinality {len(e[1])}")(ra(HOTEL_DB, "Room ⋈ Booking"))),

Q(id="M2-12", topic="M2", name="neither UK nor Germany", tags=["sql-query"],
  code=SHOP_CUSTOMERS,
  prompt="Which queries list the customers who are in neither the UK nor Germany?",
  options=[("`SELECT CustomerName FROM Customers WHERE Country NOT IN ('UK', 'Germany');`", "Correct: Berglunds snabbkop, Bon app, Ernst Handel."),
           ("`SELECT CustomerName FROM Customers WHERE Country <> 'UK' AND Country <> 'Germany';`", "Correct: the same condition written out."),
           ("`SELECT CustomerName FROM Customers WHERE Country <> 'UK' OR Country <> 'Germany';`", "Always true (no country is both), so all 8 customers come back."),
           ("`SELECT CustomerName FROM Customers WHERE NOT Country = 'UK' OR Country = 'Germany';`", "NOT binds tighter than OR: this is 'not UK, or Germany', which includes the Germans.")],
  ans=[0, 1], explain="NOT (a OR b) = NOT a AND NOT b. Use parentheses to make the grouping clear (L11 s12).",
  know=["sql-where"], src="L11 s12, s14",
  check=SQL(SHOP, [("Berglunds snabbkop",), ("Bon app",), ("Ernst Handel",)])),

Q(id="M2-13", topic="M2", name="general constraints", tags=["physical-design"],
  prompt="In physical design step 1.3, which of these is NOT given as a way to enforce general constraints?",
  options=[("Creating a clustered index", "Right: an index speeds up access but enforces no business rule."),
           ("CHECK in the CREATE TABLE or ALTER TABLE statement", "Listed (L15 s16), e.g. `CHECK (Loc IN ('NEW YORK', 'BOSTON', 'CHICAGO'))`."),
           ("Triggers", "Listed (L15 s16)."),
           ("Procedures and functions that check another table", "Listed (L15 s16).")],
  ans=[0], explain="General constraints: CHECK, procedures/functions, triggers.",
  know=["pdd", "constraints"], src="L15 s16"),

Q(id="M2-14", topic="M2", name="EXISTS", tags=["sql-query"],
  code="Products(ProductID, ProductName, SupplierID, Price)\nSuppliers(SupplierID, SupplierName, Country)\nOnly supplier 1 is in the UK; it supplies Chais, Chang and Aniseed Syrup.",
  prompt="Which queries list the products supplied by UK suppliers?",
  options=[("`SELECT ProductName FROM Products p WHERE EXISTS (SELECT * FROM Suppliers s WHERE p.SupplierID = s.SupplierID AND s.Country = 'UK');`", "Correct: the correlated subquery is checked for each product (L12 s12)."),
           ("`SELECT ProductName FROM Products WHERE SupplierID IN (SELECT SupplierID FROM Suppliers WHERE Country = 'UK');`", "Correct: the IN version."),
           ("`SELECT ProductName FROM Products p WHERE EXISTS (SELECT * FROM Suppliers s WHERE s.Country = 'UK');`", "Not linked to p: some UK supplier exists, so EVERY product is listed."),
           ("`SELECT ProductName FROM Products p WHERE NOT EXISTS (SELECT * FROM Suppliers s WHERE p.SupplierID = s.SupplierID AND s.Country = 'UK');`", "NOT EXISTS gives the opposite: the 7 non-UK products.")],
  ans=[0, 1], explain="EXISTS is true if the subquery returns at least one row; correlate it with the outer row.",
  know=["sql-sub"], src="L12 s10-12",
  check=SQL(SHOP, [("Chais",), ("Chang",), ("Aniseed Syrup",)])),

Q(id="M2-15", topic="M2", name="key-value limits", tags=["nosql"],
  code="Key        Value\ncart:101   [\"pen\", \"notebook\"]\ncart:102   [\"stapler\"]",
  prompt="A shop keeps shopping carts in a key-value store. Which request can it NOT answer directly?",
  options=[("Which carts contain a pen?", "Right (L20 s12): the database does not look inside values, so it cannot search them."),
           ("Get the contents of cart:101", "That is a get by key: exactly what key-value stores do fast."),
           ("Replace the contents of cart:102", "That is a put by key."),
           ("Delete cart:101", "That is a delete by key.")],
  ans=[0], explain="Key-value: only get, put and delete by key. Good for caching, sessions and carts.",
  know=["nosql-types"], src="L20 s12"),

Q(id="M2-16", topic="M2", name="indexes", tags=["sql-ddl"],
  prompt="Which statement about indexes in MySQL is correct?",
  options=[("MySQL automatically creates an index named PRIMARY for the primary key", "Right (L14 s7)."),
           ("An index can only be defined when the table is created", "`CREATE INDEX idx_persons ON Persons(lastName);` adds one to an existing table (L14 s6)."),
           ("`CREATE UNIQUE INDEX emp_u1 ON Emp(eName, job);` allows two rows with the same eName and job", "A UNIQUE index forbids repeating the combination."),
           ("Indexes take no extra storage", "Indexes use extra storage and add work when indexed data changes (L14 s5).")],
  ans=[0], explain="See the indexes with `SHOW INDEXES FROM Persons;`.",
  know=["auto-index"], src="L14 s5-8"),

Q(id="M2-17", topic="M2", name="zero rows updated", tags=["transactions"],
  code="START TRANSACTION;\nUPDATE Accounts SET balance = balance - 100\n  WHERE account = 'A';\nUPDATE Accounts SET balance = balance + 100\n  WHERE account = 'B';\nCOMMIT;",
  prompt="Account B does not exist, so the second UPDATE changes zero rows WITHOUT an error. What should the application do?",
  options=[("Check the row count and ROLLBACK: committing would make £100 vanish from A", "Right (L16 s14): no error does not mean the transfer worked."),
           ("COMMIT: there was no error, so the transaction succeeded", "Then A is £100 down and nobody received it."),
           ("Nothing: the DBMS rolls back automatically when an UPDATE changes no rows", "Changing zero rows is not an error, so nothing is rolled back."),
           ("COMMIT, then INSERT account B afterwards", "The money has already been lost by then.")],
  ans=[0], explain="Atomicity protects you only if the application tells the DBMS to roll back when something has gone wrong.",
  know=["acid"], src="L16 s14",
  check=lambda t: strip(t).startswith("Check the row count") and
        sqlite3.connect(":memory:").executescript("CREATE TABLE Accounts(account TEXT, balance INT);").execute(
            "UPDATE Accounts SET balance = balance + 100 WHERE account = 'B'").rowcount == 0),

Q(id="M2-18", topic="M2", name="which serializable", tags=["serializability"],
  prompt="Which schedules are conflict serializable?",
  options=[("R1(A) W1(A) R2(A) W2(A) R1(B) W1(B)", "Serializable: every conflict on A goes T1 → T2, and B is used only by T1."),
           ("R1(A) R2(B) W1(A) W2(B)", "Serializable: the transactions touch different items, so there are no conflicts at all."),
           ("R1(A) W2(A) R2(B) W1(B)", "Not serializable: A gives T1 → T2 and B gives T2 → T1, a cycle."),
           ("W1(A) R2(A) W2(B) R1(B)", "Not serializable: T1 → T2 on A and T2 → T1 on B.")],
  ans=[0, 1], explain="Draw the precedence graph: an edge for each conflicting pair, in time order. No cycle = conflict serializable.",
  know=["serializability"], src="L16 s19-24",
  check=lambda t: serializable(strip(t))),

Q(id="M2-19", topic="M2", name="read too late", tags=["locking"],
  code="TS(T1) = 5, TS(T2) = 3\n1. T1 writes X\n2. T2 reads X",
  prompt="Under basic timestamp ordering, what happens at step 2?",
  options=[("T2 is aborted, because TS(T2) = 3 < WTS(X) = 5, and restarts with a new timestamp", "Right: an older transaction must not read a value written by a younger one."),
           ("T2 reads the value T1 wrote", "In timestamp order T2 comes first, so it must not see T1's write."),
           ("T1 is aborted, because T2 is older", "The rejected operation is T2's read, so T2 aborts."),
           ("T2 waits until T1 commits", "Basic timestamp ordering aborts instead of waiting.")],
  ans=[0], explain="Read X: abort if TS(T) < WTS(X). Write X: abort if TS(T) < RTS(X) or TS(T) < WTS(X).",
  know=["timestamp"], src="L17 s23-26",
  check=lambda t: strip(t).startswith("T2 is aborted") == (to_run([(5, "W", "X"), (3, "R", "X")]) == 1)),

Q(id="M2-20", topic="M2", name="deferred recovery", tags=["recovery"],
  code="<T1, start>\n<T1, A, 10, 20>\n<T2, start>\n<T2, B, 5, 8>\n<T1, commit>\n<checkpoint, {T2}>\n<T3, start>\n<T3, C, 1, 2>\n<T2, commit>\n<T3, C, 2, 3>\n-- system fails --",
  prompt="With DEFERRED update recovery, what must be done?",
  options=[("REDO T2; no UNDO", "Right: T2 committed after the checkpoint; T3's changes never reached the database."),
           ("REDO T1 and T2; no UNDO", "T1 committed before the checkpoint, so its changes are already on disk."),
           ("REDO T2; UNDO T3", "That is IMMEDIATE update; with deferred update nothing uncommitted was written."),
           ("No REDO; UNDO T3", "T2's committed changes may not have reached the disk, so it must be redone.")],
  ans=[0], explain="Deferred update: REDO only, for transactions that committed after the last checkpoint.",
  know=["deferred-immediate", "log-checkpoint"], src="L18 s14-21",
  check=lambda t: strip(t) == (lambda r: f"REDO {' and '.join(r[0]) or 'none'}; {'no UNDO' if not r[1] else 'UNDO ' + ', '.join(r[1])}")(recover("""
T1 start
T1 A 10 20
T2 start
T2 B 5 8
T1 commit
checkpoint T2
T3 start
T3 C 1 2
T2 commit
T3 C 2 3""", "deferred"))),
]
