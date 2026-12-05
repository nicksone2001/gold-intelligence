import csv, io, json, math, datetime, urllib.request, pathlib
SERIES = [('real_rate','US 10-year real yield (%)','DFII10'),('inflation','US CPI index','CPIAUCSL'),('dollar','Broad US dollar index','DTWEXBGS'),('usdinr','INR per USD','DEXINUS')]
def collect():
    result=[]
    for key,name,code in SERIES:
        url='https://fred.stlouisfed.org/graph/fredgraph.csv?id='+code
        with urllib.request.urlopen(url,timeout=60) as r:
            rows=csv.reader(io.StringIO(r.read().decode('utf-8')))
            next(rows)
            values={}
            for date,raw in rows:
                try:
                    datetime.date.fromisoformat(date)
                    value=float(raw)
                    if math.isfinite(value): values[date]=value
                except ValueError: continue
            if not values: raise ValueError('Empty series: '+code)
            result.append(dict(id=key,name=name,source=url,values=[dict(date=d,value=v) for d,v in sorted(values.items())]))
    return dict(updated=datetime.datetime.now(datetime.timezone.utc).isoformat(),series=result)
if __name__=='__main__':
    data=collect()
    path=pathlib.Path('data/market.json')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data),encoding='utf-8')
