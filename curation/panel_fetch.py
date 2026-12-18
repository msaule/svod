"""Acquire fixed input documents without executing source content."""
from pathlib import Path
import hashlib,json,requests,datetime as dt
from urllib.parse import urlsplit
root=Path('../svod-private/panel')
raw=root/'inputs'
urls={'regions.rar':'https://tochnostdatasets.fra1.digitaloceanspaces.com/Catalog/Rosstat/data_regions_collection_102_v1.0/data_regions_collection_102_v1.0.rar','codebook.pdf':'https://tochnostdatasets.fra1.digitaloceanspaces.com/Catalog/Rosstat/data_regions_collection_102_v1.0/description_regions_collection_102_v1.0.pdf','year1990.html':'https://istmat.org/node/435'}
for node in [433,7687,499,443,9258,9259,9268,9271,9272,9291,9300,9321]:
 urls[f'node{node}.html']=f'https://istmat.org/node/{node}'
def collect(name,uri):
 raw.mkdir(parents=True,exist_ok=True)
 f=raw/name
 meta=raw/(name+'.receipt')
 if f.exists():
  rec=json.loads(meta.read_bytes())
  assert rec['url']==uri and rec['sha256']==hashlib.sha256(f.read_bytes()).hexdigest()
  return
 with requests.get(uri,timeout=40,stream=True) as r:
  r.raise_for_status()
  assert r.url.startswith('https://') and urlsplit(r.url).hostname==urlsplit(uri).hostname
  data=bytearray()
  for b in r.iter_content(131072):
   data.extend(b)
   if len(data)>30000000:raise ValueError('Check size')
  rec=dict(url=uri,final=r.url,time=dt.datetime.now(dt.timezone.utc).isoformat(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),rights='Internal research review')
  meta.write_text(json.dumps(rec,indent=2),encoding='utf8')
  f.write_bytes(data)
  print(name,len(data),rec['sha256'],flush=True)
if __name__=='__main__':
 import time
 for key,url in urls.items():
  if not (raw/key).exists():time.sleep(1.5)
  collect(key,url)
