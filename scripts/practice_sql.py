"""Run the same 45 SELECTs locally on an isolated SQLite copy of the star tables."""
from pathlib import Path
import sqlite3, tempfile, re
import pandas as pd
root=Path(__file__).resolve().parents[1]
out=root/'reports/sql_results'
out.mkdir(exist_ok=True)
queries=re.split(r'(?m)^-- Q', (root/'sql/03_business.sql').read_text(encoding='utf-8-sig'))[1:]
assert len(queries)==45
with tempfile.TemporaryDirectory() as tmp:
    db=sqlite3.connect(str(Path(tmp)/'demo.db'))
    try:
        for path in sorted((root/'data/processed/star').glob('*.csv')):
            for chunk in pd.read_csv(path,dtype={'customer_id':'string'},chunksize=100000):
                chunk.to_sql(path.stem,db,if_exists='append',index=False)
        db.execute('CREATE INDEX tx_customer ON FactTransaction(customer_id)')
        db.execute('CREATE UNIQUE INDEX calendar ON DimDate(date)')
        db.execute('CREATE INDEX holders ON FactHolding(customer_id,product)')
        for q in queries:
            title,sql=q.split('\n',1)
            result=pd.read_sql_query(sql.strip(),db)
            result.to_csv(out/(title[:2]+'.csv'),index=False,encoding='utf-8-sig')
            print(title[:2],len(result),flush=True)
            if title.startswith('01'): assert tuple(result.iloc[0])==(3159157,48723,12544849568700)
    finally:
        db.close()
