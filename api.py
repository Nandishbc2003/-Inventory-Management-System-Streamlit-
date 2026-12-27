
"""Python API layer. Use directly in Streamlit, or run optional FastAPI separately.
Install fastapi uvicorn only if you want HTTP API. Streamlit deploy does not need it.
Run: uvicorn api:fastapi_app --reload
"""
from database import query, execute, log

def get_products(search=""):
    return query("SELECT * FROM products WHERE name LIKE ? OR sku LIKE ? ORDER BY name", (f"%{search}%", f"%{search}%"))

def get_product(product_id):
    rows = query("SELECT * FROM products WHERE id=?", (product_id,))
    return rows[0] if rows else None

def create_product(data):
    pid = execute("""INSERT INTO products(sku,barcode,name,category,brand,hsn,uom,cost_price,selling_price,mrp,gst_rate,reorder_level,current_stock,warehouse,batch_no,expiry_date)
    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
    (data["sku"],data.get("barcode",""),data["name"],data.get("category",""),data.get("brand",""),data.get("hsn",""),data.get("uom","PCS"),
     data.get("cost_price",0),data.get("selling_price",0),data.get("mrp",0),data.get("gst_rate",18),data.get("reorder_level",10),
     data.get("current_stock",0),data.get("warehouse","Main Warehouse"),data.get("batch_no",""),data.get("expiry_date","")))
    if data.get("current_stock",0):
        execute("INSERT INTO stock_ledger(product_id,txn_type,qty,rate,ref_no,warehouse) VALUES(?,?,?,?,?,?)",
                (pid,"OPENING",data["current_stock"],data.get("cost_price",0),"OPEN-API",data.get("warehouse","")))
    log("CREATE_PRODUCT", data["sku"]); return pid

def adjust_stock(product_id, qty, txn_type="ADJUSTMENT", rate=0, ref_no="ADJ", warehouse=""):
    execute("UPDATE products SET current_stock=current_stock+? WHERE id=?", (qty, product_id))
    execute("INSERT INTO stock_ledger(product_id,txn_type,qty,rate,ref_no,warehouse) VALUES(?,?,?,?,?,?)",
            (product_id,txn_type,qty,rate,ref_no,warehouse))
    log(txn_type, f"product={product_id} qty={qty}")

def low_stock():
    return query("SELECT * FROM products WHERE current_stock<=reorder_level ORDER BY current_stock")

def dashboard_kpi():
    p=query("SELECT COUNT(*) c, COALESCE(SUM(current_stock*cost_price),0) v FROM products")[0]
    s=query("SELECT COALESCE(SUM(total),0) v FROM sales")[0]
    pu=query("SELECT COALESCE(SUM(total),0) v FROM purchases")[0]
    return {"products":p["c"],"stock_value":p["v"],"sales":s["v"],"purchases":pu["v"],"low_stock":len(low_stock())}

try:
    from fastapi import FastAPI
    fastapi_app = FastAPI(title="Inventory API")
    @fastapi_app.get("/products")
    def api_products(search: str = ""): return get_products(search)
    @fastapi_app.get("/dashboard")
    def api_dashboard(): return dashboard_kpi()
    @fastapi_app.get("/low-stock")
    def api_low(): return low_stock()
except Exception:
    fastapi_app = None
