"""Small example databases used by the machine checks. The tables that a question
shows in its code box are copied from here, so what the student sees is what was run."""
from dbcheck import rel

# ---- relational algebra (tables as on L10 slides) ----
LECTURER = rel("lecturerID, name, age, position, deptID", [
    ("An001", "Abel", 35, "Lecturer", "01"),
    ("Pk053", "Peter", 51, "Reader", "01"),
    ("Dw871", "David", 51, "Professor", "02"),
    ("Zw010", "Zena", 24, "Lecturer", "02"),
    ("Ag007", "Antony", 55, "Professor", "02"),
    ("Dk810", "David", 48, "Professor", "03"),
])
SELLS = rel("barName, beer, price", [
    ("Joes", "Bud", 2.5), ("Joes", "Miller", 2.75), ("Sues", "Bud", 2.5), ("Sues", "Miller", 3.0)])
BAR = rel("barName, address", [("Joes", "11 Maple Rd."), ("Sues", "8 Grove Rd.")])
STUDENT_AGE = rel("studentID, age", [("KK5", 43), ("GT01", 40), ("SS05", 41)])
LECTURER_AGE = rel("lectureID, age", [("An001", 50), ("Pk053", 40), ("DD050", 39), ("KG070", 24), ("Ag079", 43)])
BOOK = rel("ISBN, title, year", [
    ("1292097612", "Fundamentals of Database Systems", 2016),
    ("9332901384", "Database System Concept", 2013)])
BOOKCOPY = rel("ISBN, copyNo, available", [
    ("1292097612", 1, "yes"), ("1292097612", 2, "yes"), ("1292097612", 3, "yes"), ("1292097612", 4, "no"),
    ("9332901384", 1, "yes"), ("9332901384", 2, "no"), ("9332901384", 3, "no")])

RA_DB = {"Lecturer": LECTURER, "Sells": SELLS, "Bar": BAR, "Student": STUDENT_AGE,
         "Lecturers": LECTURER_AGE, "Book": BOOK, "BookCopy": BOOKCOPY}

# Hotel schema (used in the mock papers)
HOTEL_DB = {
    "Hotel": rel("hotelNo, hotelName, city", [(1, "Grand", "Exeter"), (2, "Quay", "Bristol"), (3, "Moor", "Exeter")]),
    "Room": rel("roomNo, hotelNo, type, price", [
        (101, 1, "Premier Suite", 300), (102, 1, "Double", 120), (201, 2, "Double", 90),
        (202, 2, "Single", 60), (301, 3, "Premier Suite", 280)]),
    "Guest": rel("guestNo, guestName", [(7, "Adam Jones"), (8, "Bea Lee"), (10, "Cara Ng")]),
    "Booking": rel("hotelNo, guestNo, dateFrom, roomNo", [
        (1, 7, "2026-01-03", 101), (2, 7, "2026-02-10", 202), (3, 8, "2026-02-11", 301)]),
}

# ---- SQL (the Customers/Orders/Products shop used in L11-L12, cut down) ----
SHOP = """
CREATE TABLE Customers(CustomerID INTEGER PRIMARY KEY, CustomerName VARCHAR(40), City VARCHAR(20),
                       Country VARCHAR(20), Address VARCHAR(40));
INSERT INTO Customers VALUES
 (1,'Alfreds Futterkiste','Berlin','Germany','Obere Str. 57'),
 (2,'Around the Horn','London','UK','120 Hanover Sq.'),
 (3,'Berglunds snabbkop','Lulea','Sweden',NULL),
 (4,'Bon app','Marseille','France','12 rue des Bouchers'),
 (5,'Eastern Connection','London','UK','35 King George'),
 (6,'Ernst Handel','Graz','Austria','Kirchgasse 6'),
 (7,'Seven Seas Imports','London','UK',NULL),
 (8,'Toms Spezialitaten','Munster','Germany','Luisenstr. 48');
CREATE TABLE Orders(OrderID INTEGER PRIMARY KEY, CustomerID INTEGER, OrderDate DATE, ShipperID INTEGER);
INSERT INTO Orders VALUES (10248,2,'2024-07-04',3),(10249,5,'2024-07-05',1),(10250,2,'2024-07-08',2),
                          (10251,6,'2024-07-08',1),(10252,1,'2024-07-09',2);
CREATE TABLE Suppliers(SupplierID INTEGER PRIMARY KEY, SupplierName VARCHAR(40), Country VARCHAR(20));
INSERT INTO Suppliers VALUES (1,'Exotic Liquid','UK'),(2,'New Orleans Cajun','USA'),(3,'Grandma Kelly','USA'),
                             (4,'Tokyo Traders','Japan'),(5,'Cooperativa','Spain'),(6,'Mayumi','Japan');
CREATE TABLE Products(ProductID INTEGER PRIMARY KEY, ProductName VARCHAR(40), SupplierID INTEGER, Price DECIMAL(6,2));
INSERT INTO Products VALUES (1,'Chais',1,18),(2,'Chang',1,19),(3,'Aniseed Syrup',1,10),(4,'Cajun Seasoning',2,22),
 (5,'Gumbo Mix',2,21.5),(6,'Boysenberry Spread',3,25),(7,'Tofu',6,23.5),(8,'Konbu',6,6),(9,'Ikura',4,31),(10,'Queso',5,15);
"""

