from expand_pack import *
from itertools import product
units={
'demography':'persons|births per woman|per 1000 live births|years|persons|percent urban|per 1000 people|per 1000 people',
'economy':'constant 2015 USD|constant 2015 USD per capita|annual percent|current USD per capita Atlas|percent GDP|annual percent',
'industry':'percent GDP|percent GDP|constant 2015 USD|kWh per capita|percent electricity output',
'agriculture':'metric tons|kg per hectare|2014-16=100|2014-16=100|hectares|percent GDP',
'education':'gross percent|gross percent|gross percent|percent age 15+|percent GDP|pupils per teacher',
'healthcare':'per 1000 people|per 1000 people|percent GDP|percent ages 12-23 months|current USD per capita|per 1000 people',
'housing':'percent population|'*4+'percent population',
'labor':'percent labor force|percent age 15+|persons|'+'percent employment|'*3+'percent employment',
'consumption':'constant 2015 USD per capita|percent GDP|constant 2015 USD|percent GDP',
'transport':'route km|million tonne km|million passenger km|passengers|million tonne km',
'environment':'micrograms per cubic meter|percent land area|billion cubic meters|percent available freshwater|Mt CO2e',
'trade':'current USD|current USD|percent GDP|current USD|current USD|percent merchandise exports'}
def modern(out):
 mf,mrec=capture('metadata')
 md={i['id']:i for i in read(mf)[1]}
 for k,g in groups.items():
  f,r=capture(k)
  head,items=json.loads(f.read_bytes(),parse_float=str,parse_int=str)
  assert head['lastupdated']=='2026-11-11' and int(head['pages'])==1
  uid=dict(zip(g.split(),units[k].split('|'),strict=True))
  expected=set(product(countries,g.split(),map(str,range(1990,2026))))
  records=[];sources=[]
  for i in uid:
   m=md[i]
   credit=f"World Bank, World Development Indicators, {i}, {m['name']}. Revision {head['lastupdated']}. {clean(m['sourceOrganization'])} https://data.worldbank.org/indicator/{i}"
   src=source('WDI_'+i,m['name'],'World Bank',None,r,credit)
   src.update(definition=clean(m['sourceNote']),provider=clean(m['sourceOrganization']),metadata_url=mrec['url'])
   sources.append(src)
  for a in items:
   c,i,y=a['countryiso3code'],a['indicator']['id'],a['date']
   expected.remove((c,i,y))
   assert a['indicator']['value']==md[i]['name'] and not a['unit']
   if a['value'] is not None and i in ['SP.POP.TOTL','SP.DYN.LE00.IN']:assert Decimal(a['value'])>0
   row=dict(obs_id=c+'_'+i+'_'+y,iso3=c,country=a['country']['value'],indicator=i,measure=md[i]['name'],year=int(y),unit=uid[i],value=a['value'],source_flag=a['obs_status'] or None,decimals=a['decimal'])
   records.append((row,'WDI_'+i,c+'/'+i+'/'+y,c+'_'+i,y))
  assert not expected
  title='World Development Indicators, '+('household services and utilities' if k=='housing' else k)
  yield release(out,'wdi_'+k,k,'comparison',title,', '.join(countries),'1990–2025','Country series may be retrospective. No Soviet allocation or interpolation. Preserve provider decimals, flags and nulls. See sources for definitions and provider credits. Gross enrollment can exceed 100 percent. Household services do not measure dwelling area.',sources,dict(capture=sha(f),metadata=sha(mf)),records,'country, indicator and year')
 f,r=capture('estonia')
 mf,_=capture('estmeta')
 j=read(f)
 assert j['id']==['Aasta','Sugu','Maakond','Rahvus'] and j['size']==[9,3,1,16] and not j.get('status')
 cats=[j['dimension'][i]['category'] for i in j['id']]
 keys=[sorted(c['index'],key=c['index'].get) for c in cats]
 assert keys==[list(map(str,range(2018,2027))),['1','2','3'],['00'],list(map(str,range(1,17)))]
 values={};records=[]
 for (y,s,county,g),v in zip(product(*keys),j['value'],strict=True):
  assert type(v)==int and v>=0
  values[y,s,int(g)]=v
  row=dict(obs_id=f'EST_{y}_{s}_{int(g):02}',iso3='EST',year=int(y),sex=cats[1]['label'][s],group_id=g,category=cats[3]['label'][g],parent='4' if 5<=int(g)<=15 else ('1' if g!='1' else None),level='aggregate' if g in ('1','4') else 'category',unit='persons',value=v)
  records.append((row,'EST_RV0222U','/'.join((y,s,county,g)),s+'_'+g,y))
 for y in keys[0]:
  for g in range(1,17):assert values[y,'1',g]==values[y,'2',g]+values[y,'3',g]
  for s in keys[1]:assert values[y,s,1]==sum(values[y,s,g] for g in [2,3,4,16])
 src=source('EST_RV0222U',read(mf)['title'],'Statistics Estonia',None,r,'Statistics Estonia, RV0222U, national level. '+r['url'])
 yield release(out,'est_ethnicity','nationalities','comparison','Estonia by ethnic nationality and sex','Estonia','1 January 2018–2026','Ethnic nationality is distinct from citizenship. Use groups 2, 3, 4 and 16 for totals. Children of 4 are selected subgroups only. Never combine total and sex components. Do not map these codes to Soviet census categories.',[src],dict(capture=sha(f),metadata=sha(mf)),records,'year, sex and ethnic nationality')

 f=raw/'rus2010.json'
 tab=read(f)
 assert len(tab['rows'])==198
 records=[]
 for idx,(n,cat,nested,total,urban,rural) in enumerate(tab['rows'],6):
  assert idx==n
  if urban is not None and rural is not None:assert urban+rural==total
  if not nested:parent=str(n)
  for basis,val in zip(['total','urban','rural'],[total,urban,rural]):
   row=dict(obs_id=f'RUS_2010_{n:03}_{basis}',iso3='RUS',year=2010,category=cat,row_id=n,level='subgroup' if nested else ('aggregate' if n<8 else 'main'),parent=parent if nested else None,reference=basis,unit='persons',value=val)
   records.append((row,'RUS_2010',f'table/{n}/{basis}',str(n)+'_'+basis,'2010'))
 for j in (3,4,5):
  assert tab['rows'][0][j]==tab['rows'][1][j]+tab['rows'][-1][j]
 assert sum(r[3] for r in tab['rows'][2:-1] if not r[2])==tab['rows'][1][3]
 src=source('RUS_2010','Национальный состав населения Российской Федерации','Demoscope Weekly, citing Rosstat',None,dict(url=tab['url'],time=tab['access_date']),tab['source']+' '+tab['url'])
 src['title_en']='Russian Federation, ethnic composition'
 yield release(out,'rus_ethnicity_2010','nationalities','russia','Russian census by ethnic nationality and residence','Russian Federation','2010 census','Secondary extract via Demoscope. First row numbered 6. Exclude indented subgroups and aggregates when summing. Row 203 includes nonresponse. Six blank component cells retained as missing. Total already includes urban and rural. No original workbook or direct Rosstat download verified.',[src],dict(extract=sha(f)),records,'ethnic category and residence grouping')

 f=raw/'rus2021.json';tab=read(f);records=[]
 assert len(tab['rows'])==43
 assert tab['rows'][0][2]+tab['rows'][1][2]==tab['rows'][2][2]
 for n,(rank,cat,val,old) in enumerate(tab['rows'],1):
  if n>3:assert int(rank)==n-3
  row=dict(obs_id=f'RUS_2021_{n:02}',iso3='RUS',year=2021,category=cat,row_id=n,level='aggregate' if n<=3 else 'selected group',unit='persons',value=val)
  records.append((row,'RUS_2021',f'selection/{n}/2021',str(n),'2021'))
 src=source('RUS_2021','Национальный состав России','Statdata.ru',None,dict(url=tab['url'],time=tab['access_date']),'Statdata.ru, census 2020 conducted in 2021, secondary compilation citing Wikipedia. '+tab['url'])
 src['title_en']='Russian Federation, selected census counts'
 yield release(out,'rus_ethnicity_2021','nationalities','russia','Russia, selected ethnic nationality counts','Russian Federation as reported by source','2021 census','Provisional secondary extraction. No official workbook verified. Rows 1–3 are stated nationality, unspecified and total. Rows 4–43 are selected categories. No harmonization of boundaries, nonresponse or category definitions with 2010. Exclude historical comparison columns. The secondary Russian ethnic group comparator differs by one person from Demoscope.',[src],dict(extract=sha(f)),records,'selected ethnic category')

