from expand_pack import *
from collections import defaultdict
def tables(s):
 return [[[c.strip() for c in l.strip('|').split('|')] for l in t.splitlines() if l.startswith('|')] for t in s.split('### ')[1:]]
def population(out):
 f=private/'submission-8744f3f9/USSR_Population_Russian_English.md'
 assert sha(f)=='8744f3f966a8a82069d0f3f0e04299656128a04e9752b7bf66876d14d9a691d4'
 a,b=map(tables,f.read_text(encoding='utf8').split('## Part II'))
 assert len(a)==len(b)==10
 for x,y in zip(a,b):
  for u,v in zip(x[2:],y[2:],strict=True):assert [s.replace(',','.') for s in u[1:]]==v[1:]
 scan=private/'captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e'
 receipt=read(scan/'record.json')
 assert receipt['sha256']==sha(scan/'capture.pdf')
 src=source('S01_1989','СССР в цифрах в 1989 году','Финансы и статистика',1990,dict(url=receipt['url'],time=receipt['retrieved_utc']),'СССР в цифрах в 1989 году. Moscow, 1990, pp. 35–43. '+receipt['url'])
 src['title_en']='USSR in figures, population'
 inputs=dict(capture=receipt['sha256'],transcription=sha(f))
 # Page 36 remains the previously verified pilot. Do not duplicate it.
 assert [r for r in csv.reader((private/'page36.csv').read_text(encoding='utf8').splitlines())][1:]==a[1][2:]
 dates=['1979-01-17','1989-01-12','1990-01-01']
 panels=defaultdict(list)
 def add(key,t,i,j,period,measure,unit,level,ref,par=None):
  page=min(35+t,43)
  val=b[t][i+1][j].removesuffix('²')
  assert Decimal(val).is_finite()
  base=f'p{page}_t{t:02}_r{i:03}'
  row=dict(obs_id=base+f'_c{j}',period=period,label_ru=a[t][i+1][0],label_en=b[t][i+1][0],measure=measure,unit=unit,value=val,level=level,parent=par,reference=ref,page=page,row_id=i)
  panels[key].append((row,'S01_1989',f'p{page}/table{t+1}/row{i}/value{j}',base+'_'+measure,period))
 for i in [1,2,3,5,6,8,9,11,12]:
  for j,d in enumerate(dates,1):
   pct=i in [5,6,11,12]
   add('population_mix',0,i,j,d,'Share' if pct else 'Population','percent' if pct else 'million persons','total' if i==1 else ('residence' if i<7 else 'sex'),'census, present' if j<3 else 'year start')
 for i in [1,*range(3,19),20,21,22]:
  for j in range(1,5):
   add('age',2,i,j,dates[(j-1)%2],'Share' if j>2 else 'Resident population','percent' if j>2 else 'thousand persons','total' if i==1 else ('age' if i<19 else 'working age breakdown'),'permanent resident census')
 for j in (1,2):assert sum(int(r[j]) for r in a[2][4:20])==int(a[2][2][j])
 for t in range(3,8):
  for i in range(1,len(a[t])-1):
   sub=t==6 and i>1
   level='total' if t==3 and i==1 else ('subtotal' if t==6 and i==1 else ('subgroup' if sub else 'category'))
   for j,measure in enumerate(['Population','Own ethnic language native','Russian as second language','Other second language'],1):
    add('nationalities',t,i,j,'1989-01-12',measure,'thousand persons' if j==1 else 'percent of group',level,'census','p41_t06_r001_c1' if sub else None)
 rows=panels['nationalities']
 assert sum(Decimal(r[0]['value']) for r in rows if r[0]['measure']=='Population' and r[0]['level'] in ['category','subgroup'])==285743
 for i in range(1,11):
  for j,measure in enumerate(['Birth rate','Death rate','Natural increase','Infant mortality'],1):
   add('vital_rates',8,i,j,a[8][i+1][0],measure,'per 1000 births' if j==4 else 'per 1000 population','union','year')
  for j,measure in enumerate(['All','Men','Women'],1):
   add('life_expectancy',9,i,j,a[9][i+1][0],measure,'years','union','life expectancy at birth, published period')
 specs={'population_mix':('Population by residence and sex','1979, 1989 and 1990','Shares and counts overlap. Only the two census totals have the present-population footnote.'),
 'age':('Permanent population by age','1979 and 1989','Includes unknown age. Working-age classes overlap individual ages. Printed shares retained.'),
 'nationalities':('Ethnic nationality and language','1989','Self-reported nationality, parents reported for children. Other includes unspecified. The northern peoples subtotal overlaps its 26 children. Language shares are not additive.'),
 'vital_rates':('Vital rates','1980–1989','Infant deaths use births as denominator.'),
 'life_expectancy':('Life expectancy at birth','1978–1979 to 1988','Periods overlap. Keep the printed single and paired years separate.')}
 assert sum(map(len,panels.values()))+48==749
 for k,rows in panels.items():
  title,period,note=specs[k]
  yield release(out,'ussr_'+k,'nationalities' if k=='nationalities' else 'demography','soviet',title,'USSR',period,note+' Russian and English cells checked for agreement. Full independent source review pending. Table numbers follow the submitted document from 1. Row numbers include section labels.',[src],inputs,rows,'source category, measure and period')

