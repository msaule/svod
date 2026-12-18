"""Comparison layer built from aggregate data. Operates offline."""
from panel_regions import check,finish
from panel_fetch import raw,root,collect
from expand_pack import defs,release,sha,read,csvfile,source
import openpyxl,zipfile,csv,io,hashlib,sys,re
from pathlib import Path
defs.update(sheet='Bibliography worksheet',original_row='One-based source row',text='Bibliographic text',source_flag='Missing source cells are explicitly flagged')
def capture():
 collect('mpd_meta.json','https://dataverse.nl/api/datasets/:persistentId/?persistentId=doi:10.34894/INZBF2')
 collect('acd.zip','https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261-csv.zip')
 collect('acd.pdf','https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261.pdf')
 if not (raw/'mpd.xlsx').exists():
  from panel_fetch import requests,dt,urlsplit,json
  u='https://dataverse.nl/api/access/datafile/421302'
  r=requests.get(u,timeout=60)
  r.raise_for_status()
  assert urlsplit(r.url).hostname=='objectstore.surf.nl' and urlsplit(r.url).scheme=='https'
  b=r.content
  assert hashlib.sha1(b).hexdigest()=='1480521f602fbd5df64e108867ac971caa00ed1a'
  (raw/'mpd.xlsx').write_bytes(b)
  (raw/'mpd.xlsx.receipt').write_text(json.dumps(dict(url=u,final_host=urlsplit(r.url).hostname,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),time=dt.datetime.now(dt.timezone.utc).isoformat(),rights='Internal review only')))
def maddison(out):
 ref=check('mpd.xlsx')
 meta=check('mpd_meta.json')
 wh=read(raw/'mpd_meta.json')['data']['latestVersion']
 entry=next(f['dataFile'] for f in wh['files'] if f['dataFile']['id']==421302)
 assert entry['checksum']==dict(type='SHA-1',value=hashlib.sha1((raw/'mpd.xlsx').read_bytes()).hexdigest())
 b=openpyxl.load_workbook(raw/'mpd.xlsx',read_only=True,data_only=True)
 sources=[]
 for sheet in ['Sources','Maddison original sources']:
  for n,r in enumerate(b[sheet].values,1):
   text=' | '.join(' '.join(str(v).split()) for v in r if v is not None)
   if text:sources.append(dict(ref_id=sheet[:1]+f'{n:04}',sheet=sheet,original_row=str(n),text=text))
 data=[];codes=set()
 for n,(code,name,region,year,g,p) in enumerate(b['Full data'].values,1):
  if region!='Eastern Europe':continue
  codes.add(code)
  for col,series,unit,value in [('E','GDP per capita','2011 dollars',g),('F','Midyear population','thousand persons',p)]:
   assert value is None or isinstance(value,(int,float))
   uid=code+'_'+col
   row=dict(obs_id=uid+f'_{year:04}',iso3=code,country=name,year=year,measure=series,unit=unit,value=value,source_flag='blank' if value is None else None)
   data.append((row,'S28_2023',f'Full data!{col}{n}',uid,str(year)))
 assert len(codes)==32 and len(data)==32*776*2
 src=source('S28_2023','Maddison Project Database 2023','Groningen Growth and Development Centre',2023,ref,'Bolt, Jutta and Jan Luiten van Zanden (2024), Maddison style estimates of the evolution of the world economy: A new 2023 update, Journal of Economic Surveys. MPD 2023. https://doi.org/10.34894/INZBF2')
 src['rights_summary']='Provider CC BY 4.0. Cite underlying papers for graphics or selections below 12 countries. See bibliography. No public review completed.'
 note='All 32 provider series in Eastern Europe. Codes include retrospective and overlapping entities, even after dissolution. SUN is a constructed former USSR series. Never add it to Russia. Early dates are sparse. Original workbook preserved. Before charts or analyses with fewer than 12 countries cite applicable papers from bibliography and full workbook.'
 it=release(out,'mpd_east','economy','comparison','Historical real GDP per capita and population','MPD Eastern Europe','1–2022, sparse benchmarks',note,[src],dict(capture=ref['sha256'],metadata=meta['sha256'],script=sha(Path(__file__))),data,'provider country code, benchmark year and measure')
 return finish(out/'mpd_east',it,[('bibliography',sources,'ref_id')])
def conflict(out):
 ref=check('acd.zip')
 book=check('acd.pdf')
 # Provider location membership only. Exclude foreign interventions identified solely via actor fields.
 codes={'365','366','367','368','369','370','371','372','373','701','702','703','704','705','359'}
 with zipfile.ZipFile(raw/'acd.zip') as z:
  assert z.namelist()==['UcdpPrioConflict_v26_1.csv']
  rows=list(csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode('utf8'))))
 assert {r['version'] for r in rows}=={'26.1'}
 obs=[]
 for i,r in enumerate(rows,2):
  if not codes.intersection(r['gwno_loc'].split(', ')):continue
  y=int(r['year'])
  assert r['intensity_level'] in ('1','2')
  uid=r['conflict_id']
  row=dict(obs_id=f'c{uid}_{y}',series=uid,year=y,territory=r['location'],group_id=r['gwno_loc'],measure='Annual intensity category',unit='ordinal category 1 or 2',value=int(r['intensity_level']))
  obs.append((row,'S35_261',f'UcdpPrioConflict_v26_1.csv/record{i-1}/intensity_level',uid,str(y)))
 source_text='UCDP/PRIO Armed Conflict Dataset v26.1. Gleditsch et al. (2002), Armed Conflict 1946–2001, Journal of Peace Research 39(5). Davies, Pettersson and Öberg (2026), Organized violence 1989–2025, and violent political protests, Journal of Peace Research 63(4). Pettersson (2026), codebook v26.1. https://ucdp.uu.se/downloads/'
 src=source('S35_261','UCDP/PRIO Armed Conflict Dataset v26.1','UCDP and PRIO',2026,ref,source_text)
 src['codebook']=book['url']
 method='Selected aggregate conflict-years with location codes intersecting '+', '.join(sorted(codes))+'. A multi-location observation appears once. Russia (Soviet Union) is the source label. Category 1 covers 25–999 battle-related deaths and 2 at least 1000 in a year. Do not sum or interpret categories as deaths. An absent row is not a zero. Errata review pending.'
 it=release(out,'ucdp_annual','comparison','comparison','Annual conflict intensity categories','Selected Soviet and successor location codes','1946–2025 source window',method,[src],dict(capture=ref['sha256'],codebook=book['sha256'],script=sha(Path(__file__))),obs,'conflict ID and calendar year')
 return finish(out/'ucdp_annual',it,[])
if __name__=='__main__':
 if sys.argv[1]=='fetch':capture()
 else:
  assert re.fullmatch('[a-z][a-z0-9_]+',sys.argv[1])
  out=root/sys.argv[1]
  out.mkdir()
  csvfile(out/'comparison.csv',[maddison(out),conflict(out)])

