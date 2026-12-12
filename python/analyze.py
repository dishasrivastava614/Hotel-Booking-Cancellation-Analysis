"""Hotel booking project: reproducible cleaning, metrics, star schema and browser dashboard."""
import argparse, calendar, json, sqlite3, urllib.request
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
URL='https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-02-11/hotels.csv'
p=argparse.ArgumentParser(); p.add_argument('--sample',action='store_true'); p.add_argument('--input',type=Path); a=p.parse_args()
source=a.input or ROOT/'data'/('test_fixture.csv' if a.sample else 'hotels.csv')
if not source.exists() and not a.sample and not a.input:
    print('Downloading original public dataset...'); urllib.request.urlretrieve(URL,source)
out=ROOT/('sample_output' if a.sample else 'output'); out.mkdir(exist_ok=True)
raw=pd.read_csv(source); required=['hotel','is_canceled','lead_time','arrival_date_year','arrival_date_month','arrival_date_day_of_month','stays_in_weekend_nights','stays_in_week_nights','country','distribution_channel','deposit_type','adr']
assert set(required)<=set(raw.columns), 'Unexpected input schema'
d=raw.copy(); d['source_row']=range(1,len(d)+1); d['duplicate_flag']=raw.duplicated(keep='first').astype(int)
d['missing_country']=d.country.isna()|d.country.astype(str).str.strip().isin(['','NULL','nan'])
d['country']=d.country.mask(d.missing_country,'Unknown')
for c in ['is_canceled','lead_time','stays_in_weekend_nights','stays_in_week_nights','adr']:
    d[c]=pd.to_numeric(d[c],errors='coerce')
months={m:i for i,m in enumerate(calendar.month_name) if m}; d['arrival_date']=pd.to_datetime(dict(year=d.arrival_date_year,month=d.arrival_date_month.map(months),day=d.arrival_date_day_of_month),errors='coerce')
d['total_nights']=d.stays_in_weekend_nights+d.stays_in_week_nights
zero=d.total_nights.eq(0); invalid=(~d.is_canceled.isin([0,1])|d.lead_time.isna()|d.lead_time.lt(0)|d.arrival_date.isna()|d.stays_in_weekend_nights.isna()|d.stays_in_week_nights.isna()|d.stays_in_weekend_nights.lt(0)|d.stays_in_week_nights.lt(0))
quality={'dataset': 'SYNTHETIC TEST FIXTURE - NOT REAL RESULTS' if a.sample else str(source.name),'raw_rows':len(raw),'missing_country_rows':int(d.missing_country.sum()),'zero_night_rows':int(zero.sum()),'exact_duplicate_candidates':int(d.duplicate_flag.sum()),'invalid_key_rows':int(invalid.sum()),'excluded_rows':int((zero|invalid).sum()),'retained_rows':int((~(zero|invalid)).sum())}
d.loc[zero|invalid].to_csv(out/'excluded_rows.csv',index=False); d=d.loc[~(zero|invalid)].copy(); d['is_canceled']=d.is_canceled.astype(int); d['lead_time']=d.lead_time.astype(int)
d['arrival_month']=d.arrival_date.dt.strftime('%Y-%m'); d['booking_date']=(d.arrival_date-pd.to_timedelta(d.lead_time,unit='D')).dt.strftime('%Y-%m-%d'); d['lead_band']=pd.cut(d.lead_time,[-1,7,30,90,float('inf')],labels=['0-7','8-30','31-90','91+']).astype('string'); d['arrival_date']=d.arrival_date.dt.strftime('%Y-%m-%d')
for c in ['hotel','distribution_channel','deposit_type']: d[c]=d[c].fillna('Unknown').astype(str)
cols=['source_row','hotel','arrival_date','arrival_month','booking_date','distribution_channel','country','deposit_type','lead_time','lead_band','total_nights','is_canceled','adr','duplicate_flag']; clean=d[cols].rename(columns={'source_row':'booking_id'}); clean.to_csv(out/'clean_bookings.csv',index=False)
# Star model, deterministic integer keys and one row per retained booking.
fact=clean[['booking_id','booking_date','lead_time','total_nights','is_canceled','adr','duplicate_flag']].copy()
for name,fields in [('date',['arrival_date','arrival_month']),('hotel',['hotel']),('channel',['distribution_channel']),('country',['country']),('deposit',['deposit_type']),('lead',['lead_band'])]:
    key=name+'_id'; dim=clean[fields].drop_duplicates().sort_values(fields).reset_index(drop=True); dim.insert(0,key,range(1,len(dim)+1)); dim.to_csv(out/f'dim_{name}.csv',index=False); fact[key]=clean[fields].merge(dim,on=fields,how='left',validate='many_to_one')[key].to_numpy()
