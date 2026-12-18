"""Vintage-preserving historical extraction. Inputs remain in the private store."""
from panel_regions import check,finish
from panel_fetch import raw,root
from expand_pack import defs,release,sha,read,csvfile,source,save
from decimal import Decimal as D
import re,sys,csv
from bs4 import BeautifulSoup
def page(k):
 return BeautifulSoup((raw/('year1990.html' if k==435 else f'node{k}.html')).read_bytes(),'html.parser')
def cells(t):
 return [[' '.join(td.get_text(' ',strip=True).replace('\xad','').split()) for td in tr.find_all(['th','td'])] for tr in t.select('tr')]

books={'S46':('Народное хозяйство РСФСР в 1961 году','Госстатиздат ЦСУ СССР',1962),
'S47':('Народное хозяйство РСФСР в 1970 году','Статистика',1971),
'S48':('Народное хозяйство СССР в 1980 году','Финансы и статистика',1981),
'1987':('Народное хозяйство СССР за 70 лет','Финансы и статистика',1987),
'1990':('Народное хозяйство СССР в 1990 г.','Финансы и статистика',1991)}
dates={'1926':'17 December census','1939':'17 January census','1959':'15 January census','1970':'15 January census','1979':'17 January census','1989':'12 January census'}
def prepare(out):
 summaries=[]
 def publish(key,domain,book,chapter,title,area,period,notes,records):
  fname=book+'.pdf' if not chapter else 'year1990.html' if chapter==435 else f'node{chapter}.html'
  ref=check(fname)
  edition='IST_'+book+'_'+str(chapter or 'scan')
  src=source(edition,*[books[book][0],books[book][1],books[book][2]],ref,books[book][0]+'. Moscow, '+str(books[book][2])+'. '+ref['url'])
  src['title_en']=title
  pins=dict(capture=ref['sha256'],script=sha(__import__('pathlib').Path(__file__)))
  if not chapter:pins['entry']=sha(raw/(book+'.txt'))
  if book=='S48':pins['labels']=sha(root.parent/'page36.csv')
  rows=[]
  for loc,yr,place,measure,unit,v,basis,flag in records:
   value=v.replace(' ','').replace(',','.').lstrip('+').rstrip('.') if not flag else None
   if value is not None:assert D(value).is_finite()
   row=dict(obs_id=loc.replace('/','_'),period=yr,territory=place,measure=measure,unit=unit,value=value,raw_value=v,reference=basis,source_flag=flag)
   rows.append((row,edition,loc,place+'_'+measure,yr))
  summary=release(out,key,domain,'soviet',title,area,period,notes+' Provisional extraction. Do not splice editions. Locators use one-based table rows and columns including headers, or printed pages for visual entries.',[src],pins,rows,'territory, measure and printed period in this edition')
  d=out/key
  cov=d/'metadata/coverage.csv'
  save(cov,cov.read_text(encoding='utf8').replace('No source value. No imputation.','See source_flag and raw_value.'))
  summaries.append(finish(d,summary,[]))
 vintage={}
 for k,pg in [('S46',71),('S47',11)]:
  rows=[]
  for i,line in enumerate((raw/(k+'.txt')).read_text(encoding='utf-8-sig').splitlines(),1):
   yr,*vs=line.split()
   basis=dates.get(yr,'1 July estimate' if yr=='1971-07' else '1 January estimate')
   if yr=='1913':basis='unspecified' if k=='S46' else 'year end'
   assert D(vs[0])==D(vs[1])+D(vs[2]) and D(vs[3])+D(vs[4])==100
   vintage[k,yr]=vs
   for j,(measure,val) in enumerate(zip(['Total','Urban','Rural','Urban share','Rural share'],vs,strict=True),1):
    rows.append((f'p{pg}/r{i:02}/v{j}',yr,'РСФСР',measure,'million persons' if j<=3 else 'percent',val,basis,None))
  note='The 1959 urban and rural estimates refer to midyear administrative boundaries.' if k=='S46' else 'The publication states that 1960–1969 start-year figures were revised using the 1970 census. Two distinct dates in 1971.'
  publish('rsfsr_population_'+str(books[k][2]-1),'demography',k,None,'RSFSR population by residence, '+str(books[k][2]-1)+' edition','RSFSR','1913–'+str(books[k][2])+' selected dates',note,rows)
 diffs=[]
 for k,y in vintage:
  if k=='S46' and ('S47',y) in vintage:
   a,b=vintage[k,y],vintage['S47',y]
   for i,m in enumerate(['Total','Urban','Rural']):
    diffs.append(dict(year=y,measure=m,edition_1961=a[i],edition_1970=b[i],delta_million=D(b[i])-D(a[i])))
 csvfile(out/'rsfsr_revisions.csv',diffs)
 with (root.parent/'page36.csv').open(encoding='utf8') as f:pilot=list(csv.DictReader(f))
 assert len(pilot)==16
 table=[s.split() for s in (raw/'S48.txt').read_text(encoding='utf8').splitlines()]
 rows=[]
 for j,yr in enumerate(['1940','1959','1966','1970','1979','1981']):
  assert sum(int(r[j]) for r in table[1:])==int(table[0][j]),yr
  for i,(r,lab) in enumerate(zip(table,pilot,strict=True)):
   if yr=='1979':assert r[j]==lab[yr]
   rows.append((f'p10/r{i+1:02}/v{j+1}',yr,lab['name_ru'],'Population','thousand persons',r[j],dates.get(yr,'1 January'),None))
 publish('ussr_population_1980','demography','S48',None,'Union republic population, 1980 edition','USSR and republics','1940–1981 selected dates','Printed pages 7 and 10. Label order visually aligned with the pilot. All 1979 cells agree on census date and values. This is a common census source.',rows)
 for node,tableids,key,title in [(9300,[1,2,3],'ussr_residence_1987','Republic population by residence'),(443,[1],'ussr_population_1990','Republic population, 1990 edition'),(9271,[2],'ussr_power_republic','Electricity production by republic')]:
  rows=[];values={}
  ts=page(node).select('table')
  for n in tableids:
   a=cells(ts[n]);dates_in=a[-17][-len(a[-1][1:]):]
   for ri,r in enumerate(a[-16:],len(a)-15):
    name=r[0]
    measure='Electricity generation' if node==9271 else ['Total','Urban','Rural'][n-1]
    for j,(yr,v) in enumerate(zip(dates_in,r[1:],strict=True),2):
     if 'план' in yr:continue
     assert re.fullmatch(r'\d{4}',yr),yr
     flag='conflict with republic sum and earlier yearbook' if node==443 and name=='СССР' and yr=='1989' else None
     values[name,measure,yr]=D(v.replace(' ','').replace(',','.').rstrip('.'))
     rows.append((f't{n+1}/r{ri:02}/c{j}',yr,name,measure,'billion kWh' if node==9271 else 'thousand persons',v,'annual' if node==9271 else dates.get(yr,'1 January'),flag))
  if node==9300:
   for (name,m,yr),v in values.items():
    if m=='Total':assert v==values[name,'Urban',yr]+values[name,'Rural',yr]
    if name=='СССР':assert v==sum(x for (p,u,t),x in values.items() if p!=name and u==m and t==yr)
  if node==443:
   for yr in dates_in:
    gap=values['СССР','Total',yr]-sum(v for (p,m,y),v in values.items() if p!='СССР' and y==yr)
    assert gap==(-20000 if yr=='1989' else 0)
  notes={9300:'Retrospective geographies. The 1913 estimates predate the Union. A trailing point in the Georgian 1913 urban token is stripped for numeric parsing. All residence totals checked.',443:'1989 online aggregate reads 266731 against 286731 thousand in the component sum. Analytic aggregate is missing. Original token retained.',9271:'Exclude the 1987 plan. Rounded levels.'}
  publish(key,'industry' if node==9271 else 'demography','1990' if node==443 else '1987',node,title,'USSR and republics',', '.join(y for y in dates_in if 'план' not in y),notes[node],rows)
 for node,offset,title,key,theme,labels,units in [
 (9271,0,'Generation and installed capacity','ussr_electricity','industry',['Capacity','Generation','Hydro capacity','Hydro generation'],['million kW','billion kWh']*2),
 (9272,0,'Metallurgical production','ussr_metals','industry',['Pig iron','Steel','Finished rolled products','Steel pipes mass','Steel pipes length'],['million tonnes']*4+['million metres']),
 (9291,3,'Passenger transport by mode','ussr_passengers','transport',['All','Rail','Sea','River','Bus','Air'],['billion passenger km']*6)]:
  rows=[]
  for ri,r in enumerate(cells(page(node).select('table')[offset])[2:],3):
   if 'план' in r[0]:continue
   for j,(label,u,v) in enumerate(zip(labels,units,r[1:],strict=True),2):
    rows.append((f't{offset+1}/r{ri}/c{j}',r[0],'СССР',label,u,v,'annual','source ellipsis' if v=='…' else None))
  publish(key,theme,'1987',node,title,'USSR','1940, 1960, 1970, 1980, 1985, 1986','Selected benchmark years. Planned figures excluded. A total overlaps components.',rows)
 rows=[]
 for ri,r in enumerate(cells(page(499).select('table')[0])[1:],2):
  for n in (0,4):
   if not r[n]:continue
   v=[int(z.replace(' ','')) for z in r[n+1:n+4]]
   assert v[0]-v[1]==v[2]
   for j,typ in enumerate(['Exports','Imports','Balance'],1):
    rows.append((f't1/r{ri}/c{n+j+1}',r[n],'СССР',typ,'million current rubles',r[n+j],'annual',None))
 publish('ussr_trade_1990','trade','1990',499,'External trade and balance, 1990 edition','USSR','1980 and 1985–1990','Printed balance equals exports minus imports. Keep separate from the 1989 publication.',rows)
 a=cells(page(435).select('table')[0]);rows=[]
 for i,measure,u in [(1,'Gross national product','billion current rubles'),(3,'National income produced','billion current rubles'),(15,'Housing commissioned','million square metres'),(16,'Freight dispatched','billion tonnes'),(17,'Passenger turnover','billion passenger km'),(20,'Household money income','billion rubles'),(23,'State and cooperative retail sales','billion current rubles'),(25,'Trade turnover','billion current rubles')]:
  for j,(yr,v) in enumerate(zip(a[0][1:],a[i][1:],strict=True),2):
   rows.append((f't1/r{i+1}/c{j}',yr,'СССР',measure,u,v,'annual',None))
 publish('ussr_accounts_1990','economy','1990',435,'Selected headline statistics, 1990 edition','USSR','1980 and 1985–1990','Public transport measures. Nominal values. Later editions differ from the 1989 pocket yearbook.',rows)
 csvfile(out/'historical.csv',summaries)
if __name__=='__main__':
 assert re.fullmatch('[a-z][a-z0-9_]+',sys.argv[1])
 out=root/sys.argv[1]
 out.mkdir()
 prepare(out)
