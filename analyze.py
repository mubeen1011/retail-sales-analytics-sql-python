"""Raw CSV -> validated SQLite -> KPI exports + dashboard. Standard library + matplotlib."""
import csv, sqlite3, datetime as dt, json, html
from pathlib import Path
from decimal import Decimal
ROOT=Path(__file__).parent
def run():
    output=ROOT/'outputs'; output.mkdir(exist_ok=True)
    with (ROOT/'data'/'sales_raw.csv').open(encoding='utf-8',newline='') as f:
        records=list(csv.DictReader(f))
    seen={}; invalid=[]; duplicates=0
    for r in records:
        try:
            date=dt.date.fromisoformat(r['order_date'])
            q=int(r['quantity']); d=int(r['discount_pct'])
            price=int(Decimal(r['unit_price'])*100); cost=int(Decimal(r['unit_cost'])*100)
            if not (dt.date(2026,1,1)<=date<=dt.date(2026,12,31) and q>0 and 0<=d<=100 and price>=0 and cost>=0 and r['status'] in {'completed','returned'} and r['order_id']):
                raise ValueError('invalid order')
            row=(r['order_id'],str(date),r['region'],r['channel'],r['category'],r['product'],q,price,cost,d,r['status'])
            if r['order_id'] in seen:
                if seen[r['order_id']]!=row:raise ValueError('conflicting duplicate')
                duplicates+=1;continue
            seen[r['order_id']]=row
        except (ValueError,AssertionError,ArithmeticError,KeyError):
            invalid.append(r['order_id'])
    db=output/'sales.sqlite'
    if db.exists():db.unlink()
    con=sqlite3.connect(db); con.row_factory=sqlite3.Row
    con.executescript((ROOT/'sql'/'analysis.sql').read_text())
    con.executemany('INSERT INTO sales_clean VALUES (?,?,?,?,?,?,?,?,?,?,?)',seen.values())
    con.commit()
    views={}
    for v in ['monthly_performance','category_performance','regional_performance','channel_performance']:
        views[v]=[dict(r) for r in con.execute('SELECT * FROM '+v)]
        with (output/(v+'.csv')).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=views[v][0]);w.writeheader();w.writerows(views[v])
    k=dict(con.execute('SELECT COUNT(*) AS completed_orders,SUM(net_revenue_cents) AS revenue_cents,SUM(net_revenue_cents-cost_cents) AS gross_profit_cents FROM order_metrics').fetchone())
    k.update(source_rows=len(records),unique_valid_orders=len(seen),duplicates_removed=duplicates,invalid_rows=len(invalid),rejected_ids=sorted(invalid),returned_orders=len(seen)-k['completed_orders'])
    k['gross_margin_pct']=round(100*k['gross_profit_cents']/k['revenue_cents'],2)
    k['avg_order_value_eur']=round(k['revenue_cents']/100/k['completed_orders'],2)
    k['return_rate_pct']=round(100*k['returned_orders']/len(seen),2)
    for view in views.values():assert sum(x['revenue_cents'] for x in view)==k['revenue_cents']
    (output/'kpis.json').write_text(json.dumps(k,indent=2))
    con.close()
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.style.use('seaborn-v0_8-whitegrid')
    fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    mo=views['monthly_performance']; cat=views['category_performance']
    ax[0].plot([m['month'][5:] for m in mo],[m['revenue_cents']/100 for m in mo],color='#147d7a',marker='o',label='Net sales')
    ax[0].plot([m['month'][5:] for m in mo],[m['gross_profit_cents']/100 for m in mo],color='#e59442',marker='.',label='Gross profit')
    ax[0].set(title='Monthly performance · 2026',xlabel='Month',ylabel='EUR'); ax[0].legend()
    ax[1].barh([c['category'] for c in cat][::-1],[c['revenue_cents']/100 for c in cat][::-1],color='#147d7a');ax[1].set(title='Net sales by category',xlabel='EUR')
    fig.suptitle('Retail sales analytics | Synthetic demonstration dataset',fontsize=12,fontweight='bold')
    fig.savefig(output/'dashboard.png',dpi=180);plt.close(fig)
    money=lambda c:f'€{c/100:,.2f}'
    cards=[('Net revenue',money(k['revenue_cents'])),('Gross profit',money(k['gross_profit_cents'])),('Margin',f"{k['gross_margin_pct']}%"),('Completed orders',f"{k['completed_orders']:,}"),('Average order',f"€{k['avg_order_value_eur']:,.2f}"),('Return rate',f"{k['return_rate_pct']}%")]
    card_html=''.join(f'<div class="tile"><span>{n}</span><strong>{v}</strong></div>' for n,v in cards)
    tables=''
    for v,rows in views.items():
        fields=list(rows[0]);thead=''.join(f'<th>{html.escape(x.replace("_cents"," (EUR)").replace("_"," ").title())}</th>' for x in fields)
        body=''.join('<tr>'+''.join(f'<td>{html.escape(money(r[x]) if x.endswith("_cents") else str(r[x]))}</td>' for x in fields)+'</tr>' for r in rows)
        tables+=f'<section><h2>{v.replace("_"," ").title()}</h2><table><thead><tr>{thead}</tr></thead><tbody>{body}</tbody></table></section>'
    page=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Retail analytics portfolio</title><style>body{{margin:0;background:#f4f6f7;color:#152f3c;font:16px system-ui}}main{{max-width:1100px;margin:auto;padding:36px 20px}}h1{{font-size:clamp(28px,5vw,44px);margin:0}}p{{color:#475d65}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:24px 0}}.tile,section{{background:#fff;border:1px solid #dfe7e7;border-radius:12px;padding:20px}}.tile span{{display:block;color:#546a70}}strong{{display:block;font-size:26px;margin-top:8px;color:#0b706e}}img{{width:100%;height:auto}}.tables{{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:18px}}section{{overflow-x:auto}}h2{{font-size:19px}}table{{border-collapse:collapse;width:100%;font-size:14px}}td,th{{text-align:left;padding:9px 5px;border-bottom:1px solid #e7eeee}}@media(max-width:450px){{.tables{{grid-template-columns:1fr}}}}</style><main><h1>Retail Sales Performance</h1><p>2026 · Simulated retail orders · Portfolio demonstration, not real commercial results</p><div class="cards">{card_html}</div><section><img src="dashboard.png" alt="Monthly revenue and profit trends and category sales"></section><h2>Data quality</h2><p>{k['source_rows']} source records → {k['unique_valid_orders']} valid unique orders; {k['duplicates_removed']} duplicates removed and {k['invalid_rows']} invalid records rejected. Returned orders excluded from recognized sales.</p><div class="tables">{tables}</div></main></html>"""
    (output/'dashboard.html').write_text(page,encoding='utf-8')
    return k,views
if __name__=='__main__':
    k,v=run();print(json.dumps(k,indent=2));print('PASS: all aggregate views reconcile to revenue.')
