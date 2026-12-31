from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, flash, redirect, render_template_string, request, url_for

from price_monitor import ensure_database, load_dataset_into_sqlite

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "price_monitor.db"
DATASET_PATH = Path(os.getenv("DATASET_PATH", str(BASE_DIR / "data" / "clean_prices.csv")))
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "local-price-watchlist-dev-key")


def db_connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_app_data():
    conn = ensure_database(DB_PATH)
    conn.close()
    with db_connect() as conn:
        exists = conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='price_history'").fetchone()
        count = conn.execute("SELECT COUNT(*) FROM price_history").fetchone()[0] if exists else 0
    if count == 0 and DATASET_PATH.exists():
        load_dataset_into_sqlite(DATASET_PATH, DB_PATH)


def get_dashboard_data():
    with db_connect() as conn:
        items = conn.execute("SELECT * FROM watchlist WHERE is_active=1 ORDER BY created_at DESC").fetchall()
        total_prices = conn.execute("SELECT COUNT(*) FROM price_history").fetchone()[0] if conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='price_history'"
        ).fetchone() else 0
        products = []
        for item in items:
            latest = conn.execute(
                "SELECT price, in_stock, date FROM price_history WHERE CAST(prod_id AS TEXT)=? AND website=? ORDER BY date DESC LIMIT 1",
                (str(item["prod_id"]), item["website"]),
            ).fetchone() if total_prices else None
            history = conn.execute(
                "SELECT price, date FROM price_history WHERE CAST(prod_id AS TEXT)=? AND website=? AND price IS NOT NULL ORDER BY date DESC LIMIT 60",
                (str(item["prod_id"]), item["website"]),
            ).fetchall() if total_prices else []
            current_price = float(latest["price"]) if latest and latest["price"] is not None else None
            target = float(item["target_price"])
            in_stock = str(latest["in_stock"]).strip().lower() in {"1", "1.0", "true", "yes", "available"} if latest else None
            products.append({
                "id": item["id"], "prod_id": item["prod_id"], "name": item["product_name"],
                "website": item["website"], "target": target, "email": item["user_email"],
                "price": current_price, "in_stock": in_stock,
                "triggered": current_price is not None and in_stock and current_price <= target,
                "history": [float(row["price"]) for row in reversed(history) if row["price"] is not None],
            })
    alerts = sum(1 for p in products if p["triggered"])
    tracked = len(products)
    return products, {"tracked": tracked, "alerts": alerts, "available": sum(1 for p in products if p["in_stock"]), "records": total_prices}


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PricePulse | Price Monitoring</title>
<style>
:root{--bg:#f4f7fb;--ink:#172033;--muted:#718096;--line:#e7ecf3;--blue:#315bea;--navy:#17264b;--green:#0b9b72;--red:#d94b61;--card:#fff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,Segoe UI,Arial,sans-serif}.shell{display:flex;min-height:100vh}.side{width:238px;background:#111d39;color:#dce5ff;padding:26px 18px;flex-shrink:0}.brand{font-size:21px;font-weight:800;color:white;letter-spacing:-.5px;margin:4px 10px 38px}.brand span{color:#7fa0ff}.nav-label{font-size:10px;color:#8190b5;text-transform:uppercase;letter-spacing:1.5px;margin:22px 12px 9px}.nav{display:block;padding:11px 13px;margin:4px 0;border-radius:9px;color:#cbd6f3;text-decoration:none}.nav.active,.nav:hover{background:#26385f;color:#fff}.side-note{margin:45px 8px 0;padding:13px;border:1px solid #344469;border-radius:10px;color:#aebcdd;font-size:12px}.main{flex:1;min-width:0;padding:30px 38px 50px;max-width:1600px;margin:auto;width:100%}.top{display:flex;align-items:center;justify-content:space-between;margin-bottom:26px}.eyebrow{color:var(--muted);font-size:12px}.h1{font-size:27px;letter-spacing:-.7px;margin:3px 0;font-weight:750}.user{background:#e8edff;color:#315bea;border-radius:50%;width:38px;height:38px;display:grid;place-items:center;font-weight:700}.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin-bottom:22px}.stat,.panel,.product{background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:0 4px 18px #263b6508}.stat{padding:18px 20px}.stat-top{display:flex;justify-content:space-between;color:var(--muted);font-size:12px}.stat strong{display:block;font-size:27px;margin-top:7px;letter-spacing:-.7px}.stat-icon{width:32px;height:32px;display:grid;place-items:center;border-radius:9px;background:#edf1ff;color:var(--blue);font-weight:800}.layout{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(300px,.85fr);gap:18px;align-items:start}.panel{padding:20px;margin-bottom:18px}.panel-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:17px}.panel h2{font-size:16px;margin:0}.sub{color:var(--muted);font-size:12px}.btn{border:0;border-radius:8px;padding:10px 14px;background:var(--blue);color:#fff;font-weight:650;cursor:pointer;text-decoration:none;display:inline-block}.btn:hover{filter:brightness(.94)}.btn-light{background:#edf1ff;color:#315bea}.btn-danger{background:#fff0f2;color:#c63d54;padding:7px 10px}.product{padding:17px 18px;margin-bottom:12px}.prod-head{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}.prod-name{font-size:14px;font-weight:700}.meta{font-size:11px;color:var(--muted);margin-top:3px}.pill{font-size:10px;font-weight:700;padding:5px 9px;border-radius:30px;white-space:nowrap;background:#edf1f6;color:#627087}.pill.good{background:#e7f8f2;color:#07835f}.pill.warn{background:#fff0f2;color:#c63d54}.price-row{display:flex;align-items:end;gap:20px;margin:16px 0 12px}.price{font-size:25px;font-weight:800;letter-spacing:-.8px}.target{color:var(--muted);font-size:11px}.target b{display:block;color:#34415b;font-size:13px}.bar{height:6px;background:#edf0f5;border-radius:8px;overflow:hidden}.bar span{display:block;height:100%;background:linear-gradient(90deg,#5276f5,#32b9a0);border-radius:8px}.product-foot{display:flex;justify-content:space-between;align-items:center;margin-top:12px;color:var(--muted);font-size:11px}.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}.field.full{grid-column:1/-1}label{display:block;font-size:11px;font-weight:700;color:#526078;margin-bottom:5px}input{width:100%;border:1px solid #dce3ed;border-radius:8px;padding:10px 11px;font:inherit;outline:none}input:focus{border-color:#7892f7;box-shadow:0 0 0 3px #315bea16}.form-actions{display:flex;gap:8px;margin-top:14px}.empty{text-align:center;padding:28px;color:var(--muted)}.empty strong{display:block;color:#34415b;margin-bottom:4px}.flash{padding:10px 13px;border-radius:8px;background:#eaf8f2;color:#087b59;margin-bottom:16px}.flash.error{background:#fff0f2;color:#bd3c52}.mini{font-size:11px;color:var(--muted)}.chart-wrap{height:160px}.chart{width:100%;height:150px}.legend{display:flex;gap:15px;font-size:10px;color:var(--muted)}.dot{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:5px;background:#315bea}.dot.orange{background:#e7a23a}.footer{color:#99a3b4;text-align:center;font-size:11px;margin-top:24px}
@media(max-width:1000px){.side{width:190px}.main{padding:24px}.stats{grid-template-columns:repeat(2,1fr)}.layout{grid-template-columns:1fr}}@media(max-width:650px){.side{display:none}.main{padding:18px 13px}.stats{gap:9px}.stat{padding:13px}.stat strong{font-size:22px}.form-grid{grid-template-columns:1fr}.field.full{grid-column:auto}.top{margin-bottom:18px}}
</style></head><body><div class="shell"><aside class="side"><div class="brand">Price<span>Pulse</span>.</div><div class="nav-label">Workspace</div><a class="nav active" href="/">▦ &nbsp; Overview</a><a class="nav" href="#watchlist">♡ &nbsp; My watchlist</a><a class="nav" href="#add-product">＋ &nbsp; Add product</a><div class="nav-label">System</div><a class="nav" href="/load-data">↻ &nbsp; Refresh dataset</a><div class="side-note"> <b>Monitoring status</b><br><span style="color:#65d9b4">●</span> Local demo engine active<br><span class="mini" style="color:#aebcdd">Using the supplied retailer CSV snapshot.</span></div></aside>
<main class="main"><header class="top"><div><div class="eyebrow">WORKSPACE / OVERVIEW</div><div class="h1">Price monitoring dashboard</div><div class="sub">Track products, monitor price movements and manage target alerts.</div></div><div class="user">P</div></header>
{% with messages=get_flashed_messages(with_categories=true) %}{% for category,message in messages %}<div class="flash {{ 'error' if category=='error' else '' }}">{{ message }}</div>{% endfor %}{% endwith %}
<section class="stats"><div class="stat"><div class="stat-top">Tracked products <span class="stat-icon">▣</span></div><strong>{{ stats.tracked }}</strong><div class="mini">Active watchlist entries</div></div><div class="stat"><div class="stat-top">Target price alerts <span class="stat-icon">♢</span></div><strong>{{ stats.alerts }}</strong><div class="mini">Current price at or below target</div></div><div class="stat"><div class="stat-top">In-stock products <span class="stat-icon">✓</span></div><strong>{{ stats.available }}</strong><div class="mini">Based on latest dataset record</div></div><div class="stat"><div class="stat-top">Price records <span class="stat-icon">⌁</span></div><strong>{{ stats.records }}</strong><div class="mini">Rows loaded into local database</div></div></section>
<div class="layout"><section id="watchlist"><div class="panel"><div class="panel-head"><div><h2>Tracked products</h2><div class="sub">Your product and retailer watchlist</div></div><a class="btn btn-light" href="#add-product">+ Add product</a></div>
{% for p in products %}<article class="product"><div class="prod-head"><div><div class="prod-name">{{ p.name }}</div><div class="meta">ID {{ p.prod_id }} · {{ p.website }}</div></div>{% if p.triggered %}<span class="pill warn">TARGET REACHED</span>{% elif p.in_stock %}<span class="pill good">IN STOCK</span>{% elif p.in_stock == false %}<span class="pill">OUT OF STOCK</span>{% else %}<span class="pill">NO PRICE DATA</span>{% endif %}</div><div class="price-row"><div><div class="mini">LATEST PRICE (USD)</div><div class="price">{% if p.price is not none %}${{'%.2f'|format(p.price)}}{% else %}—{% endif %}</div></div><div class="target">TARGET PRICE<b>${{'%.2f'|format(p.target)}}</b></div></div><div class="bar"><span style="width:{{ [((p.target / p.price * 100) if p.price and p.price > 0 else 0),100]|min }}%"></span></div><div class="product-foot"><span>{{ 'Price is at or below your target.' if p.triggered else 'Alert when in-stock price reaches target.' }}</span><form method="post" action="{{ url_for('delete_entry',entry_id=p.id) }}" onsubmit="return confirm('Remove this product from your watchlist?')"><button class="btn btn-danger" type="submit">Remove</button></form></div></article>{% else %}<div class="empty"><strong>Your watchlist is empty</strong>Add a product using the form to start monitoring.</div>{% endfor %}</div>
<div class="panel"><div class="panel-head"><div><h2>Price trend overview</h2><div class="sub">Latest available sample history for tracked products</div></div><div class="legend"><span><i class="dot"></i>Price</span></div></div><div class="chart-wrap"><canvas id="trend" class="chart"></canvas></div><div class="mini">This chart uses historical rows in the provided CSV dataset; it is not a live retailer feed.</div></div></section>
<aside><div class="panel" id="add-product"><div class="panel-head"><div><h2>Add to watchlist</h2><div class="sub">Set your target price and alert email</div></div></div><form method="post" action="/watchlist"><div class="form-grid"><div class="field"><label>PRODUCT ID</label><input name="prod_id" required placeholder="e.g. 797362"></div><div class="field"><label>PRODUCT NAME</label><input name="product_name" required placeholder="Product name"></div><div class="field full"><label>RETAILER WEBSITE</label><input name="website" type="url" required placeholder="https://www.example.com"></div><div class="field"><label>TARGET PRICE (USD)</label><input name="target_price" type="number" min="0.01" step="0.01" required placeholder="99.99"></div><div class="field"><label>ALERT EMAIL</label><input name="user_email" type="email" required placeholder="you@example.com"></div></div><div class="form-actions"><button class="btn" type="submit" style="flex:1">Add to watchlist</button></div></form></div>
<div class="panel"><div class="panel-head"><div><h2>Data & monitoring</h2><div class="sub">Local development controls</div></div></div><p class="mini">Load the supplied retailer dataset into SQLite again to refresh the sample price records.</p><a class="btn btn-light" href="/load-data" style="width:100%;text-align:center">↻ Refresh sample data</a><hr style="border:0;border-top:1px solid var(--line);margin:17px 0"><div class="mini"><b>Current mode</b><br>Dataset-backed monitoring<br><br><b>Currency</b><br>USD (sample Lowe's data)<br><br><b>Notifications</b><br>Target status shown in dashboard. SMTP delivery can be configured separately.</div></div></aside></div><div class="footer">PricePulse · Automated Distributed Web Scraping & Dynamic Price Tracking System</div></main></div>
<script>
const series={{ chart_values|tojson }};const canvas=document.getElementById('trend');const ctx=canvas.getContext('2d');function draw(){const w=canvas.clientWidth,h=canvas.clientHeight,dpr=window.devicePixelRatio||1;canvas.width=w*dpr;canvas.height=h*dpr;ctx.scale(dpr,dpr);ctx.clearRect(0,0,w,h);ctx.strokeStyle='#e9edf4';ctx.lineWidth=1;for(let i=0;i<4;i++){let y=12+i*(h-28)/3;ctx.beginPath();ctx.moveTo(8,y);ctx.lineTo(w-8,y);ctx.stroke()}if(series.length<2)return;let min=Math.min(...series),max=Math.max(...series);if(max===min){max+=1;min-=1}ctx.strokeStyle='#315bea';ctx.lineWidth=2.5;ctx.beginPath();series.forEach((v,i)=>{let x=10+i*(w-20)/(series.length-1),y=h-15-(v-min)/(max-min)*(h-32);i?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.stroke();ctx.fillStyle='#315bea';series.forEach((v,i)=>{let x=10+i*(w-20)/(series.length-1),y=h-15-(v-min)/(max-min)*(h-32);ctx.beginPath();ctx.arc(x,y,3,0,Math.PI*2);ctx.fill()})}draw();window.addEventListener('resize',draw);
</script></body></html>'''


@app.route("/")
def index():
    initialize_app_data()
    products, stats = get_dashboard_data()
    chart_values = next((p["history"] for p in products if len(p["history"]) > 1), [])
    return render_template_string(PAGE, products=products, stats=stats, chart_values=chart_values)


@app.route("/watchlist", methods=["POST"])
def add_entry():
    prod_id = request.form.get("prod_id", "").strip()
    product_name = request.form.get("product_name", "").strip()
    website = request.form.get("website", "").strip()
    email = request.form.get("user_email", "").strip()
    try:
        target = float(request.form.get("target_price", ""))
        parsed = urlparse(website)
        if not prod_id or not product_name or not email or target <= 0 or parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError
    except (TypeError, ValueError):
        flash("Please enter valid product details, a full website URL and a target price greater than zero.", "error")
        return redirect(url_for("index") + "#add-product")
    with db_connect() as conn:
        conn.execute("INSERT INTO watchlist (prod_id,product_name,website,target_price,user_email,is_active) VALUES (?,?,?,?,?,1)",
                     (prod_id, product_name, website, target, email))
    flash("Product added to your watchlist.")
    return redirect(url_for("index"))


@app.route("/watchlist/<int:entry_id>/delete", methods=["POST"])
def delete_entry(entry_id: int):
    with db_connect() as conn:
        conn.execute("UPDATE watchlist SET is_active=0 WHERE id=?", (entry_id,))
    flash("Product removed from your active watchlist.")
    return redirect(url_for("index"))


@app.route("/load-data")
def load_data():
    if not DATASET_PATH.exists():
        flash(f"Dataset file not found: {DATASET_PATH}", "error")
    else:
        count = load_dataset_into_sqlite(DATASET_PATH, DB_PATH)
        flash(f"Sample dataset refreshed: {count} price records loaded.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    initialize_app_data()
    # Keep the reloader disabled: it avoids signal/thread errors in some IDE terminals.
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
