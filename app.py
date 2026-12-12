from flask import Flask, render_template, request
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB_PATH = Path(__file__).with_name("abc_retail.db")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = db()
    conn.executescript("""
    PRAGMA foreign_keys = ON;
    CREATE TABLE IF NOT EXISTS Dim_Date (
      Date_ID INTEGER PRIMARY KEY, Full_Date TEXT NOT NULL UNIQUE,
      Day INTEGER NOT NULL, Month INTEGER NOT NULL, Month_Name TEXT NOT NULL,
      Quarter INTEGER NOT NULL, Year INTEGER NOT NULL
    );
    CREATE TABLE IF NOT EXISTS Dim_Customer (
      Customer_ID TEXT PRIMARY KEY, Customer_Name TEXT NOT NULL,
      City TEXT, Region TEXT, Segment TEXT, Registration_Date TEXT
    );
    CREATE TABLE IF NOT EXISTS Dim_Product (
      Product_ID TEXT PRIMARY KEY, Product_Name TEXT NOT NULL,
      Category TEXT NOT NULL, List_Price REAL NOT NULL, Unit_Cost REAL NOT NULL
    );
    CREATE TABLE IF NOT EXISTS Dim_Branch (
      Branch_ID TEXT PRIMARY KEY, Branch_Name TEXT NOT NULL,
      City TEXT NOT NULL, Region TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS Fact_Sales (
      Sale_ID INTEGER PRIMARY KEY, Date_ID INTEGER NOT NULL,
      Customer_ID TEXT NOT NULL, Product_ID TEXT NOT NULL,
      Branch_ID TEXT NOT NULL, Quantity INTEGER NOT NULL CHECK(Quantity > 0),
      Unit_Price REAL NOT NULL CHECK(Unit_Price >= 0),
      Total_Sales REAL NOT NULL CHECK(Total_Sales >= 0),
      FOREIGN KEY(Date_ID) REFERENCES Dim_Date(Date_ID),
      FOREIGN KEY(Customer_ID) REFERENCES Dim_Customer(Customer_ID),
      FOREIGN KEY(Product_ID) REFERENCES Dim_Product(Product_ID),
      FOREIGN KEY(Branch_ID) REFERENCES Dim_Branch(Branch_ID)
    );
    """)
    if conn.execute("SELECT COUNT(*) FROM Dim_Customer").fetchone()[0] == 0:
        customers = [
          ("C01","Ahmed Hassan","Cairo","Cairo","Regular","2023-02-10"),
          ("C03","Sara Ibrahim","Giza","Giza","Premium","2023-03-15"),
          ("C04","Nour El Din","Alexandria","Alexandria","Regular","2023-04-20"),
          ("C14","Sherif Gamal","Cairo","Cairo","Premium","2023-05-12"),
          ("C16","Hesham Badawy","Giza","Giza","Regular","2023-06-08"),
          ("C18","Mona Adel","Alexandria","Alexandria","Regular","2023-07-11"),
          ("C20","Omar Samy","Cairo","Cairo","Regular","2023-08-01"),
          ("C23","Laila Mostafa","Giza","Giza","Premium","2023-09-05"),
          ("C34","Youssef Ali","Alexandria","Alexandria","Regular","2023-10-09"),
          ("C00","Unknown Customer","Unknown","Unknown","Unknown","2024-01-01")
        ]
        products = [
          ("P04","Mobile Phone S24","Phones",12000,9800),
          ("P05","Mobile Phone A15","Phones",6500,5200),
          ("P06","Mobile Phone S24 Ultra","Phones",15000,12200),
          ("P07","Tablet 11","Tablets",9000,7300),
          ("P08","Tablet Mini 8","Tablets",6000,4850),
          ("P09","Laptop Pro 14","Computers",22500,18500),
          ("P10","Ink Cartridge Pack","Accessories",900,620),
          ("P11","Wireless Headphones","Audio",2500,1700),
          ("P12","Desktop Tower X2","Computers",18000,14900),
          ("P13","Laptop Air 13","Computers",21000,17200)
        ]
        branches = [
          ("B01","ABC Retail Cairo","Cairo","Cairo"),
          ("B02","ABC Retail Giza","Giza","Giza"),
          ("B03","ABC Retail Alexandria","Alexandria","Alexandria")
        ]
        conn.executemany("INSERT INTO Dim_Customer VALUES (?,?,?,?,?,?)", customers)
        conn.executemany("INSERT INTO Dim_Product VALUES (?,?,?,?,?)", products)
        conn.executemany("INSERT INTO Dim_Branch VALUES (?,?,?,?)", branches)
        import datetime
        for year in (2024, 2025):
            d = datetime.date(year,1,1)
            while d.year == year:
                q = (d.month-1)//3+1
                conn.execute("INSERT INTO Dim_Date VALUES (?,?,?,?,?,?,?)",
                    (int(d.strftime("%Y%m%d")), d.isoformat(), d.day, d.month,
                     d.strftime("%B"), q, year))
                d += datetime.timedelta(days=1)
        # Demonstration transactions: generated because the PDF contains samples, not the complete source workbook.
        import random
        random.seed(42)
        customer_ids = [c[0] for c in customers[:-1]]
        product_ids = [p[0] for p in products]
        branch_ids = [b[0] for b in branches]
        prices = {p[0]:p[3] for p in products}
        sale_id = 1002
        for i in range(80):
            year = 2024 if i < 40 else 2025
            month = (i % 12) + 1
            day = (i % 25) + 1
            date_id = int(f"{year}{month:02d}{day:02d}")
            cid = random.choice(customer_ids)
            pid = random.choice(product_ids)
            bid = random.choice(branch_ids)
            qty = random.randint(1,3)
            price = prices[pid]
            conn.execute("""INSERT INTO Fact_Sales
                (Sale_ID,Date_ID,Customer_ID,Product_ID,Branch_ID,Quantity,Unit_Price,Total_Sales)
                VALUES (?,?,?,?,?,?,?,?)""",
                (sale_id,date_id,cid,pid,bid,qty,price,qty*price))
            sale_id += 1
    conn.commit()
    conn.close()

