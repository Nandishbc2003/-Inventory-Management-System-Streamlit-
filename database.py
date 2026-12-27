
import sqlite3, os
from datetime import date, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "inventory.db")
try:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    open(DB_PATH, "a").close()
except Exception:
    DB_PATH = "/tmp/inventory.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def execute(sql, params=()):
    conn = get_conn(); cur = conn.cursor(); cur.execute(sql, params); conn.commit()
    last = cur.lastrowid; conn.close(); return last

def query(sql, params=()):
    conn = get_conn(); rows = [dict(r) for r in conn.execute(sql, params).fetchall()]; conn.close(); return rows

def log(action, details=""):
    try: execute("INSERT INTO audit_log(action,details) VALUES(?,?)", (action, details))
    except Exception: pass

def init_db():
    conn = get_conn(); c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS company(id INTEGER PRIMARY KEY, name TEXT, gstin TEXT, address TEXT, phone TEXT, email TEXT);
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, role TEXT, branch TEXT);
    CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS brands(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE);
    CREATE TABLE IF NOT EXISTS warehouses(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, location TEXT);
    CREATE TABLE IF NOT EXISTS suppliers(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, phone TEXT, email TEXT, gstin TEXT, address TEXT);
    CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, phone TEXT, email TEXT, gstin TEXT, address TEXT);
    CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY AUTOINCREMENT, sku TEXT UNIQUE, barcode TEXT, name TEXT, category TEXT, brand TEXT, hsn TEXT, uom TEXT, cost_price REAL, selling_price REAL, mrp REAL, gst_rate REAL, reorder_level REAL, current_stock REAL, warehouse TEXT, batch_no TEXT, expiry_date TEXT, created_at TEXT DEFAULT CURRENT_DATE);
    CREATE TABLE IF NOT EXISTS stock_ledger(id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER, txn_type TEXT, qty REAL, rate REAL, ref_no TEXT, warehouse TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS purchases(id INTEGER PRIMARY KEY AUTOINCREMENT, ref_no TEXT, doc_type TEXT, supplier TEXT, product_id INTEGER, qty REAL, rate REAL, gst_rate REAL, total REAL, created_at TEXT DEFAULT CURRENT_DATE);
    CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY AUTOINCREMENT, ref_no TEXT, doc_type TEXT, customer TEXT, product_id INTEGER, qty REAL, rate REAL, discount REAL, gst_rate REAL, total REAL, created_at TEXT DEFAULT CURRENT_DATE);
    CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, details TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    conn.commit(); conn.close()
    if not query("SELECT * FROM products LIMIT 1"):
        seed()

def seed():
    for x in ["Electronics","Grocery","Stationery","Pharma","Hardware"]:
        execute("INSERT OR IGNORE INTO categories(name) VALUES(?)",(x,))
    for x in ["Generic","Samsung","Tata","Cipla","Asian Paints"]:
        execute("INSERT OR IGNORE INTO brands(name) VALUES(?)",(x,))
    execute("INSERT OR IGNORE INTO warehouses(name,location) VALUES(?,?)",("Main Warehouse","Bengaluru"))
    execute("INSERT OR IGNORE INTO warehouses(name,location) VALUES(?,?)",("Branch Store","Mysuru"))
    execute("INSERT INTO suppliers(name,phone,email,gstin,address) VALUES(?,?,?,?,?)",("ABC Traders","9876543210","abc@mail.com","29ABCDE1234F1Z5","Bengaluru"))
    execute("INSERT INTO customers(name,phone,email,gstin,address) VALUES(?,?,?,?,?)",("Walk-in Customer","9999999999","","",""))
    execute("INSERT OR IGNORE INTO users(username,role,branch) VALUES(?,?,?)",("admin","Admin","Main"))
    execute("INSERT OR IGNORE INTO users(username,role,branch) VALUES(?,?,?)",("storekeeper","Store Keeper","Main"))
    execute("INSERT OR REPLACE INTO company(id,name,gstin,address,phone,email) VALUES(1,?,?,?,?,?)",("My Inventory Company","29ABCDE1234F1Z5","Karnataka, India","9876543210","info@company.in"))
    demo=[
      ("SKU-1001","8901001","Wireless Mouse","Electronics","Generic","8471","PCS",450,799,999,18,10,42,"Main Warehouse","B101",str(date.today()+timedelta(days=365))),
      ("SKU-1002","8901002","Basmati Rice 5kg","Grocery","Tata","1006","BAG",520,699,750,5,20,15,"Main Warehouse","B102",str(date.today()+timedelta(days=90))),
      ("SKU-1003","8901003","A4 Notebook","Stationery","Generic","4820","PCS",60,120,150,12,50,200,"Branch Store","B103",str(date.today()+timedelta(days=720))),
      ("SKU-1004","8901004","Paracetamol 500mg","Pharma","Cipla","3004","STRIP",18,35,40,12,100,80,"Main Warehouse","P501",str(date.today()+timedelta(days=45))),
      ("SKU-1005","8901005","Wall Paint 1L","Hardware","Asian Paints","3209","LTR",380,650,720,18,8,6,"Main Warehouse","H201",str(date.today()+timedelta(days=540))),
    ]
    for d in demo:
        pid=execute("INSERT INTO products(sku,barcode,name,category,brand,hsn,uom,cost_price,selling_price,mrp,gst_rate,reorder_level,current_stock,warehouse,batch_no,expiry_date) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",d)
        execute("INSERT INTO stock_ledger(product_id,txn_type,qty,rate,ref_no,warehouse) VALUES(?,?,?,?,?,?)",(pid,"OPENING",d[12],d[7],"OPEN-001",d[13]))
