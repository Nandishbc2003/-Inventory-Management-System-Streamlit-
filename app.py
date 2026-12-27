
import streamlit as st, pandas as pd, io, os
from datetime import date
import streamlit.components.v1 as components
from database import init_db, query, execute, log, DB_PATH
from api import get_products, create_product, adjust_stock, low_stock, dashboard_kpi
from ui import CSS, hero, kpi

st.set_page_config(page_title="Inventory Management System", page_icon="📦", layout="wide")
init_db()
st.markdown(CSS, unsafe_allow_html=True)

def df(sql, params=()):
    rows=query(sql,params); return pd.DataFrame(rows)
def money(x): return f"₹{float(x or 0):,.2f}"
def download(df_, name):
    st.download_button(f"⬇ Download {name} Excel/CSV", df_.to_csv(index=False).encode(), name+".csv", "text/csv")

st.sidebar.title("📦 Inventory Pro")
st.sidebar.caption("50 Features • Streamlit • SQLite • Python API • HTML/CSS/JS")
menu=st.sidebar.radio("MENU", ["🏠 Dashboard","📦 Products","🗂 Masters","🛒 Purchases","🧾 Sales / POS","🏬 Stock","📊 Reports","📈 Analytics","⚙ Settings & API"])
company=query("SELECT * FROM company WHERE id=1")
st.sidebar.info(company[0]["name"] if company else "My Company")

# JS live clock inside UI
components.html("<div style='font-family:Poppins;color:#4C1D95;font-weight:700' id='c'></div><script>function t(){document.getElementById('c').innerText='🕒 Live: '+new Date().toLocaleString()}t();setInterval(t,1000)</script>", height=28)

if menu=="🏠 Dashboard":
    st.markdown(hero("Inventory Management System","Grand full-stack Streamlit app • Products • Purchase • Sales • Stock • GST • Reports • API"), unsafe_allow_html=True)
    k=dashboard_kpi(); c=st.columns(5)
    for col,label,val in zip(c,["Products","Stock Value","Sales","Purchases","Low Stock"],[k["products"],money(k["stock_value"]),money(k["sales"]),money(k["purchases"]),k["low_stock"]]):
        col.markdown(kpi(label,val), unsafe_allow_html=True)
    st.subheader("⚠ Low Stock Alerts + Reorder Suggestion")
    low=pd.DataFrame(low_stock())
    if not low.empty:
        low["suggested_order_qty"]=low["reorder_level"]*2-low["current_stock"]
        st.dataframe(low[["sku","name","current_stock","reorder_level","suggested_order_qty","warehouse"]], use_container_width=True)
    else: st.success("No low stock")
    a,b=st.columns(2)
    with a:
        st.subheader("Category Stock Value")
        d=df("SELECT category, SUM(current_stock*cost_price) value FROM products GROUP BY category")
        if not d.empty: st.bar_chart(d.set_index("category"))
    with b:
        st.subheader("Recent Stock Ledger")
        st.dataframe(df("SELECT * FROM stock_ledger ORDER BY id DESC LIMIT 10"), use_container_width=True)

