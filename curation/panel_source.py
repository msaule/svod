from panel_fetch import *
import csv,io,subprocess,re
from collections import Counter,defaultdict
def sections():
 ar=raw/'regions.rar'
 assert hashlib.sha256(ar.read_bytes()).hexdigest()=='99b98181caaf86b0ff0efe61eb14aa3135190d932de61c692764a867a16b6131'
 for i in range(1,22):
  file='section_'+('9' if i==9 else f'{i:02}')+'.csv'
  b=subprocess.check_output(['tar','-xOf',str(ar),file])
  stream=io.StringIO(b.decode('utf-8-sig').replace('\r\r\n','\n').replace('\r\n','\n'),newline='')
  yield i,file,csv.DictReader(stream,delimiter=';',strict=True)
if __name__=='__main__':
 keys=Counter(); levels=Counter(); invalid=Counter(); units=defaultdict(set);places=set()
 for i,f,data in sections():
  n=0;codes=set();maxlen=0;missing=0
  for r in data:
   assert len(r)==11 and None not in r
   n+=1
   k=r['indicator_code']
   codes.add(k)
   units[k].add((r['indicator_name'],r['indicator_unit']))
   maxlen=max(maxlen,len(r['comment']))
   places.add(tuple(r[j] for j in ['object_name','object_oktmo','object_okato','object_level']))
   levels[r['object_level']]+=1
   keys[k,r['object_name'],r['year']]+=1
   v=r['indicator_value']
   if not v:missing+=1
   elif not re.fullmatch(r'-?\d+(?:\.\d+)?(?:[Ee][-+]?\d+)?',v):invalid[v]+=1
  print(i,r['section'],n,len(codes),missing,maxlen,flush=True)
 print('series',len(units),'multiple names or units',sum(len(v)>1 for v in units.values()),'duplicates',len([k for k,v in keys.items() if v>1]),'places',len(places))
 print(levels,invalid.most_common(20))
 print([k for k,v in keys.items() if v>1][:6])
 print(sorted(places)[:6])
