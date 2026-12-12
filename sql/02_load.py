"""Load generated CSVs into an empty Oracle schema after running 01_ddl.sql."""
import csv, os, getpass, datetime
from pathlib import Path
import oracledb
root=Path(__file__).resolve().parents[1]/'output'
with oracledb.connect(user=input('Oracle username: '),password=getpass.getpass(),dsn=input('Oracle DSN (host:port/service): ')) as conn:
    with conn.cursor() as cur:
        for t in ['dim_date','dim_hotel','dim_channel','dim_country','dim_deposit','dim_lead','fact_booking']:
            with (root/f'{t}.csv').open(newline='',encoding='utf-8') as f:
                r=csv.DictReader(f); cols=r.fieldnames; sql=f"INSERT INTO {t} ({','.join(cols)}) VALUES ({','.join(':'+str(i+1) for i in range(len(cols)))})"
                def cv(k,v):
                    if v=='': return None
                    if k.endswith('_id') or k in ['lead_time','total_nights','is_canceled','duplicate_flag']: return int(float(v))
                    if k in ['arrival_date','booking_date']: return datetime.date.fromisoformat(v)
                    if k=='adr': return float(v)
                    return v
                batch=[]
                for row in r:
                    batch.append(tuple(cv(k,row[k]) for k in cols))
                    if len(batch)==1000: cur.executemany(sql,batch); batch=[]
                if batch: cur.executemany(sql,batch)
                print('Loaded',t)
        conn.commit()
