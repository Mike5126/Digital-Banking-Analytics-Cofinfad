"""Render the GitHub preview and the offline report from committed aggregates."""
from pathlib import Path
import base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd

root=Path(__file__).resolve().parents[1]
reports=root/'reports'
def q(n):
    return pd.read_csv(reports/f'sql_results/{n:02}.csv')

v=pd.read_csv(reports/'validation.csv')
navy,teal,amber,muted='#102d44','#007d71','#ba5916','#536c83'
plt.rcParams.update({'text.color':navy,'font.size':11,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
fig,ax=plt.subplots(figsize=(12,5.6))
fig.subplots_adjust(left=.075,right=.724,bottom=.18,top=.74)
fig.text(.05,.91,'COFINFAD    /    RETENTION STUDY                                           APR – NOV   2023',color=teal,weight='bold')
fig.text(.05,.802,'Frequent customers return less often after a longer gap',fontsize=21,weight='bold')
for key,label,color in [('Frequent peers','Frequent · short gap',teal),('Flagged','Frequent · long gap',amber),('Others','All other customers',muted)]:
    a=v[v.group==key]
    ax.plot(range(len(a)),a.rate,marker='o',lw=2.8,color=color)
    ax.text(7.24,a.rate.iloc[-1],f'{a.rate.iloc[-1]:.2%}   {label}',color=color,weight='bold',va='center')
ax.set(xlim=(-.1,7.1),ylim=(.75,1),yticks=[.75,.8,.85,.9,.95,1])
ax.set_xticks(range(8),a.month)
ax.yaxis.set_major_formatter(PercentFormatter(1,0))
ax.grid(axis='y',color='#dee8ec')
ax.tick_params(length=0,pad=9,colors=muted)
fig.text(.05,.045,'Share active in the month shown. The short-gap group is a subset of all other customers.',color=muted)
file=root/'assets/return-rates.png'
fig.savefig(file,dpi=140)
image=base64.b64encode(file.read_bytes()).decode()
def table(df):
    return df.to_html(index=False,border=0,float_format=lambda x:f'{x:,.2f}')
months=q(11)
months.columns=['Month','Transactions','Active IDs','Gross COP','Mean COP']
months['Gross COP']=months['Gross COP'].map('{:,}'.format)
products=q(26)
products.penetration=products.penetration.map('{:.2%}'.format)
ret=q(31)
ret.retention=ret.retention.map('{:.2%}'.format)
nov=v[v.month=='Nov'].iloc[:,:5].copy()
nov.rate=nov.rate.map('{:.2%}'.format)
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>COFINFAD | Customer return study</title><style>
body{font:16px/1.55 system-ui;background:#eef4f6;color:#102d44;margin:4vw auto;max-width:1050px;padding:0 14px}
header,section,details{padding:22px 30px;border-radius:14px;background:white;margin:14px 0;overflow:auto}header{background:#102d44;color:white}
h1{line-height:1.15;margin:14px 0;font-size:clamp(26px,4vw,44px)}small{color:#85e1cd;letter-spacing:2px}img{width:100%}
summary{cursor:pointer;font-size:19px;color:#007d71;font-weight:bold}table{width:100%;border-collapse:collapse;margin:18px 0;text-align:right}
td,th{padding:8px;border-bottom:1px solid #dce7ea}td:first-child,th:first-child{text-align:left}tr:nth-child(even){background:#f2f7f8}p{max-width:82ch}
</style><header><small>COLOMBIA / DIGITAL BANKING / 2023</small><h1>Who should receive a reminder?</h1>
48,723 customers &nbsp; · &nbsp; 3,159,157 transactions &nbsp; · &nbsp; COP 12.54 trillion in gross activity</header>"""
html+=f'<section><img alt="Monthly return rates for frequent customers by gap length and for all other customers" src="data:image/png;base64,{image}"><h2>Test a reminder before paying for incentives</h2><p>In November, 285 of 2,990 flagged customers did not transact. Most returned without any intervention documented in this dataset. Test a low-cost reminder with a randomized holdout and track incremental returns and opt-outs.</p>'+table(nov)+'Flagged = more than 19 prior transactions and over 15 days since the last one. Frequent peers are included in Others.</section>'
for title,frame,desc in [('Monthly activity',months,'January and December are partial. Gross value includes deposits and withdrawals.'),('Monthly retention',ret,'mo = base month. Count IDs active in both months, divided by active IDs in the base month.'),('Product adoption',products,'Each person can hold several products. The denominator is 48,723 customers.'),('Year-end RFM',pd.read_csv(reports/'segments.csv'),'December 30 reference date. No January 2024 outcome is available.'),('Service experience',q(45),'Small groups have noisy averages. These comparisons do not establish causality.')]:
    html+=f'<details><summary>{title}</summary><p>{desc}</p>{table(frame)}</details>'
html+='<footer>Source · COFINFAD v1 · DOI 10.17632/mhb4zn3258.1 · CC BY 4.0 · Analysis of an anonymized 2023 sample.</footer></html>'
(reports/'dashboard.html').write_text(html,encoding='utf-8')
