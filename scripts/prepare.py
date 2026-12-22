from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw'
STAR = ROOT / 'data/processed/star'
REPORTS = ROOT / 'reports'
STAR.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(exist_ok=True)
ID = 'customer_id'
products = ['savings_account','credit_card','personal_loan','investment_account','insurance_product']

customers = pd.read_csv(RAW/'customer_data.csv', dtype={ID:'string'})
tx = pd.read_csv(RAW/'transactions_data.csv', dtype={ID:'string'}, parse_dates=['date'])
assert customers.shape == (48723,54) and tx.shape == (3159157,4)
assert customers[ID].notna().all() and customers[ID].is_unique
assert tx.notna().all().all() and tx[ID].isin(customers[ID]).all()
assert tx.date.between('2023-01-04','2023-12-29').all() and tx.amount.gt(0).all()
assert tx.amount.sum() == 12544849568700
tx['repeat_after_first'] = tx.duplicated().astype(int)
tx['source_row'] = range(1,len(tx)+1)
assert tx.repeat_after_first.sum() == 102

def summarize(frame):
    return frame.groupby(ID).agg(F=('amount','size'), M=('amount','sum'), last=('date','max'), first=('date','min'))

annual = summarize(tx)
source = customers.set_index(ID).loc[annual.index]
assert len(annual) == len(customers)
assert source.tx_count.eq(annual.F).all() and source.total_tx_volume.eq(annual.M).all()
assert pd.to_datetime(source.last_tx).eq(annual['last']).all()
assert pd.to_datetime(source.first_tx).eq(annual['first']).all()
assert source.total_transaction_volume.eq(annual.M).sum() == 1
assert customers.credit_utilization_ratio.isna().eq(~customers.credit_card).all()

# Star tables. Keep each holding separate from transaction activity.
customers['age_group'] = pd.cut(customers.age,[0,29,39,49,59,float('inf')],labels=['Under 30','30-39','40-49','50-59','60+'])
customers['products_owned'] = customers[products].sum(axis=1)
customers['recency_days'] = (pd.Timestamp('2023-12-30') - pd.to_datetime(customers.last_tx)).dt.days
customers['activity_group'] = pd.cut(customers.recency_days,[-1,7,30,60,float('inf')],labels=['Active within 7 days','8-30 days','31-60 days','Over 60 days'])
holdings = customers.melt(id_vars=ID,value_vars=products,var_name='product',value_name='owned')
holdings = holdings.loc[holdings.owned,[ID,'product']]
assert len(holdings)==115394 and not holdings.duplicated().any()
calendar = pd.DataFrame({'date':pd.date_range('2023-01-01','2023-12-31')})
calendar['year_month'] = calendar.date.dt.strftime('%Y-%m')
calendar['month'] = calendar.date.dt.month
calendar['weekday_iso'] = calendar.date.dt.day_of_week+1
attrs = ['age_group','age','gender','location','income_bracket','occupation','education_level','marital_status','household_size','acquisition_channel']
snapshot = customers.drop(columns=attrs+products)
for k in snapshot.select_dtypes('bool'):
    snapshot[k] = snapshot[k].astype(int)
tables = dict(DimCustomer=customers[[ID]+attrs], DimDate=calendar,
              DimTransactionType=tx[['type']].drop_duplicates(), DimProduct=pd.DataFrame({'product':products}),
              FactHolding=holdings, FactTransaction=tx, FactCustomerSnapshot=snapshot)
for name,table in tables.items():
    table.to_csv(STAR/f'{name}.csv',index=False,date_format='%Y-%m-%d')
    print(name,len(table),flush=True)

# Expanding history, recomputing thresholds before each evaluation month.
results = []
for cut in pd.date_range('2023-04-01','2023-11-01',freq='MS'):
    g = summarize(tx[tx.date < cut])
    days = (cut-g['last']).dt.days
    frequent = g.F > g.F.quantile(.6)
    gap = days > days.quantile(.6)
    flagged = frequent & gap
    future = tx.loc[tx.date.ge(cut) & tx.date.lt(cut+pd.offsets.MonthBegin()),ID]
    observed = pd.Series(g.index.isin(future),index=g.index)
    for label,mask in [('Flagged',flagged),('Others',~flagged),('Frequent peers',frequent & ~gap)]:
        results.append([cut.strftime('%b'),label,int(mask.sum()),int(observed[mask].sum()),
                        observed[mask].mean(),g.F.quantile(.6),days.quantile(.6)])
tests = pd.DataFrame(results,columns=['month','group','eligible','returned','rate','f_cut','r_cut'])
tests.to_csv(REPORTS/'validation.csv',index=False)
print(tests.to_string(index=False),flush=True)

annual['R'] = (pd.Timestamp('2023-12-30')-annual['last']).dt.days
for col in 'RFM':
    score = 1+sum((annual[col]>q).astype(int) for q in annual[col].quantile([.2,.4,.6,.8]))
    annual[col+'_score'] = 6-score if col=='R' else score
annual['segment']='Other'
annual.loc[annual.M_score>=4,'segment']='High volume'
annual.loc[(annual.F_score>=4)&(annual.R_score>=4),'segment']='Recent and frequent'
annual.loc[(annual.F_score>=4)&(annual.R_score<=2),'segment']='Frequent with a gap'
annual.groupby('segment').agg(customers=('F','size'),median_days=('R','median'),median_tx=('F','median'),volume=('M','sum')).to_csv(REPORTS/'segments.csv')
