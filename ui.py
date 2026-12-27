
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&display=swap');
html,body,[class*='css']{font-family:'Poppins',sans-serif}
.stApp{background:linear-gradient(135deg,#FFF7ED,#EEF2FF 45%,#ECFDF5)}
.hero{padding:28px;border-radius:24px;color:white;background:linear-gradient(120deg,#7C3AED,#DB2777,#F97316,#059669);background-size:300% 300%;animation:grad 8s ease infinite;box-shadow:0 18px 40px rgba(0,0,0,.18);margin-bottom:18px}
@keyframes grad{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
.hero h1{margin:0;font-size:42px}.hero p{opacity:.95}
.kpi{background:white;border-radius:20px;padding:18px;box-shadow:0 10px 25px rgba(0,0,0,.08);border-top:6px solid #7C3AED;animation:floaty 3s ease-in-out infinite}
@keyframes floaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
.kpi b{font-size:28px;color:#111827}.kpi span{color:#6B7280}
div[data-testid='stSidebar']{background:linear-gradient(180deg,#111827,#4C1D95);color:white}
div[data-testid='stSidebar'] *{color:white!important}
.stButton>button{border-radius:14px;background:linear-gradient(90deg,#7C3AED,#DB2777);color:white;border:0;font-weight:700}
</style>
"""
def hero(title, subtitle):
    return f"<div class='hero'><h1>{title}</h1><p>{subtitle}</p></div>"
def kpi(label, value):
    return f"<div class='kpi'><span>{label}</span><br><b>{value}</b></div>"