notes={
'economy':'Current-price gross national product and Soviet material accounts are different concepts. Capital investment uses construction cost estimates at 1 January 1984 prices. Do not deflate or splice series without a separate method.',
'trade':'Turnover combines flows at current prices. It is neither the balance nor a breakout by partner.',
'industry':'Physical outputs. Rolled metal includes finished output. Oil includes condensate. Both pipe series describe the same product.',
'education':'Beginning of school year. Total includes workplace retraining and other forms of learning. Do not interpret as unique university students.',
'healthcare':'End of year. Doctor count includes dental practitioners. Densities are per 10,000 rather than per 1,000.',
'housing':'Commissioned area, not stock. Selected annual rows only. The 1989 verification exclusion on printed page 7 applies.',
'labor':'Employment shares exclude students. Pay covers workers and employees. Wage rows are selected sectors only and do not describe household income.',
'consumption':'Food per person per year. The two last meat figures include lard and offal. Fruit series uses the printed conversion to fresh units. Eggs are counts.',
'transport':'Public transport freight dispatched. Gas conversion is 1250 cubic meters per tonne. Mode totals may differ by rounding. No distance weighting.',
'environment':'Annual averages and a single year overlap. State investment is in comparable prices, with selected components. Capacity refers to commissioning.',
'agriculture':'All farms on January 1. Cows are part of cattle.'}
def book(ch):
 f,r=capture(ch,'pdf')
 src=source('USSR_'+ch,'СССР в цифрах в 1989 году','Финансы и статистика',1990,r,'СССР в цифрах в 1989 году. Москва, 1990. '+r['url'])
 src['title_en']='USSR in figures, 1989. Chapter '+ch
 return src,sha(f)
def history(out):
 standard='1980 1985 1986 1987 1988 1989'
 years=dict(standard=standard,end=standard,academic='1980/81 1985/86 1986/87 1987/88 1988/89 1989/90',employment='1980 1985 1987 1988 1989',january='1981 1986 1987 1988 1989 1990',average='1976-1980 1981-1985 1986-1989 1989')
 data=defaultdict(list);chapters=defaultdict(dict);pins=defaultdict(dict)
 f=root/'series.txt'
 for chunk in f.read_text(encoding='utf-8-sig').strip().split('@'):
  header,*rows=chunk.strip().splitlines()
  k,ch,page,pdf,basis,unit=header.split()
  src,pin=book(ch)
  chapters[k][ch]=src
  pins[k][ch]=pin
  for line in rows:
   code,ru,en,values,*units=line.split('|')
   for date,val in zip(years[basis].split(),values.split(),strict=True):
    row=dict(obs_id=code+'_'+date.replace('/','_'),series=code,label_ru=ru,measure=en,period=date,reference=('annual average' if '-' in date else 'single year') if basis=='average' else {'january':'1 January','academic':'school year start','end':'year end'}.get(basis,'calendar year'),unit=(units or [unit])[0].replace('_',' '),value=val,page=int(page))
    data[k].append((row,src['edition_id'],f'pdf{pdf}/p{page}/{ru}/{row["unit"]}/{date}',code,date))
 for k,records in data.items():
  dates=sorted(set(r[-1] for r in records))
  if k in ['education','housing','labor']:
   for d in dates:
    values=[Decimal(r[0]['value']) for r in records if r[-1]==d and not r[0]['series'].startswith('wage')]
    if k=='labor':
     if values:assert sum(values)==100
    else:assert abs(sum(values[1:])-values[0])<=Decimal('0.2'),(k,d,values)
  if k=='housing':chapters[k]['pokazateli'],pins[k]['pokazateli']=book('pokazateli')
  yield release(out,'ussr_'+k,k,'soviet','USSR, '+k,'USSR',', '.join(dates),notes[k]+' Selected printed series. Russian labels are abridged. Single visual transcription pending independent review.',list(chapters[k].values()),dict(pins[k],entry=sha(f)),records,'series and printed period')
 f=root/'republics.txt'
 names=private/'submission-8744f3f9/USSR_Population_Russian_English.md'
 a,b=map(tables,names.read_text(encoding='utf8').split('## Part II'))
 series=[('grain','Grain harvest after processing','thousand tonnes','apk',239,17),('yield','Grain yield after processing','centners per hectare','apk',240,18),('output','Industrial output volume','index 1985=100','prom',204,5)]
 cells=f.read_text(encoding='utf-8-sig').strip().splitlines()
 assert len(cells)==16
 for col,(k,title,u,ch,page,pdf) in enumerate(series):
  src,pin=book(ch);records=[]
  for n,line in enumerate(cells):
   for y,val in zip(range(1986,1990),line.split('|')[col].split(),strict=True):
    row=dict(obs_id=f'r{n:02}_{y}',row_id=n+1,label_ru=a[1][n+2][0],label_en=b[1][n+2][0],level='union' if not n else 'republic',year=y,measure=title,unit=u,value=val,page=page)
    records.append((row,src['edition_id'],f'pdf{pdf}/p{page}/row{n+1}/{y}',f'r{n:02}',str(y)))
  if k=='grain':
   for y in range(1986,1990):
    x=[int(r[0]['value']) for r in records if r[-1]==str(y)]
    assert x[0]==sum(x[1:])
  yield release(out,'ussr_republic_'+k,'industry' if k=='output' else 'agriculture','soviet',title,'USSR and 15 union republics','1986–1989','Rows in printed order, same edition label alignment with page 36. Do not add the union to its members. Never sum indices or yields. Single visual transcription pending independent review.',[src],dict(capture=pin,entry=sha(f),labels=sha(names)),records,'printed territory and year')

