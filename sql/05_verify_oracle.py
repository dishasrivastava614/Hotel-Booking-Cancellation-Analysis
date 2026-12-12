"""Fresh-schema Oracle test of Disha's attributed reproduction, using local exports."""
import csv, datetime, json, os
from pathlib import Path
import oracledb
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'output'
TABLES=['dim_date','dim_hotel','dim_channel','dim_country','dim_deposit','dim_lead','fact_booking']
def statements(name):
    return [s.strip() for s in (ROOT/'sql'/name).read_text(encoding='utf-8').split(';') if s.strip()]
def cv(k,v):
    if v=='': return None
    if k.endswith('_id') or k in ['lead_time','total_nights','is_canceled','duplicate_flag']: return int(float(v))
    if k in ['arrival_date','booking_date']: return datetime.datetime.fromisoformat(v)
    if k=='adr': return float(v)
    return v
q=json.loads((OUT/'quality.json').read_text(encoding='utf-8'))
assert q['raw_rows']==119390
with oracledb.connect(user=os.environ['ORACLE_USER'],password=os.environ['ORACLE_PASSWORD'],dsn=os.environ['ORACLE_DSN']) as conn:
    with conn.cursor() as cur:
        for sql in statements('01_ddl.sql'): cur.execute(sql)
        counts={}
        for table in TABLES:
            with (OUT/(table+'.csv')).open(newline='',encoding='utf-8-sig') as f:
                reader=csv.DictReader(f); cols=reader.fieldnames
                sql='INSERT INTO '+table+' ('+','.join(cols)+') VALUES ('+','.join(':'+str(i+1) for i in range(len(cols)))+')'
                batch=[]; n=0
                for row in reader:
                    batch.append(tuple(cv(k,row[k]) for k in cols))
                    if len(batch)==1000: cur.executemany(sql,batch); n+=len(batch); batch.clear()
                if batch: cur.executemany(sql,batch); n+=len(batch)
                counts[table]=n; print('Loaded',table,n,flush=True)
        conn.commit()
        for sql in statements('03_views.sql'): cur.execute(sql)
        cur.execute('SELECT COUNT(*),SUM(is_canceled),ROUND(100*SUM(is_canceled)/COUNT(*),4) FROM fact_booking')
        n,c,rate=cur.fetchone()
        assert n==q['retained_rows'] and c==q['canceled'] and abs(float(rate)-q['cancellation_rate_pct'])<0.00011
        cur.execute('SELECT COUNT(*) FROM v_booking_detail'); assert cur.fetchone()[0]==n
        checks=[]
        for view,file,key in [('v_monthly_cancellation','by_month.csv','arrival_month'),('v_channel_cancellation','by_channel.csv','distribution_channel'),('v_lead_cancellation','by_lead_time.csv','lead_band')]:
            with (OUT/file).open(newline='',encoding='utf-8-sig') as f: expected={r[key]:r for r in csv.DictReader(f)}
            cur.execute(f'SELECT {key},bookings,canceled,cancellation_rate_pct FROM {view}')
            actual={str(r[0]):r[1:] for r in cur}
            assert set(actual)==set(expected)
            for label,(a,b,r) in actual.items():
                e=expected[label]; assert a==int(e['bookings']) and b==int(e['canceled']) and abs(float(r)-float(e['cancellation_rate_pct']))<0.00011
            checks.append({'view':view,'groups':len(actual),'status':'PASS'}); print('PASS:',view,len(actual),flush=True)
        results=[]
        for i,sql in enumerate(statements('04_queries.sql'),1):
            cur.execute(sql); results.append({'query':i,'columns':[d[0].lower() for d in cur.description],'rows':cur.fetchall()})
        proof={'status':'PASS','oracle_version':conn.version,'table_counts':counts,'bookings':n,'canceled':c,'cancellation_rate_pct':float(rate),'checks':checks,'query_results':results}
        (ROOT/'oracle_verification.json').write_text(json.dumps(proof,indent=2,default=str),encoding='utf-8')
        print(f'PASS: Oracle {conn.version}, {n} bookings, {c} canceled, {rate}%')