fact.to_csv(out/'fact_booking.csv',index=False)
def grouped(frame,cols):
    g=frame.groupby(cols,dropna=False,observed=True).is_canceled.agg(bookings='size',canceled='sum').reset_index(); g['cancellation_rate_pct']=(100*g.canceled/g.bookings).round(4); return g
con=sqlite3.connect(':memory:'); clean.to_sql('bookings',con,index=False)
for name,col in [('month','arrival_month'),('channel','distribution_channel'),('lead_time','lead_band'),('hotel','hotel')]:
    g=grouped(clean,[col]).sort_values(col).reset_index(drop=True); g.to_csv(out/f'by_{name}.csv',index=False)
    sql=pd.read_sql_query(f'SELECT {col}, COUNT(*) bookings, SUM(is_canceled) canceled, 100.0*SUM(is_canceled)/COUNT(*) cancellation_rate_pct FROM bookings GROUP BY {col} ORDER BY {col}',con); sql['cancellation_rate_pct']=sql.cancellation_rate_pct.round(4); pd.testing.assert_frame_equal(g,sql,check_dtype=False)
profile=grouped(clean,['hotel','distribution_channel','lead_band','deposit_type']); profile=profile[profile.bookings>=30].sort_values(['cancellation_rate_pct','bookings'],ascending=False); profile.to_csv(out/'risk_profiles.csv',index=False)
quality['canceled']=int(clean.is_canceled.sum()); quality['cancellation_rate_pct']=round(100*clean.is_canceled.mean(),4) if len(clean) else None; quality['deduplicated_sensitivity_rate_pct']=round(100*clean.loc[clean.duplicate_flag.eq(0),'is_canceled'].mean(),4); quality['crosscheck']='Python vs SQLite aggregation: PASS (Oracle not executed)'; (out/'quality.json').write_text(json.dumps(quality,indent=2))
# Preaggregated joint counts preserve all slicer combinations without exposing all raw records.
summary=grouped(clean,['arrival_month','hotel','distribution_channel','lead_band']); payload=summary.to_dict('records'); tpl=(ROOT/'powerbi'/'dashboard_template.html').read_text(); (out/'dashboard.html').write_text(tpl.replace('__DATA__',json.dumps(payload).replace('</','<\\/')).replace('__LABEL__','SYNTHETIC TEST DATA' if a.sample else 'Hotel Booking Demand dataset'))
lines=['# Analysis results',f"Source: {quality['dataset']}",f"Retained bookings: {len(clean):,}; canceled: {quality['canceled']:,}; cancellation rate: {quality['cancellation_rate_pct']}%.",f"Exact-duplicate candidates retained; sensitivity excluding candidates: {quality['deduplicated_sensitivity_rate_pct']}%."]
for name,col in [('month','arrival_month'),('channel','distribution_channel'),('lead_time','lead_band')]:
    g=grouped(clean,[col]); g=g[g.bookings>=30].sort_values('cancellation_rate_pct',ascending=False)
    if not g.empty: r=g.iloc[0]; lines.append(f"Highest observed {name} rate (minimum 30 bookings): {r[col]}, {r.cancellation_rate_pct:.2f}% ({r.canceled}/{r.bookings}).")
if not profile.empty:
    r=profile.iloc[0]; lines.append(f"Highest supported risk profile: {r.hotel}, {r.distribution_channel}, lead {r.lead_band} days, {r.deposit_type}: {r.cancellation_rate_pct:.2f}% ({r.canceled}/{r.bookings}). This is descriptive, not causal or a validated prediction.")
else: lines.append('No high-risk group meets the minimum 30-booking threshold.')
lines.append('Recommendations: test reminders for higher-risk lead bands; review channel-specific deposit rules; track arrival-month cohorts and avoid treating cancellation as occupancy.')
(out/'insights.md').write_text('\n\n'.join(lines),encoding='utf-8'); print(json.dumps(quality,indent=2)); print('Results:',out)
