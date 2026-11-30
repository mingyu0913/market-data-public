import json, urllib.request, urllib.parse, time, datetime, pathlib, gzip
end=int(time.time())//60*60*1000
errors=[]
success=[]
for symbol in ('BTCUSDT','ETHUSDT','SOLUSDT'):
    try:
        url='https://data-api.binance.vision/api/v3/klines?'+urllib.parse.urlencode(dict(symbol=symbol,interval='1m',limit=180,endTime=end-1))
        with urllib.request.urlopen(url,timeout=10) as r: rows=json.load(r)
        if not isinstance(rows,list) or not rows: raise ValueError('empty response')
        groups={}
        for row in rows:
            if row[6]>=end: continue
            day=datetime.datetime.fromtimestamp(row[0]/1000,datetime.timezone.utc).strftime('%Y-%m-%d')
            groups.setdefault(day,[]).append(row)
        for day,items in groups.items():
            p=pathlib.Path('data')/day/f'{symbol}_spot.json.gz'
            p.parent.mkdir(parents=True,exist_ok=True)
            old=json.loads(gzip.decompress(p.read_bytes())) if p.exists() else []
            merged={x[0]:x for x in old+items}
            p.write_bytes(gzip.compress(json.dumps([merged[k] for k in sorted(merged)],separators=(',',':')).encode(),mtime=0))
        success.append(symbol)
    except Exception as e: errors.append(dict(symbol=symbol,error=str(e)))
pathlib.Path('latest_status.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),success=success,errors=errors),indent=2))