elif menu=="📦 Products":
    st.markdown(hero("Product Master","SKU • Barcode • HSN • GST • Batch • Expiry • Warehouse • Price List"), unsafe_allow_html=True)
    tab1,tab2,tab3=st.tabs(["Add Product","Product List / Search","Import Excel/CSV"])
    cats=[r["name"] for r in query("SELECT name FROM categories")] or ["General"]
    brands=[r["name"] for r in query("SELECT name FROM brands")] or ["Generic"]
    whs=[r["name"] for r in query("SELECT name FROM warehouses")] or ["Main Warehouse"]
    with tab1:
        with st.form("add_product"):
            c1,c2,c3=st.columns(3)
            sku=c1.text_input("SKU *", f"SKU-{1000+len(get_products())+1}"); barcode=c2.text_input("Barcode"); name=c3.text_input("Product Name *")
            category=c1.selectbox("Category",cats); brand=c2.selectbox("Brand",brands); warehouse=c3.selectbox("Warehouse",whs)
            hsn=c1.text_input("HSN Code"); uom=c2.selectbox("UOM",["PCS","KG","LTR","BOX","BAG","STRIP"]); gst=c3.number_input("GST %",0.0,28.0,18.0)
            cost=c1.number_input("Cost Price",0.0); sell=c2.number_input("Selling Price",0.0); mrp=c3.number_input("MRP",0.0)
            opening=c1.number_input("Opening Stock",0.0); reorder=c2.number_input("Reorder Level",0.0,100000.0,10.0)
            batch=c3.text_input("Batch / Lot No"); expiry=c1.date_input("Expiry Date", date.today())
            if st.form_submit_button("✅ Save Product"):
                if not name: st.error("Product name required")
                else:
                    try:
                        create_product(dict(sku=sku,barcode=barcode,name=name,category=category,brand=brand,warehouse=warehouse,hsn=hsn,uom=uom,gst_rate=gst,cost_price=cost,selling_price=sell,mrp=mrp,current_stock=opening,reorder_level=reorder,batch_no=batch,expiry_date=str(expiry)))
                        st.success("Product saved"); st.rerun()
                    except Exception as e: st.error(str(e))
    with tab2:
        s=st.text_input("🔎 Search SKU / Name / Barcode")
        d=pd.DataFrame(get_products(s))
        st.dataframe(d, use_container_width=True)
        if not d.empty: download(d,"products")
        if not d.empty:
            pid=st.selectbox("Delete Product ID", d["id"].tolist())
            if st.button("🗑 Delete Selected"):
                execute("DELETE FROM products WHERE id=?",(int(pid),)); log("DELETE_PRODUCT",str(pid)); st.rerun()
    with tab3:
        st.caption("CSV columns: sku,barcode,name,category,brand,hsn,uom,cost_price,selling_price,mrp,gst_rate,reorder_level,current_stock,warehouse,batch_no,expiry_date")
        f=st.file_uploader("Upload CSV",type=["csv"])
        if f and st.button("Import Products"):
            imp=pd.read_csv(f); ok=0
            for _,r in imp.iterrows():
                try: create_product(r.to_dict()); ok+=1
                except Exception: pass
            st.success(f"Imported {ok} products")

elif menu=="🗂 Masters":
    st.markdown(hero("Masters","Category • Brand • Warehouse • Supplier • Customer • UOM • Tax"), unsafe_allow_html=True)
    tabs=st.tabs(["Categories","Brands","Warehouses","Suppliers","Customers"])
    simple=[("categories","Category"),("brands","Brand")]
    for i,(table,label) in enumerate(simple):
        with tabs[i]:
            n=st.text_input(f"New {label}",key=table)
            if st.button(f"Add {label}",key="b"+table) and n:
                execute(f"INSERT OR IGNORE INTO {table}(name) VALUES(?)",(n,)); st.rerun()
            st.dataframe(df(f"SELECT * FROM {table}"),use_container_width=True)
    with tabs[2]:
        n=st.text_input("Warehouse Name"); loc=st.text_input("Location / Bin Area")
        if st.button("Add Warehouse") and n: execute("INSERT OR IGNORE INTO warehouses(name,location) VALUES(?,?)",(n,loc)); st.rerun()
        st.dataframe(df("SELECT * FROM warehouses"),use_container_width=True)
    for i,table in [(3,"suppliers"),(4,"customers")]:
        with tabs[i]:
            with st.form(table):
                n=st.text_input("Name *"); ph=st.text_input("Phone"); em=st.text_input("Email"); gstin=st.text_input("GSTIN"); ad=st.text_area("Address")
                if st.form_submit_button("Save") and n:
                    execute(f"INSERT INTO {table}(name,phone,email,gstin,address) VALUES(?,?,?,?,?)",(n,ph,em,gstin,ad)); st.rerun()
            st.dataframe(df(f"SELECT * FROM {table}"),use_container_width=True)

