import csv,requests,re,datetime,time
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlsplit
guide=Path('../Svod-Architecture.md').read_text(encoding='utf8')
src=re.findall(r'^\*\*(S\d\d)  \[([^]]+)\]\(([^)]+)\)  /  (\w+)\.\*\* (.*)$',guide,re.M)
assert len(src)==48,len(src)
with Path('records/sources-48.csv').open('x',encoding='utf8',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['source','name','locator','route','checked_utc','status','title_or_type','guide_note'])
 for code,name,url,route,note in src:
  stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
  info=''
  if 'github.com' in url:status='repository review separately'
  else:
   try:
    with requests.get(url,stream=True,timeout=8,allow_redirects=False) as r:
     status=str(r.status_code)
     info=r.headers.get('Content-Type','')
     if r.is_redirect:info='redirect '+r.headers.get('Location','')[:150].split('?')[0]
     elif r.ok and 'html' in info:
      b=next(r.iter_content(65536),b'')
      t=BeautifulSoup(b,'html.parser').title
      if t:info=' '.join(t.get_text().split())[:180]
   except requests.exceptions.SSLError:status='TLS failed'
   except requests.exceptions.RequestException as e:status=type(e).__name__
   time.sleep(.6)
  w.writerow([code,name,url,route,stamp,status,info,note])
  f.flush()
  print(code,status,flush=True)

