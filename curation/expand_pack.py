"""Write internal v1 releases. All rows map one-to-one to frozen source cells."""
import csv,sys,json,hashlib,platform,io,re
from pathlib import Path
from decimal import Decimal
import jsonschema
from expand_fetch import raw,root,groups,countries
if not __debug__:raise RuntimeError('Enable assertions')
private=root.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def save(p,s):p.write_bytes((s.rstrip()+'\n').encode('utf8'))
def js(p,o):save(p,json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False))
def csvfile(p,rows):
 assert rows
 with p.open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
  w.writeheader()
  for r in rows:
   assert list(r)==list(rows[0]) and all('\r' not in str(x) and '\n' not in str(x) for x in r.values())
   w.writerow(r)
def clean(x):return ' '.join(x.split())
def capture(k,ext='json'):
 f=raw/(k+'.'+ext)
 info=read(raw/(k+'.receipt'))
 assert info['sha256']==sha(f) and info['bytes']==f.stat().st_size
 return f,info
def source(id,title,publisher,year,receipt,credit):
 return dict(edition_id=id,source_id=id.split('_')[0],title_original=title,title_en=title,publisher=publisher,publication_year=year,locator=receipt['url'],citation=credit,rights_summary='Private review only. Verify source, derivative and archive rights separately.',accessed_date=receipt['time'][:10])
