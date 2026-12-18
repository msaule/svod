"""Build edition-specific regional tables without modifying the v1 panel."""
from pathlib import Path
import duckdb,json,re,sys,hashlib
from panel_regions import finish
from expand_pack import csvfile,defs,source,sha,release
import panel_fetch
if not __debug__:raise RuntimeError("Assertions required")
root=Path('../svod-private/regions_next')
raw=root/'inputs'
prefix='https://storage.yandexcloud.net/tochno-st-catalog/Rosstat/data_regions_collection_102_v20260313/'
urls={'regions_collection.html':'https://tochno.st/datasets/regions_collection','regions.parquet':prefix+'data_regions_collection_102_v20260313.parquet','guide.pdf':prefix+'description_regions_collection_102_v20260313.pdf'}
def check(n):
 meta=json.loads((raw/(n+'.receipt')).read_bytes())
 assert meta['url']==urls[n] and sha(raw/n)==meta['sha256']
 return meta
titles="""Gross regional product
External trade
Demographic yearbook
Women and men
Housing yearbook
Health
Health yearbook
Land and environment
Investment
Investment yearbook
Information and communication technologies
Culture and tourism
Small and medium enterprises
Population
Science and innovation
Education
Organizations
Fixed assets
Environmental yearbook
Paid services
Enterprises and organizations
Industrial production
Industry yearbook
Labour force and unemployment
Agriculture yearbook
Agriculture, forestry and fisheries
Social conditions and living standards
Construction
Construction yearbook
Trade yearbook
Trade and household services
Transport
Transport yearbook
Labour
Labour and employment yearbook
Living standards
Finance
Finance yearbook
Price yearbook
Prices and tariffs""".splitlines()
defs.update(series='Local key for the section, measure, breakdown and unit. See series dictionary.',indicator='Original indicator code. Multiple breakdowns can share one code.',edition='Source publication with issue year. See editions dictionary.',source_flag='Numeric missing marker retained exactly as an integer string. See methodology.',unit='Series key referencing unit_ru in the series dictionary. ND means unavailable.',raw_value='Numeric source token in round-trip decimal form, including missing codes.',subsection_ru='Original breakdown. CD means structurally inapplicable.',version_date='Provider release label',source_ru='Original publication and issue year',note_id='Join notes on note_id. A missing ID represents CD.')
def token(s):return hashlib.sha256(json.dumps(s,ensure_ascii=False).encode()).hexdigest()[:14]
def query():
 check('regions.parquet')
 c=duckdb.connect(config={'threads':3})
 c.from_parquet(str(raw/'regions.parquet'),file_row_number=True).create_view('parquet_rows')
 c.execute("""create view panel as select *,case when starts_with(source,'Регионы России.') then section else left(source,length(source)-5) end as part from parquet_rows""")
 return c
def build(dest):
 dest.mkdir()
 c=query()
 parts=c.sql('select distinct part from panel order by part').fetchall()
 assert len(parts)==len(titles)==40
 assert c.sql("select distinct version_date from panel").fetchall()==[('v20260313',)]
 receipt=check('regions.parquet')
 assert receipt['sha256']=='e89ad68940cdbceec12bf1364f45429c4dcc9280b01fe86c32ed1a7d2960089c'
 inputs=dict(capture=receipt['sha256'],methods=check('guide.pdf')['sha256'],landing=check('regions_collection.html')['sha256'],script=sha(Path(__file__)))
 src=source('TOCHNO_20260313','Социально-экономические показатели регионов России','Если быть точным / To Be Precise',2023,receipt,'Rosstat, processed by To Be Precise (2023), Socio-economic indicators of Russian regions. https://doi.org/10.48612/tochno/regions_collection . Version v20260313. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Svod selection, English titles, linked dictionaries and missing values. No endorsement implied.')
 src.update(title_en='Socio-economic indicators of Russian regions',codebook_url=urls['guide.pdf'],landing_url=urls['regions_collection.html'],rights_summary='Provider states CC BY 4.0. Project redistribution review pending.',version_date='v20260313')
 idx=[];mapping=[]
 for i,((part,),title) in enumerate(zip(parts,titles),1):
  k=f'ru26_{i:02}'
  obs=[];series={};notes={};editions={};years=[];counts={}
  g=c.execute('select * exclude(part) from panel where part=? order by file_row_number',[part])
  for section,code,name,sub,area,level,oktmo,okato,y,v,unit,note,issue,version,pos in g.fetchall():
   assert all([section,code,name,sub,area,level,oktmo,okato,unit,note,issue])
   sid='s'+token((section,code,name,sub,unit))
   ed='e'+token(issue)
   geo='g'+token((area,level,oktmo,okato))
   noteid=None if note=='CD' else 'n'+token(note)
   if noteid:notes[noteid]=dict(note_id=noteid,note=note)
   editions[ed]=dict(edition=ed,source_ru=issue,version_date=version)
   series[sid]=dict(series=sid,indicator=code,measure_ru=name,subsection_ru=sub,unit_ru=unit,section_ru=section)
   flag=str(int(v)) if v in (-99999999,-77777777) else None
   years.append(y)
   obsid=f'r{pos+1:07}'
   row=dict(obs_id=obsid,series=sid,indicator=code,edition=ed,territory=area,level=level,oktmo=oktmo,okato=okato,year=y,unit=sid,value=None if flag else v,raw_value=str(v),note_id=noteid,source_flag=flag)
   obs.append((row,src['edition_id'],f'Parquet row {pos+1}',sid+'_'+geo+'_'+ed,str(y)))
   stat=counts.setdefault(sid,[0,0,0,0])
   stat[0]+=int(not flag);stat[1]+=int(bool(flag));stat[2]+=int(not flag and y>=2022);stat[3]=max(stat[3],y if not flag else 0)
  for sid,s in series.items():
   n,m,recent,last=counts[sid]
   mapping.append(dict(dataset_id=k,**s,reported=n,missing=m,since_2022=recent,last_reported=last or None))
  method='Release v20260313. Keep edition and series in joins. Read unit_ru and subsection_ru from series, source_ru from editions and comments from notes. CD means structurally inapplicable. ND means unavailable unit. -99999999 denotes absent or invalid, -77777777 denotes a suppressed or symbolic cell. Original markers retained. Territories may overlap. Do not add levels or append to the older panel. Coverage varies by year.'
  item=release(dest,k,'regional','russia',title,part,str(min(years))+'–'+str(max(years)),method,[src],inputs,obs,'source edition, series, territory and observation year')
  links=[('series',list(series.values()),'series'),('editions',list(editions.values()),'edition')]
  if notes:links.append(('notes',list(notes.values()),'note_id'))
  idx.append(finish(dest/k,item,links))
 csvfile(dest/'catalog.csv',idx)
 csvfile(dest/'measures.csv',mapping)
if __name__=='__main__':
 if sys.argv[1]=='fetch':
  panel_fetch.raw=raw
  for name,url in urls.items():panel_fetch.collect(name,url)
 else:
  assert re.fullmatch('run_[a-z]+',sys.argv[1])
  build(root/sys.argv[1])
