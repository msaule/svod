"""Private BIS releases, pinned inputs only. No network in build."""
import csv,io,zipfile,re,json,sys
from pathlib import Path
from decimal import Decimal
import panel_fetch
from panel_regions import finish
from expand_pack import defs,release,source,sha,csvfile,clean
if not __debug__:raise RuntimeError('Assertions required')
folder=Path('../svod-private/modern')
raw=folder/'inputs'
roster=set('RU UA BY MD AM AZ GE KZ KG TJ TM UZ EE LV LT PL CZ SK HU RO BG SI HR RS AL BA ME MK'.split())
spec={
 'CBPOL':('CBPOL','policy','Central bank policy rates','economy','Monthly period end. For Russia, the official refinancing rate through 12 September 2013 and the official key rate from 13 September 2013. Review country-specific compilation notes.'),
 'LONG_CPI':('CPI','prices','Consumer prices','consumption','Separate index levels from annual percentage changes. Check breaks and national coverage.'),
 'EER':('EER','effective_fx','Effective exchange rates','economy','Monthly averages. Retain basket and nominal or real basis. Higher values indicate appreciation. Index levels do not measure misvaluation.'),
 'XRU':('XRU','dollar','Exchange rates against the US dollar','economy','Distinguish period averages and end observations. Keep the currency code. Do not splice currency regimes.'),
 'TC':('TOTAL_CREDIT','credit','Credit to non-financial sectors','economy','Quarterly. Lending and borrowing sectors overlap. Keep adjustment, valuation, currency and multiplier distinct. GDP ratios are already percentages.'),
 'SPP':('RPP','property','Residential property prices','housing','Quarterly selected national series. Coverage may be subnational. Distinguish real and nominal indices and annual percentage changes.')}
defs.update(area='BIS reporting area code',series='Exact BIS series key. Join to the series dictionary.',period='Period label in the source. Daily, monthly or quarterly as indicated by frequency.',frequency='D daily, M monthly, Q quarterly',unit='Reported measurement unit including multiplier',measure='Measure with series dimensions',source_flag='Blank or NaN source cell inside the selected span, never imputed')
def valid(v):return bool(v) and v!='NaN'
def checked(name):
 r=json.loads((raw/(name+'.receipt')).read_bytes())
 f=raw/name
 assert sha(f)==r['sha256'] and r['bytes']==f.stat().st_size and r['url'].startswith('https://data.bis.org/')
 return r
def label(k,m):
 if k=='CBPOL':return 'Policy rate','percent per year'
 if k=='EER':return m['Type']+' effective exchange rate, '+m['Basket'],'index, 2020 = 100'
 if k=='XRU':
  assert m['UNIT_MULT']=='0'
  return m['Currency']+' / USD, '+m['Collection'],m['CURRENCY']+' per USD'
 if k=='TC':
  return ' | '.join(m[n] for n in ['Borrowing sector','Lending sector','Valuation method','Adjustment','Unit type']),('percent of GDP' if m['UNIT_TYPE']=='770' else m['Unit Multiplier']+' '+m['UNIT_MEASURE'])
 return (m['Value']+' property prices' if k=='SPP' else 'Consumer prices')+', '+m['Unit of measure'],m['Unit of measure']
