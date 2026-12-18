"""Profiled regional series. No joins on code alone, no imputation."""
from expand_pack import release,defs,read,js,sha,csvfile,save,source,jsonschema
from panel_source import sections,raw,root
from pathlib import Path
import csv,hashlib,json,sys,re
from collections import Counter
defs.update(territory='Territory label as supplied, including subtotal variants',oktmo='Source municipal classification code as text, not unique',okato='Source administrative classification code as text, not unique',raw_value='Original token including sentinel codes',note_id='Key to notes table',series='Local ID for section, source code, Russian label and unit',unit='Source unit or reference to the series dictionary',indicator='Source code, not unique across measures',level='Provider geographic level. Region rows can overlap',source_flag='Source sentinel retained with analytic value missing')
themes=['Population','Labour','Living standards and housing','Education','Health','Culture and tourism','Land and environment','Gross regional product','Fixed assets','Investment','Enterprises','Industrial output','Agriculture and forestry','Construction','Retail and services','Transport','Digital infrastructure','Science and innovation','Finance','Prices and tariffs','International trade']
def check(name):
 f=raw/name
 info=read(raw/(name+'.receipt'))
 assert sha(f)==info['sha256'] and f.stat().st_size==info['bytes']
 return info
def add_dictionary(d,m,name,rows,key):
 path='metadata/'+name+'.csv'
 schema='metadata/'+name+'.schema.json'
 rows.sort(key=lambda r:r[key])
 assert len(set(r[key] for r in rows))==len(rows)
 csvfile(d/path,rows)
 fields=[dict(name=n,ordinal=i,logical_type='string',nullable=any(not r[n] for r in rows),definition_en=defs.get(n,n.replace('_',' '))) for i,n in enumerate(rows[0],1)]
 js(d/schema,dict(fields=fields,primary_key=[key]))
 for f,role,media,extra in [(schema,'schema','application/json',{}),(path,'documentation','text/csv',dict(row_count=len(rows),primary_key=[key],schema_path=schema))]:
  m['resources'].append(dict(resource_id=name+('_schema' if f==schema else ''),role=role,path=f,media_type=media,bytes=(d/f).stat().st_size,sha256=sha(d/f),**extra))
def finish(d,item,tables):
 m=read(d/'manifest.json')
 for args in tables:add_dictionary(d,m,*args)
 env=d/'metadata/environment.txt'
 save(env,env.read_text(encoding='utf8')+''.join(f.name+' '+sha(f)+'\n' for f in sorted(Path('curation').glob('panel*.py'))))
 m['environment_digest']=sha(env)
 for r in m['resources']:
  f=d/r['path']
  r.update(sha256=sha(f),bytes=f.stat().st_size)
 jsonschema.validate(m,read(Path('schemas/manifest.json')))
 js(d/'manifest.json',m)
 save(d/'checksums.sha256',''.join(sha(d/f)+'  '+f+'\n' for f in sorted(['manifest.json']+[r['path'] for r in m['resources']])))
 item['sha256']=sha(d/'checksums.sha256')
 size=sum(f.stat().st_size for f in d.rglob('*') if f.is_file())
 assert size<100*1024**2,(item,size)
 item['bytes']=size
 return item
