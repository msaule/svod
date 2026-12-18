from library_evidence import base,dest,read,sha,json
from datetime import datetime,timezone
from urllib.parse import urlsplit
import requests
u=read(dest/'data/ussr_foreign_flows/metadata/sources.csv')[0]['locator'].split('#')[0]
f=base/'reference/trade.pdf'
with requests.get(u,stream=True,timeout=90) as r:
 r.raise_for_status()
 assert r.url.startswith('https://') and urlsplit(r.url).hostname==urlsplit(u).hostname
 print(r.headers.get('Content-Length'),flush=True)
 with f.open('xb') as out:
  for data in r.iter_content(262144):
   if out.tell()==0:assert data.startswith(b'%PDF-')
   out.write(data)
 h=sha(f)
 rec=dict(sha256=h,bytes=f.stat().st_size,time=datetime.now(timezone.utc).isoformat(),url=u,final=r.url,scope='Later reference only')
 f.with_suffix('.pdf.receipt').write_text(json.dumps(rec,indent=2))
 print(rec)