defs=dict(iso3='Provider country code',country='Provider country label',indicator='Provider series identifier',measure='Measure or series name in English',year='Reported calendar year',value='Source magnitude. Interpret with the unit and measure on this row.',unit='Measurement unit for value',status='Availability of the source cell',obs_id='Local observation identifier within this release',period='Printed reference period or census date',category='Original category label',label_en='English category label',label_ru='Russian category label',page='Printed page',row_id='One-based source row within the selected table including section rows',level='Aggregation or classification role',sex='Reported sex grouping',group_id='Provider group or trading partner code',parent='Parent group if applicable',series='Local series identifier',note='Interpretation and aggregation restrictions',source_flag='Provider observation flag if supplied',decimals='Decimal metadata as supplied by provider',reference='Period basis, residence class or HS classification as specified by dataset')
types=dict(year='integer',row_id='integer',page='integer',value='number',nullable='boolean',ordinal='integer',publication_year='integer',accessed_date='date')
def release(out,id,domain,collection,title,scope,period,method,sources,inputs,records,grain):
 dest=out/id
 (dest/'metadata').mkdir(parents=True)
 (dest/'data').mkdir()
 ids=[x['edition_id'] for x in sources]
 assert len(ids)==len(set(ids)) and records
 obs=[];coverage=[];lineage=[]
 for row,ed,loc,unit_id,period_id in records:
  assert ed in ids and loc and row['obs_id'] and row['unit']
  val=row['value']
  if val is not None:assert Decimal(str(val)).is_finite()
  row['status']='reported' if val is not None else 'missing'
  obs.append(row)
  coverage.append(dict(unit_id=unit_id,period_id=period_id,status='complete' if val is not None else 'missing',reason=None if val is not None else 'No source value. No imputation.'))
  lineage.append(dict(obs_id=row['obs_id'],input_id=ed+'/'+loc,input_kind='cell',edition_id=ed,source_locator=loc,operation_id='normalize',role='value'))
 assert len(set(r['input_id'] for r in lineage))==len(obs)
 res=[]
 def add(key,role,path,**more):
  f=dest/path
  media={'.csv':'text/csv','.json':'application/json','.md':'text/markdown','.bib':'application/x-bibtex'}.get(f.suffix,'text/plain')
  res.append(dict(resource_id=key,role=role,path=path,media_type=media,bytes=f.stat().st_size,sha256=sha(f),**more))
 def table(key,role,rows,pk):
  primary=role=='primary'
  fields=[]
  for i,n in enumerate(rows[0],1):
   if primary:assert n in defs,n
   field=dict(name=n,ordinal=i,logical_type=types.get(n,'string'),nullable=any(r[n] is None or r[n]=='' for r in rows),definition_en=defs.get(n,n.replace('_',' ')))
   if primary:field['unit']={'year':'year','value':'see unit','page':'page','row_id':'ordinal'}.get(n,'text')
   fields.append(field)
  index=lambda r:tuple(r[k] for k in pk)
  assert len(set(map(index,rows)))==len(rows),(id,key)
  rows.sort(key=index)
  sp='metadata/schema.json' if primary else 'metadata/'+key+'.schema.json'
  path=('data/' if primary else 'metadata/')+key+'.csv'
  js(dest/sp,dict(fields=fields,primary_key=pk))
  csvfile(dest/path,rows)
  add(key+'_schema','schema',sp)
  add(key,role,path,schema_path=sp,row_count=len(rows),primary_key=pk)
  return fields
 fields=table('observations','primary',obs,['obs_id'])
 book=[dict(field_name=f['name'],ordinal=f['ordinal'],logical_type=f['logical_type'],nullable=str(f['nullable']).lower(),definition_en=f['definition_en'],label_original=f['name'],unit=f['unit'],missing_policy='Empty means unavailable' if f['nullable'] else 'required',notes='Svod field name. See sources and lineage for original locator.') for f in fields]
 table('codebook','codebook',book,['field_name'])
 table('sources','source',sources,['edition_id'])
 table('lineage','lineage',lineage,['obs_id','input_kind','input_id','operation_id','role'])
 table('coverage','coverage',coverage,['unit_id','period_id'])
 n=sum(r['value'] is not None for r in obs)
 assert n>0
 for file,role,body in [
 ('README.md','documentation',f'# {title}\n\n{scope}. {period}. {method}\n\n{n} reported values across {len(obs)} rows. Join lineage by obs_id and sources by edition_id. Filter to one measure and unit before comparison. Missing is never zero.\n\nPrivate draft. Do not redistribute.'),
 ('CHANGELOG.md','documentation','0.1.0 Initial internal extraction.'),
 ('LICENSE.txt','license','Internal review only. No public redistribution or archival clearance.'),
 ('ATTRIBUTION.md','attribution','\n\n'.join(x['citation'] for x in sources)),
 ('CITATION.bib','citation','@misc{'+id+', title={'+title+'}, note={Svod internal 0.1.0. Cite all applicable upstream sources separately.}}'),
 ('metadata/environment.txt','environment','Python '+platform.python_version()+'\n'+''.join(f.name+' '+sha(f)+'\n' for f in sorted(Path('curation').glob('expand*.py'))))]:
  save(dest/file,body);add('environment' if role=='environment' else file.split('.')[0].lower(),role,file)
 env=res[-1]['sha256']
 checks=[dict(check_id=k,layer=layer,expected=e,observed=o,outcome=state,evidence_locator=loc) for k,layer,e,o,state,loc in [
 ('keys','structure','unique',str(len(obs))+' unique','pass','data/observations.csv'),
 ('source','lineage','one locator per row',str(len(lineage))+' distinct','pass','metadata/lineage.csv'),
 ('review','rights','authorized','pending','review','LICENSE.txt'),
 ('subject','definitions','reviewed','pending','review','README.md')]]
 js(dest/'validation.json',dict(dataset_id=id,version='0.1.0',input_digests=inputs,checks=checks,review_state='pending',exclusions=[]))
 add('validation','validation','validation.json')
 m=dict(dataset_id=id,version='0.1.0',schema_version='1.0.0',min_reader_version='0.1.2',title_en=title,summary_en=method,collection=collection,grain=grain,scope=scope,methodology=method,citation_text=f'Svod. {title}. Private candidate 0.1.0.',license_id='local-only',rights_summary='Internal review only. No permission for redistribution established.',change_summary='First internal extraction',validation_path='validation.json',environment_digest=env,build_commit=None,release_status='candidate',publication_utc=None,persistent_id=None,landing_url=None,edition_ids=ids,upstream_citations=[x['citation'] for x in sources],coverage=dict(period_label=period,geography_label=scope,exclusions=[]),resources=res)
 jsonschema.validate(m,read(Path('schemas/manifest.json')))
 js(dest/'manifest.json',m)
 save(dest/'checksums.sha256',''.join(sha(dest/f)+'  '+f+'\n' for f in sorted(['manifest.json']+[r['path'] for r in res])))
 print(id,len(obs),n,flush=True)
 return dict(dataset_id=id,domain=domain,collection=collection,title=title,period=period,rows=len(obs),reported=n,missing=len(obs)-n,sha256=sha(dest/'checksums.sha256'))