elif menu in ["🛒 Purchases","🧾 Sales / POS"]:
    is_purchase = menu.startswith("🛒")
    st.markdown(hero("Purchases: PO / GRN / Invoice / Return" if is_purchase else "Sales: Quotation / Order / Invoice / POS / Return",
                     "Stock auto updates • GST auto calculation • Ledger auto entry"), unsafe_allow_html=True)
    products=get_products(); pmap={f"{p['sku']} - {p['name']} (Stock {p['current_stock']})":p for p in products}
    parties=[r["name"] for r in query("SELECT name FROM suppliers" if is_purchase else "SELECT name FROM customers")] or ["Walk-in"]
    with st.form("txn"):
        c1,c2,c3=st.columns(3)
        doc=c1.selectbox("Document Type", ["Purchase Order","GRN","Purchase Invoice","Purchase Return"] if is_purchase else ["Quotation","Sales Order","Sales Invoice","POS Bill","Sales Return","Delivery Challan"])
        party=c2.selectbox("Supplier" if is_purchase else "Customer", parties)
        ref=c3.text_input("Ref No", ("PUR-" if is_purchase else "SAL-")+str(date.today().strftime("%Y%m%d")))
        prod_label=st.selectbox("Product", list(pmap.keys())); p=pmap[prod_label]
        qty=c1.number_input("Qty",0.0,100000.0,1.0); rate=c2.number_input("Rate",0.0,1000000.0,float(p["cost_price"] if is_purchase else p["selling_price"]))
        discount=c3.number_input("Discount %",0.0,100.0,0.0)
        transport=st.text_input("Transport / E-way / Vehicle Details (optional)")
        if st.form_submit_button("✅ Save Transaction"):
            taxable=qty*rate*(1-discount/100); total=taxable*(1+float(p["gst_rate"])/100)
            is_return="Return" in doc; no_stock=doc in ["Purchase Order","Quotation","Sales Order"]
            delta=0
            if not no_stock:
                delta=( -qty if is_return else qty) if is_purchase else (qty if is_return else -qty)
                if delta<0 and p["current_stock"]+delta<0: st.error("Insufficient stock"); st.stop()
            if is_purchase:
                execute("INSERT INTO purchases(ref_no,doc_type,supplier,product_id,qty,rate,gst_rate,total) VALUES(?,?,?,?,?,?,?,?)",(ref,doc,party,p["id"],qty,rate,p["gst_rate"],total))
            else:
                execute("INSERT INTO sales(ref_no,doc_type,customer,product_id,qty,rate,discount,gst_rate,total) VALUES(?,?,?,?,?,?,?,?,?)",(ref,doc,party,p["id"],qty,rate,discount,p["gst_rate"],total))
            if delta!=0: adjust_stock(p["id"],delta,doc.upper(),rate,ref,p["warehouse"])
            st.success(f"Saved {doc} {ref} Total {money(total)} {transport}"); st.rerun()
    table="purchases" if is_purchase else "sales"
    d=df(f"SELECT * FROM {table} ORDER BY id DESC"); st.dataframe(d,use_container_width=True)
    if not d.empty: download(d,table)

elif menu=="🏬 Stock":
    st.markdown(hero("Stock Control","Ledger • Transfer • Adjustment • Audit Count • Expiry FEFO • Batch • Serial Note"), unsafe_allow_html=True)
    tabs=st.tabs(["Stock Ledger","Adjustment / Transfer","Physical Audit","Expiry & Batch"])
    with tabs[0]:
        d=df("SELECT l.*,p.sku,p.name FROM stock_ledger l LEFT JOIN products p ON p.id=l.product_id ORDER BY l.id DESC")
        st.dataframe(d,use_container_width=True)
        if not d.empty: download(d,"stock_ledger")
    products=get_products(); pmap={f"{p['sku']} - {p['name']}":p for p in products}
    with tabs[1]:
        label=st.selectbox("Product",list(pmap.keys()),key="adjp"); p=pmap[label]
        typ=st.selectbox("Type",["ADJUSTMENT","TRANSFER_IN","TRANSFER_OUT","DAMAGE","OPENING"])
        qty=st.number_input("Qty (+ add / - reduce)",-100000.0,100000.0,1.0)
        wh=st.text_input("Warehouse / To Location",p["warehouse"])
        if st.button("Save Stock Movement"):
            adjust_stock(p["id"],qty,typ,p["cost_price"],"ADJ-"+str(date.today()),wh); st.success("Stock updated"); st.rerun()
    with tabs[2]:
        label=st.selectbox("Audit Product",list(pmap.keys()),key="audp"); p=pmap[label]
        st.write("System Stock:",p["current_stock"])
        counted=st.number_input("Physical Counted Qty",0.0,100000.0,float(p["current_stock"]))
        variance=counted-p["current_stock"]; st.write("Variance:",variance)
        if st.button("Post Audit Variance"):
            adjust_stock(p["id"],variance,"STOCK_AUDIT",p["cost_price"],"AUDIT-"+str(date.today()),p["warehouse"]); st.rerun()
    with tabs[3]:
        d=df("SELECT sku,name,batch_no,expiry_date,current_stock,warehouse FROM products ORDER BY expiry_date")
        st.dataframe(d,use_container_width=True); st.caption("FEFO: sell earliest expiry first.")

