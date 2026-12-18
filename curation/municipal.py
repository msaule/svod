"""Private municipal demography from the November 2026 provider vintage."""
from expand_pack import defs,source,sha,release,csvfile
from panel_regions import finish
from pathlib import Path
import json,zipfile,io,csv,sys,re
from decimal import Decimal
import panel_fetch
if not __debug__:raise RuntimeError('Enable assertions')
root=Path('../svod-private/municipal')
raw=root.parent/'regions_next/inputs'
base='https://storage.yandexcloud.net/tochno-st-catalog/Rosstat/data_mun_demography_123_v20261126/'
archive='data_mun_demography_123_v20261126_csv.zip'
guide='description_mun_demography_123_v20261127.pdf'
landing='mun_demography.html'
urls={archive:base+archive,guide:base+guide,landing:'https://tochno.st/datasets/mun_demography'}
fields={'population':'Population on 1 January','average_population':'Annual average population','deaths':'Deaths','births':'Live births','migration':'Net migration','mortality_rate':'Crude death rate','birth_rate':'Crude birth rate','migration_rate':'Net migration rate'}
def receipt(name):
 obj=json.loads((raw/(name+'.receipt')).read_bytes())
 assert obj['url']==urls[name] and sha(raw/name)==obj['sha256']
 return obj
def build(dest):
 dest.mkdir(parents=True)
 cap=receipt(archive)
 assert cap['sha256']=='ecace4be15981a85df3354919e473d71d630db94097eccc3b488036095737238'
 with zipfile.ZipFile(raw/archive) as z:
  assert z.read(guide)==(raw/guide).read_bytes()
  member='data_mun_demography_123_v20261126.csv'
  rows=list(csv.DictReader(io.TextIOWrapper(z.open(member),encoding='utf-8-sig'),delimiter=';'))
 assert list(rows[0])[6:]==list(fields)
 assert len(rows)==len(set((r['oktmo'],r['year']) for r in rows))==33896
 assert len(set(tuple(r.values())[:5] for r in rows))==len(set(r['oktmo'] for r in rows))==2266
 assert all(re.fullmatch('[0-9]{8}',r['oktmo']) and r['not_zato'] in ('0','1') for r in rows)
 inputs=dict(capture=cap['sha256'],methods=receipt(guide)['sha256'],landing=receipt(landing)['sha256'],script=sha(Path(__file__)))
 src=source('TOCHNO_MUN20261126','Демографические показатели муниципальных образований России','Если быть точным / To Be Precise',2024,cap,'Demographic indicators of Russian municipalities. Rosstat, processed by To Be Precise (2024). https://doi.org/10.48612/tochno/mun_demography . v20261126. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Svod regrouped records and added English labels and provenance. No endorsement implied.')
 src.update(title_en='Demographic indicators of Russian municipalities',codebook_url=urls[guide],landing_url=urls[landing],rights_summary='Provider states CC BY 4.0. Project distribution review pending.')
 defs.update(oktmo='Eight-digit municipal code on the provider geography, including leading zeros',territory='Municipality or whole federal city as published',region='Russian region name',level='Municipal type, including two whole federal cities',not_zato='Original text flag. 0 closed administrative territory, 1 otherwise.',unit='Persons for levels and counts, per person-year for rates',source_flag='Blank field in the source CSV, no imputation')
 idx=[];stats=[]
 for (k,title),expected in zip(fields.items(),[1497,3747,2261,2236,3747,3747,3747,3747],strict=True):
  records=[]
  for line,r in enumerate(rows,2):
   area=r['oktmo'];y=r['year'];v=r[k]
   row=dict(obs_id='m'+area+'_'+y,oktmo=area,region=r['region'],territory=r['municipality'],level=r['mun_type'],not_zato=r['not_zato'],year=int(y),measure=title,unit='per person-year' if k.endswith('_rate') else 'persons',value=Decimal(v) if v else None,source_flag=None if v else 'blank')
   records.append((row,src['edition_id'],f'{member} / CSV record {line} / {k}',area,y))
  assert sum(not r[k] for r in rows)==expected
  years=[int(r['year']) for r in rows if r[k]]
  key='mun_'+k
  for y in range(2000,2025):
   s=[r for r in rows if int(r['year'])==y]
   stats.append(dict(dataset_id=key,year=y,rows=len(s),reported=sum(bool(r[k]) for r in s),missing=sum(not r[k] for r in s)))
  method='Provider-adjusted municipal boundaries. Moscow and St Petersburg are each one city. Reconstructed population follows demographic balance. Use migration trends from 2011. Rates are per person-year. Reported span varies by code. All source rows retained, including blank years. No national extrapolation.'
  item=release(dest,key,'demography','russia',title,'2264 municipal units in 78 regions plus two whole federal cities',f'{min(years)}–{max(years)} reported',method,[src],inputs,records,'OKTMO and calendar year on the provider grid')
  idx.append(finish(dest/key,item,[]))
 csvfile(dest/'catalog.csv',idx)
 csvfile(dest/'coverage.csv',stats)
if __name__=='__main__':
 if sys.argv[1]=='fetch':
  panel_fetch.raw=raw
  for n,u in urls.items():panel_fetch.collect(n,u)
 else:
  assert re.fullmatch('run_[a-z]+',sys.argv[1])
  build(root/sys.argv[1])