@app.route("/")
def dashboard():
    conn = db()
    k = conn.execute("""SELECT COALESCE(SUM(Total_Sales),0) sales,
        COALESCE(SUM(Quantity),0) qty, COUNT(DISTINCT Customer_ID) customers,
        COUNT(*) transactions FROM Fact_Sales""").fetchone()
    branches = conn.execute("""SELECT b.Branch_Name name, SUM(f.Total_Sales) sales
        FROM Fact_Sales f JOIN Dim_Branch b USING(Branch_ID)
        GROUP BY b.Branch_ID ORDER BY sales DESC""").fetchall()
    products = conn.execute("""SELECT p.Product_Name name, SUM(f.Total_Sales) sales
        FROM Fact_Sales f JOIN Dim_Product p USING(Product_ID)
        GROUP BY p.Product_ID ORDER BY sales DESC LIMIT 5""").fetchall()
    months = conn.execute("""SELECT d.Year year, d.Month month, d.Month_Name name,
        SUM(f.Total_Sales) sales FROM Fact_Sales f JOIN Dim_Date d USING(Date_ID)
        GROUP BY d.Year,d.Month ORDER BY d.Year,d.Month""").fetchall()
    categories = conn.execute("""SELECT p.Category name, SUM(f.Total_Sales) sales
        FROM Fact_Sales f JOIN Dim_Product p USING(Product_ID)
        GROUP BY p.Category ORDER BY sales DESC""").fetchall()
    conn.close()
    return render_template("dashboard.html", k=k, branches=branches, products=products,
                           months=months, categories=categories, page="dashboard")

@app.route("/sales")
def sales():
    conn=db()
    rows=conn.execute("""SELECT f.Sale_ID, d.Full_Date, c.Customer_Name,
        p.Product_Name, b.Branch_Name, f.Quantity, f.Unit_Price, f.Total_Sales
        FROM Fact_Sales f JOIN Dim_Date d USING(Date_ID)
        JOIN Dim_Customer c USING(Customer_ID) JOIN Dim_Product p USING(Product_ID)
        JOIN Dim_Branch b USING(Branch_ID) ORDER BY f.Sale_ID DESC LIMIT 100""").fetchall()
    conn.close()
    return render_template("table.html", title="Sales Transactions", rows=rows, page="sales")

@app.route("/<kind>")
def dimensions(kind):
    allowed={"products":("Products","Dim_Product"),"customers":("Customers","Dim_Customer"),"branches":("Branches","Dim_Branch")}
    if kind not in allowed: return "Not found",404
    title,table=allowed[kind]
    conn=db(); rows=conn.execute(f"SELECT * FROM {table}").fetchall(); conn.close()
    return render_template("table.html",title=title,rows=rows,page=kind)

@app.route("/analytics")
def analytics():
    conn=db()
    yearly=conn.execute("""SELECT d.Year, SUM(f.Total_Sales) Total_Sales
        FROM Fact_Sales f JOIN Dim_Date d USING(Date_ID) GROUP BY d.Year ORDER BY d.Year""").fetchall()
    quarterly=conn.execute("""SELECT d.Year,d.Quarter,SUM(f.Total_Sales) Total_Sales
        FROM Fact_Sales f JOIN Dim_Date d USING(Date_ID)
        GROUP BY d.Year,d.Quarter ORDER BY d.Year,d.Quarter""").fetchall()
    slice_rows=conn.execute("""SELECT d.Year,SUM(f.Total_Sales) Total_Sales
        FROM Fact_Sales f JOIN Dim_Date d USING(Date_ID)
        WHERE d.Year=2024 GROUP BY d.Year""").fetchall()
    dice=conn.execute("""SELECT p.Category,b.Branch_Name,SUM(f.Total_Sales) Total_Sales
        FROM Fact_Sales f JOIN Dim_Product p USING(Product_ID)
        JOIN Dim_Branch b USING(Branch_ID)
        WHERE p.Category IN ('Computers','Tablets')
        AND b.Branch_ID IN ('B01','B03')
        GROUP BY p.Category,b.Branch_ID ORDER BY p.Category,b.Branch_ID""").fetchall()
    conn.close()
    return render_template("analytics.html",yearly=yearly,quarterly=quarterly,slice_rows=slice_rows,dice=dice,page="analytics")

@app.route("/reference")
def reference():
    return render_template("reference.html",page="reference")

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1",port=5000,debug=False)