def token(k):
 return hashlib.sha256(json.dumps(k,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()[:12]
def norm(s):return s.replace('\r\n',' ').replace('\n',' ').replace('\r',' ')
def regions(out):
 info=check('regions.rar')
 book=check('codebook.pdf')
 assert book['sha256']=='0db7dcb025136c5e8e0746987a9e0f36754c1925b14a6d8ef3435fec0a328b46'
 credit='Socio-economic indicators of Russian regions // Rosstat (Russia), data-processing: To Be Precise, 2023. https://tochno.st/ v1.0. https://github.com/tochno-st/regions_collection'
 count=Counter()
 inventory=[];geos={};summaries=[];allseries=[]
 for i,file,rows in sections():
  name=f'rus_regions_{i:02}'
  ed=f'TOCHNO_{i:02}'
  entries=[];series={};notes={};keys=set();freq=Counter()
  for n,r in enumerate(rows,1):
   assert None not in r and len(r)==11 and 2000<=int(r['year'])<=2021
   code,measure,unit=(r[k] for k in ('indicator_code','indicator_name','indicator_unit'))
   sid='s'+token([i,code,measure,unit])
   dat=dict(series=sid,indicator=code,measure_ru=norm(measure),unit_ru=norm(unit),section_ru=norm(r['section']))
   assert series.setdefault(sid,dat)==dat
   geo=tuple(r[k] for k in ('object_name','object_level','object_oktmo','object_okato'))
   gid='g'+token(geo)
   assert geos.setdefault(gid,geo)==geo
   note=r['comment']
   nid=None
   if note:
    nid='n'+token(note)
    assert notes.setdefault(nid,norm(note))==norm(note)
   value=r['indicator_value']
   flagged=value in ('-99999999.0','-88888888.0')
   assert value
   count[value if flagged else 'numeric']+=1
   freq[sid,'excluded' if flagged else 'numeric']+=1
   uid=sid+'_'+gid
   y=r['year']
   obsid=uid+'_'+y
   assert obsid not in keys
   keys.add(obsid)
   row=dict(obs_id=obsid,series=sid,indicator=code,territory=geo[0],level=geo[1],oktmo=geo[2],okato=geo[3],year=int(y),unit=sid,value=None if flagged else value,raw_value=value,note_id=nid,source_flag=value if flagged else None)
   entries.append((row,ed,f'{file}/record{n}/indicator_value',uid,y))
  for sid,d in sorted(series.items()):
   allseries.append(dict(dataset_id=name,**d,reported=freq[sid,'numeric'],flagged=freq[sid,'excluded'],absent=2112-freq[sid,'numeric']-freq[sid,'excluded']))
  src=source(ed,'Социально-экономические показатели регионов России','Если быть точным / To Be Precise',2023,info,credit)
  src.update(title_en='Socio-economic indicators of Russian regions',file=file,codebook_url=book['url'],rights_summary='Provider declares CC BY 4.0 for v1.0. Archived attribution and modified extracts pending review.')
  method='Source section '+str(i)+'. Match series and unit to metadata/series.csv, note_id to metadata/notes.csv when present. Codes alone are ambiguous. Filter one geographic level. Regions include nested and residual areas. Provider geography is not harmonized or an endorsement of territorial claims. Two undocumented sentinel tokens are retained in raw_value, excluded from value. Empty grid positions are not imputed.'
  item=release(out,name,'regional','russia',themes[i-1],'Russia and provider-defined territories','2000–2021',method,[src],dict(capture=info['sha256'],codebook=book['sha256']),entries,'series, source geography and year')
  d=out/name
  tables=[('series',list(series.values()),'series')]
  if notes:tables.append(('notes',[dict(note_id=k,note=v) for k,v in notes.items()],'note_id'))
  cov=d/'metadata/coverage.csv'
  text=cov.read_text(encoding='utf8').replace('No source value. No imputation.','Undocumented sentinel. See raw_value.')
  save(cov,text)
  summaries.append(finish(d,item,tables))
  del entries,keys
 assert len(geos)==96 and len(allseries)==497 and len(set(x['indicator'] for x in allseries))==478
 assert count=={'numeric':861265,'-99999999.0':147821,'-88888888.0':39720},count
 csvfile(out/'regions.csv',summaries)
 csvfile(out/'measures.csv',allseries)
 csvfile(out/'geographies.csv',[dict(id=k,territory=g[0],level=g[1],oktmo=g[2],okato=g[3]) for k,g in sorted(geos.items())])
 print(count,len(allseries),sum(i['bytes'] for i in summaries))
if __name__=='__main__':
 assert re.fullmatch('[a-z][a-z0-9_]+',sys.argv[1])
 out=root/sys.argv[1]
 out.mkdir()
 regions(out)
