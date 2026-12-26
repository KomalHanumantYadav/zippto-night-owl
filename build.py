import os
from run import results as R, con
from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
T={q:d for q,(s,d) in R.items()}
weekly=con.execute("select strftime(date_trunc('week',created_ist),'%d %b') w, count(*) filter(period='night') n from orders where since_launch group by date_trunc('week',created_ist), w order by date_trunc('week',created_ist)").df()
def table(d): return '<table><tr>'+''.join(f'<th>{c}</th>' for c in d.columns)+'</tr>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in r)+'</tr>' for r in d.astype(object).values.tolist())+'</table>'
def bars(title,labels,vals,unit=''):
    m=max(abs(v) for v in vals)
    return f'<section><h2>{title}</h2>'+''.join(f'<div class="r"><span>{l}</span><i><b class="{"neg" if v<0 else ""}" style="width:{abs(v)/m*100:.1f}%"></b></i><em>{v:,.2f}{unit}</em></div>' for l,v in zip(labels,vals))+'</section>'
def col(q,c): return T[q][c].tolist()
kpi=[('Delivered orders',f"{T['Q1'].iloc[0,0]:,}"),('Night share',f"{T['Q3'].iloc[0,0]}%"),('Night margin/order',f"₹{col('Q6','cm_per_order')[1]}"),('Night repeat',f"{T['Q8'].repeat_pct[0]}%"),('Free-delivery order lift',f"+{T['Q12'].lift_pct[1]}%")]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Zippto Night Owl Dashboard</title>
<style>:root{--bg:#f6f7fb;--c:#fff;--t:#15192b;--a:#2457e6;--n:#d64545}@media(prefers-color-scheme:dark){:root{--bg:#0f1220;--c:#1a1f33;--t:#eef0f8}}
body{font:15px system-ui,sans-serif;background:var(--bg);color:var(--t);max-width:960px;margin:auto;padding:16px}.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px;margin-top:12px}
section,.k{background:var(--c);border-radius:10px;padding:14px}h2{font-size:15px;margin:0 0 8px}.ks{display:flex;flex-wrap:wrap;gap:12px}.k{flex:1}.k strong{display:block;font-size:24px}
.r{display:grid;grid-template-columns:90px 1fr 105px;gap:8px;margin:6px 0}i{display:block}b{display:block;height:16px;background:var(--a)}b.neg{background:var(--n)}em{text-align:right;font-style:normal}</style>
<h1>Zippto Night Owl</h1><p>Cleaned delivered orders. Since launch = 28 Sep to 22 Nov 2026. Night = 00:00–04:00 IST.</p><div class="ks">'''
html+=''.join(f'<div class="k">{a}<strong>{b}</strong></div>' for a,b in kpi)+'</div><div class="g">'
html+=bars('Net GMV by city (₹)',col('Q2','city'),col('Q2','net_gmv'))
html+=bars('Contribution per night order by city (₹)',col('Q7','city'),col('Q7','cm_per_night_order'))
html+=bars('Contribution per order (₹)',col('Q6','period'),col('Q6','cm_per_order'))
html+=bars('Average order value (₹)',col('Q4','period'),col('Q4','aov'))
html+=bars('On-time delivery',col('Q5','period'),col('Q5','on_time_pct'),'%')
html+=bars('Refund rate',col('Q9','period'),col('Q9','refund_rate_pct'),'%')
html+=bars('Night orders per week',weekly.w.tolist(),weekly.n.tolist())
html+=bars('Night orders per assigned user',col('Q12','grp'),col('Q12','per_user'))+'</div>'
os.makedirs('out',exist_ok=True); open('out/dashboard.html','w').write(html)
# answer table
md='# Answer table\n'
for q,(s,d) in R.items(): md+=f"\n## {q}\n\n```sql\n{s}\n```\n\n```\n{d.to_string(index=False)}\n```\n"
open('out/answers.md','w').write(md)
S=getSampleStyleSheet(); st=[]
P=lambda t,s='BodyText': st.append(Paragraph(t,S[s]))
def tb(d):
    st.append(Table([list(d.columns)]+d.astype(str).values.tolist(),style=[('GRID',(0,0),(-1,-1),.5,colors.grey),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')])); st.append(Spacer(1,8))
P('CFO memo','Title')
P('To: CFO, Zippto. Subject: Night delivery, decision needed.')
P('<b>Decision:</b> pause night delivery in Hyderabad and Gurugram as a trial, keep Bengaluru and Mumbai, and end blanket free delivery at night.')
P('<b>Why:</b> night lost about Rs 6.3 lakh in the 8 weeks since launch (Rs 21.52 per order after store cost). Hyderabad and Gurugram account for about Rs 5.3 lakh, or 84%, of that loss.')
P('<b>Free delivery:</b> it raised night orders per user by 14.85% but cut contribution per user before store cost by 31%.')
P('<b>Risk:</b> the saving assumes store and rider costs stop when a city pauses. Some customers may also order less during the day; this has not been measured.')
P('<b>Review:</b> after 4 weeks, check night margin in Bengaluru and Mumbai and day orders in the paused cities.')
st.append(PageBreak())
P('Zippto Night Owl: should night delivery continue?','Title')
P('Summary','Heading2')
P('Recommendation: keep night delivery only where it can reach break-even, and stop giving free delivery to everyone. Night loses Rs 21.52 per order after store cost, while day earns Rs 97.17.')
P('Why night loses money','Heading2')
P('Before store cost a night order earns about Rs 49. Each night store costs Rs 2,300 per night, so it needs about 47 orders per store-night to break even. The average is about 33. Night also has a lower order value (Rs 475 vs 575), higher rider cost (Rs 58) and a higher refund rate (2.72% vs 1.81%). On-time delivery is better at night (80.31% vs 66.58%).')
P('By city','Heading2'); tb(T['Q7'])
P('Bengaluru (about 45 orders per store-night) and Mumbai (40) are near break-even. Hyderabad and Gurugram (about 23) are far below it.')
P('Free-delivery experiment','Heading2'); tb(T['Q12'])
P('Orders rose 14.85%, but contribution per night order fell from Rs 61.99 to Rs 37.26. Per assigned user, contribution before store cost fell from Rs 40.30 to Rs 27.82 (-31%). These figures cover night orders only.')
P('Actions','Heading2')
for a in ['End blanket free delivery; test a minimum basket value for free delivery instead.','Cut or merge night stores in Hyderabad and Gurugram, and measure how many orders move to the remaining stores.','Grow night order value through bundles, and investigate the causes of night refunds.']: P('• '+a)
P('Method and limits','Heading2')
P('3,702 duplicate rows removed (one row kept per order_id), test orders excluded, city spellings standardised, 102,224 UTC rows converted to IST. Refunds are linked to the original order. Margin follows cost_sheet.json (22% of GMV minus discount, plus delivery fee) and does not deduct refunds; deducting full refunds would lower night margin to about Rs -34 and day to about Rs 87. Store cost covers 16 night stores for 56 nights. The 85.72% repeat rate covers eight weeks and includes experiment users.')
P('All 12 answers','Heading2')
for q,d in T.items(): P(q,'Heading4'); tb(d)
SimpleDocTemplate('out/report.pdf').build(st)