def build(out):
 out.mkdir()
 idx=[];coverage=[]
 for k,(topic,suffix,title,domain,method) in spec.items():
  file='WS_'+k+'.zip'
  capture=checked(file)
  overview=checked(topic+'.html')
  legal=checked('legal.html')
  sid='BIS_'+k
  src=source(sid,title,'Bank for International Settlements',None,capture,'Bank for International Settlements (BIS), '+title+', WS_'+k+', '+overview['url']+'. Accessed '+capture['time'][:10]+'. Subset and reshaping by Svod. No BIS endorsement. Any translations are unofficial.')
  src.update(terms_url=legal['url'],overview=overview['url'],rights_summary='BIS permitted-use conditions apply. Preserve attribution, no implied endorsement or added charge for the statistics. Project distribution review pending.')
  groups={'D':[], 'main':[]}
  with zipfile.ZipFile(raw/file) as z:
   [member]=z.namelist()
   g=csv.reader(io.TextIOWrapper(z.open(member),encoding='utf-8-sig',newline=''))
   h=next(g);i=h.index('Series')+1
   for line,r in enumerate(g,2):
    assert len(h)==len(r)
    if r[0] not in ('Q' if k in ['TC','SPP'] else ['D','M']):continue
    m=dict(zip(h[:i],r[:i]))
    area=m.get('REF_AREA',m.get('BORROWERS_CTY'))
    if area not in roster:continue
    daily=r[0]=='D'
    if daily and (area!='RU' or k not in ('XRU','CBPOL')):continue
    freq=r[0]
    pattern={'M':r'\d{4}-\d\d','Q':r'\d{4}-Q[1-4]','D':r'\d{4}-\d\d-\d\d'}[freq]
    points=[(t,v) for t,v in zip(h[i:],r[i:]) if t[:4]>='1990' and re.fullmatch(pattern,t)]
    active=[n for n,(_,v) in enumerate(points) if v and v!='NaN']
    if not active:continue
    points=points[min(active):max(active)+1]
    groups['D' if daily else 'main'].append((area,m,points,line))
  for kind,items in groups.items():
   if not items:continue
   daily=kind=='D'
   key='bis_'+suffix+('_daily' if daily else '')
   obs=[];meta=[]
   for area,m,points,line in items:
    name,unit=label(k,m)
    code=m['Series']
    ident=code.replace(':','_')
    assert re.fullmatch('[A-Za-z0-9_]+',ident)
    country=m.get('Reference area',m.get("Borrowers' country"))
    meta.append(dict(series=code,**{('bis_'+n.lower()):clean(v) for n,v in m.items() if re.fullmatch('[A-Z_]+',n)}))
    coverage.append(dict(dataset_id=key,area=area,country=country,series=code,measure=name,unit=unit,first=points[0][0],last=points[-1][0],reported=sum(valid(v) for t,v in points),missing=sum(not valid(v) for t,v in points),since_2022=sum(valid(v) and t[:4]>='2022' for t,v in points)))
    for t,v in points:
     row=dict(obs_id=ident+'_'+t.replace('-','_'),area=area,country=country,series=code,frequency=m['FREQ'],year=int(t[:4]),period=t,measure=name,unit=unit,value=Decimal(v) if valid(v) else None,source_flag=None if valid(v) else (v or 'blank'))
     obs.append((row,sid,member+f' / CSV record {line} / '+code+' / '+t,code,t))
   assert any(r[0]['area']=='RU' for r in obs)
   years=[r[0]['year'] for r in obs]
   note=(method.replace('Monthly period end.','Daily observations.') if daily else method)+' Source periods from 1990 within each series first and last reported cells. Blank and NaN interior cells retained. No extrapolation. See series for original metadata.'
   item=release(out,key,domain,'russia' if daily else 'comparison',title+(' (daily, Russia)' if daily else ''),', '.join(sorted(set(r[0]['country'] for r in obs))),str(min(years))+'–'+str(max(years)),note,[src],dict(capture=capture['sha256'],metadata=overview['sha256'],terms=legal['sha256'],script=sha(Path(__file__))),obs,'BIS series and period')
   idx.append(finish(out/key,item,[('series',meta,'series')]))
 csvfile(out/'catalog.csv',idx)
 csvfile(out/'availability.csv',coverage)
if __name__=='__main__':
 if sys.argv[1]=='fetch':
  panel_fetch.raw=raw
  for k,(topic,*_) in spec.items():
   panel_fetch.collect('WS_'+k+'.zip','https://data.bis.org/static/bulk/WS_'+k+'_csv_col.zip')
   panel_fetch.collect(topic+'.html','https://data.bis.org/topics/'+topic)
  panel_fetch.collect('legal.html','https://data.bis.org/help/legal')
 else:
  assert re.fullmatch('run_[a-z]+',sys.argv[1])
  build(folder/sys.argv[1])