elif menu=="📊 Reports":
    st.markdown(hero("Reports","Valuation • Ageing • ABC • Dead Stock • Ledgers • GST Summary"), unsafe_allow_html=True)
    d=pd.DataFrame(get_products())
    if not d.empty:
        d["stock_value"]=d["current_stock"]*d["cost_price"]; d["potential_sales"]=d["current_stock"]*d["selling_price"]
        st.subheader("Inventory Valuation (Weighted Avg / Cost)"); st.dataframe(d[["sku","name","current_stock","cost_price","stock_value","potential_sales"]],use_container_width=True); download(d,"valuation")
        d_sorted=d.sort_values("stock_value",ascending=False); total=d_sorted["stock_value"].sum() or 1
        d_sorted["cum_pct"]=d_sorted["stock_value"].cumsum()/total*100
        d_sorted["ABC"]=d_sorted["cum_pct"].apply(lambda x:"A" if x<=70 else ("B" if x<=90 else "C"))
        st.subheader("ABC Analysis"); st.dataframe(d_sorted[["sku","name","stock_value","cum_pct","ABC"]],use_container_width=True)
    st.subheader("Fast / Slow / Dead Stock")
    st.dataframe(df("SELECT p.sku,p.name,p.current_stock,COALESCE(SUM(s.qty),0) sold_qty FROM products p LEFT JOIN sales s ON s.product_id=p.id GROUP BY p.id ORDER BY sold_qty DESC"),use_container_width=True)
    c1,c2=st.columns(2)
    with c1: st.subheader("Supplier Payable Summary"); st.dataframe(df("SELECT supplier,SUM(total) total FROM purchases GROUP BY supplier"),use_container_width=True)
    with c2: st.subheader("Customer Receivable Summary"); st.dataframe(df("SELECT customer,SUM(total) total FROM sales GROUP BY customer"),use_container_width=True)
    st.subheader("GST Summary Sales"); st.dataframe(df("SELECT gst_rate,SUM(total) total FROM sales GROUP BY gst_rate"),use_container_width=True)

elif menu=="📈 Analytics":
    st.markdown(hero("Analytics","Sales vs Purchase • Category Value • Top Products"), unsafe_allow_html=True)
    s=df("SELECT created_at,SUM(total) sales FROM sales GROUP BY created_at")
    p=df("SELECT created_at,SUM(total) purchases FROM purchases GROUP BY created_at")
    if not s.empty: st.line_chart(s.set_index("created_at"))
    if not p.empty: st.bar_chart(p.set_index("created_at"))
    st.dataframe(df("SELECT p.name,SUM(s.qty) qty,SUM(s.total) amount FROM sales s JOIN products p ON p.id=s.product_id GROUP BY p.name ORDER BY amount DESC"),use_container_width=True)

else:
    st.markdown(hero("Settings, Users, Backup & API","Company Profile • Roles • Audit Trail • DB Backup • Python API Test"), unsafe_allow_html=True)
    tabs=st.tabs(["Company","Users & Roles","Backup","Audit Log","API"])
    with tabs[0]:
        comp=company[0] if company else {}
        with st.form("company"):
            n=st.text_input("Company Name",comp.get("name","")); g=st.text_input("GSTIN",comp.get("gstin",""))
            ad=st.text_area("Address",comp.get("address","")); ph=st.text_input("Phone",comp.get("phone","")); em=st.text_input("Email",comp.get("email",""))
            if st.form_submit_button("Save Company"):
                execute("INSERT OR REPLACE INTO company(id,name,gstin,address,phone,email) VALUES(1,?,?,?,?,?)",(n,g,ad,ph,em)); st.rerun()
    with tabs[1]:
        st.dataframe(df("SELECT * FROM users"),use_container_width=True)
        u=st.text_input("Username"); r=st.selectbox("Role",["Admin","Manager","Store Keeper","Sales","Accountant","Viewer"]); br=st.text_input("Branch","Main")
        if st.button("Add User") and u: execute("INSERT OR IGNORE INTO users(username,role,branch) VALUES(?,?,?)",(u,r,br)); st.rerun()
    with tabs[2]:
        st.write("Database:",DB_PATH)
        if os.path.exists(DB_PATH):
            with open(DB_PATH,"rb") as fh: st.download_button("⬇ Backup Database (.db)",fh.read(),"inventory_backup.db")
        st.caption("Restore: replace data/inventory.db with backup file and restart app.")
    with tabs[3]:
        st.dataframe(df("SELECT * FROM audit_log ORDER BY id DESC LIMIT 100"),use_container_width=True)
    with tabs[4]:
        st.code("from api import get_products, dashboard_kpi, low_stock\nprint(dashboard_kpi())\n# Optional HTTP: pip install fastapi uvicorn\n# uvicorn api:fastapi_app --reload\n# GET /products  /dashboard  /low-stock",language="python")
        if st.button("▶ Test API: dashboard_kpi()"): st.json(dashboard_kpi())
        if st.button("▶ Test API: get_products()"): st.dataframe(pd.DataFrame(get_products()))