# The six-country example from L11 slide 19
COUNTRIES = """
CREATE TABLE Customers(CustomerID VARCHAR(3) PRIMARY KEY, Country VARCHAR(20));
INSERT INTO Customers VALUES ('001','US'),('002','Spain'),('003',NULL),('004','Spain'),('005','UK'),('006','UK');
"""

# Categories / Products with a foreign key (L13 slides 17-18)
def fk_shop(option=""):
    return f"""
CREATE TABLE Categories(CategoryID INTEGER PRIMARY KEY, CategoryName VARCHAR(100) NOT NULL);
INSERT INTO Categories VALUES (1,'Beverages'),(2,'Confectionary'),(3,'Seafood');
CREATE TABLE Products(ProductID INTEGER PRIMARY KEY, ProductName VARCHAR(100) NOT NULL, CategoryID INTEGER,
  CONSTRAINT fk_category FOREIGN KEY (CategoryID) REFERENCES Categories(CategoryID) {option});
INSERT INTO Products VALUES (10,'Tea',1),(11,'Beer',1),(12,'Fish',3);
"""

PARTS = """
CREATE TABLE Parts(part_no VARCHAR(18) PRIMARY KEY, description VARCHAR(40) DEFAULT NULL,
  cost DECIMAL(10,2) NOT NULL CHECK (cost >= 0), price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
  CONSTRAINT parts_chk_price_gt_cost CHECK (price >= cost));
"""

PROPERTY = """
CREATE TABLE Staff(staffNo INTEGER PRIMARY KEY, name VARCHAR(20));
INSERT INTO Staff VALUES (1002,'Ann'),(1008,'Bob'),(1010,'Cat');
CREATE TABLE PropertyForRent(propertyNo VARCHAR(5) PRIMARY KEY, rent INTEGER, staffNo INTEGER REFERENCES Staff(staffNo));
INSERT INTO PropertyForRent VALUES ('PG4',350,1002),('PG16',450,1008),('PL94',400,1008),('PA14',650,NULL);
CREATE VIEW Staff_Ext(staffNo, numProperties) AS
  SELECT s.staffNo, COUNT(p.propertyNo) FROM Staff s, PropertyForRent p
  WHERE s.staffNo = p.staffNo GROUP BY s.staffNo;
"""

ACCOUNTS = """
CREATE TABLE Accounts(account VARCHAR(1) PRIMARY KEY, balance INTEGER);
INSERT INTO Accounts VALUES ('A',300),('B',80);
"""

# The same hotel data as SQL, with keys and foreign keys (mock papers)
HOTEL_SQL = """
CREATE TABLE Hotel(hotelNo INTEGER PRIMARY KEY, hotelName VARCHAR(20), city VARCHAR(20));
INSERT INTO Hotel VALUES (1,'Grand','Exeter'),(2,'Quay','Bristol'),(3,'Moor','Exeter');
CREATE TABLE Room(roomNo INTEGER PRIMARY KEY, hotelNo INTEGER REFERENCES Hotel(hotelNo),
  type VARCHAR(20), price INTEGER);
INSERT INTO Room VALUES (101,1,'Premier Suite',300),(102,1,'Double',120),(201,2,'Double',90),
  (202,2,'Single',60),(301,3,'Premier Suite',280);
CREATE TABLE Guest(guestNo INTEGER PRIMARY KEY, guestName VARCHAR(30));
INSERT INTO Guest VALUES (7,'Adam Jones'),(8,'Bea Lee'),(10,'Cara Ng');
CREATE TABLE Booking(hotelNo INTEGER REFERENCES Hotel(hotelNo), guestNo INTEGER REFERENCES Guest(guestNo),
  dateFrom DATE, roomNo INTEGER REFERENCES Room(roomNo), PRIMARY KEY (hotelNo, guestNo, dateFrom));
INSERT INTO Booking VALUES (1,7,'2026-01-03',101),(2,7,'2026-02-10',202),(3,8,'2026-02-11',301);
"""