def foreign(out):
 f=raw/'external1989.json'
 tab=read(f)
 src=source('EXT_1989',tab['source'],'Финансы и статистика',1990,dict(url=tab['url'],time=tab['access_date']),'Внешние экономические связи СССР в 1989 г. Москва, 1990. Tables I and V. '+tab['url'])
 src['title_en']='USSR external economic relations, 1989'
 records=[]
 for date,total,export,imports in tab['annual']:
  assert Decimal(total)==Decimal(export)+Decimal(imports)
  for k,v in zip(['turnover','exports','imports'],[total,export,imports]):
   row=dict(obs_id=date+'_'+k,year=int(date),measure=k,unit='billion current rubles',value=v,page=5)
   records.append((row,src['edition_id'],f'I/{date}/{k}',k,date))
 assert len(records)==114
 yield release(out,'ussr_foreign_flows','trade','soviet','Foreign trade by flow','USSR','1938, 1946, 1950, 1955–1989','Table I, provisional browser text extraction. Gaps before 1955. Turnover includes both flows. The specialized volume gives 140.9 for 1989 versus 140.4 in the general yearbook. Preserve separately. Cross-table differences require visual review.',[src],dict(extract=sha(f)),records,'year and flow')
 records=[]
 for n in range(0,len(tab['selected']),3):
  block=tab['selected'][n:n+3]
  assert len(set(r[1] for r in block))==1 and [r[2] for r in block]==['Оборот','Экспорт','Импорт']
  for j,date in enumerate([1988,1989],3):
   assert Decimal(block[0][j])==Decimal(block[1][j])+Decimal(block[2][j])
   for i,k in enumerate(['turnover','exports','imports']):
    line,name=block[i][:2]
    uid=f'p{n//3:02}_{k}'
    row=dict(obs_id=f'{date}_{uid}',year=date,category=name,level='world' if not n else 'partner',measure=k,unit='million rubles',value=block[i][j])
    records.append((row,src['edition_id'],f'V/{name}/{k}/{date}/text{line}',uid,str(date)))
 assert len(records)==492
 yield release(out,'ussr_trade_partners','trade','soviet','Soviet trade by partner and flow','USSR, world total and 81 selected partners','1988–1989','Table V. Preliminary browser PDF text. Selected complete triples only, excluding two uncertain zero entries. Preserve historical territories and both German states. World is not the sum of this selection. Table V 1989 export total 68741.6 million differs from the rounded Table I series. Do not combine.',[src],dict(extract=sha(f)),records,'partner, year and flow')