def partner_trade(out):
 from expand_fetch import trade_years
 ref,info=capture('partners')
 partners={x['id']:x for x in read(ref)['results']}
 inputs=dict(partners=sha(ref))
 records=[];sources=[];years=[];absent=[]
 for y in range(1996,2026):
  f,r=capture('partners'+str(y))
  j=json.loads(f.read_bytes(),parse_float=str)
  assert not j.get('error') and j['count']==len(j['data'])<500
  inputs['year'+str(y)]=sha(f)
  if not j['data']:
   absent.append(y)
   continue
  years.append(y)
  ed='COMTRADE_'+str(y)
  src=source(ed,'UN Comtrade, Russia, total merchandise by partner','United Nations Statistics Division',None,r,f'UN Comtrade, annual HS merchandise, Russian Federation, {y}. Primary value. '+r['url'])
  src['metadata_url']=info['url']
  sources.append(src)
  key={}
  for v in j['data']:
   partner=v['partnerCode'];flow=v['flowCode'];dest=partners[partner]
   assert v['reporterCode']==643 and v['refYear']==y and v['cmdCode']=='TOTAL' and flow in ('M','X') and v['partner2Code']==0 and v['motCode']==0 and v['customsCode']=='C00'
   val=v['primaryValue']
   assert val is not None and Decimal(str(val))>=0
   key[partner,flow]=val
   uid=f'{partner:03}_{flow}'
   row=dict(obs_id=f'{y}_{uid}',year=y,iso3='RUS',group_id=str(partner),category=dest['text'],level='world' if partner==0 else ('group' if dest.get('isGroup') else 'partner'),measure='imports' if flow=='M' else 'exports',reference=v['classificationCode'],unit='current USD',value=val,source_flag='reported' if v['isReported'] else 'not flagged reported')
   records.append((row,ed,f'643/{y}/{partner}/{flow}/TOTAL/primaryValue',uid,str(y)))
  assert (0,'X') in key and (0,'M') in key and len(key)==j['count']
  if y in trade_years:
   t,_=capture('trade'+str(y))
   for row in json.loads(t.read_bytes(),parse_float=str)['data']:
    assert key[row['partnerCode'],row['flowCode']]==row['primaryValue']
 assert years==list(range(1996,2022)) and absent==[2022,2023,2024,2025],(years,absent)
 yield release(out,'rus_trade_partners','trade','russia','Russian merchandise flows by partner','Russian Federation, reporter 643','1996–2021','UN Comtrade annual HS total, primary value. World code 0 overlaps partners. Group and special areas may overlap. Retain reporting flags and HS revisions. No zero filling or mirror substitution. The queries returned no rows for 2022–2025. Absent partner flows are unknown.',sources,inputs,records,'reporter year, flow and partner code')

