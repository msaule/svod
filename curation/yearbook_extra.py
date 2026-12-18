"""Additional yearbook cells preserved by edition and original HTML cell."""
from vintage_build import page,cells,books,root,check,finish,defs,source,release,sha,csvfile
from pathlib import Path
from decimal import Decimal as D
import re,sys
if not __debug__:raise RuntimeError("Assertions required")
folder=root.parent/'yearbooks'
defs.update(territory='Source label, including any printed footnote marker',reference='Reference period or institutional body',level='Table-specific geographic or institutional role. Rows overlap.',source_flag='Blank, symbol, malformed token or inconsistent row. Raw field retained.',raw_value='Original transcription with normalized whitespace. Missing if empty.',row_id='One-based HTML table row including headers',unit='Printed unit in English')
def number(x):
 s=re.sub(r' *\[\d+\]$','',x).replace(' ','').replace(',','.')
 return D(s) if re.fullmatch(r'\d+(?:\.\d+)?',s) else None
def build(out):
 out.mkdir(parents=True)
 catalog=[];issues=[]
 for node in (9300,443):
  book='1987' if node==9300 else '1990'
  doc=page(node)
  rec=check(f'node{node}.html')
  edition='IST_'+book+'_'+str(node)
  russian,publisher,year=books[book]
  def publish(k,domain,title,scope,span,method):
   src=source(edition,russian,publisher,year,rec,russian+'. Moscow, '+str(year)+'. Istmat HTML transcription. '+rec['url'])
   src['title_en']=title
   item=release(out,k,domain,'soviet',title,scope,span,method+' Online transcription. Coordinates count HTML tables, rows and physical cells from one, including headers. Source anomalies require scan review. No imputation.',[src],dict(capture=rec['sha256'],builder=sha(Path(__file__))),obs,'source table, printed geography row, year and measure')
   catalog.append(finish(out/k,item,[]))
  def add(t,n,j,y,name,level,measure,unit,ref,reason=''):
   tok=rows[n-1][j-1]
   v=number(tok)
   flag=('blank' if not tok else 'dash' if tok=='-' else 'malformed token') if v is None else reason
   oid=f't{t:02}_r{n:03}_c{j:02}'
   loc=f'node {node} / table {t} / row {n} / cell {j}'
   row=dict(obs_id=oid,year=y,territory=name,level=level,measure=measure,unit=unit,value=None if flag else v,raw_value=tok or None,row_id=n,reference=ref,source_flag=flag or None)
   if flag:issues.append(dict(node=node,obs_id=oid,territory=name,measure=measure,raw=tok,reason=flag))
   obs.append((row,edition,loc,f't{t}_r{n}_c{j}',str(y)))
  def table(i):return cells(doc.select('table')[i-1])
  if node==9300:
   obs=[]
   for t,sex in [(9,'Male population'),(10,'Female population')]:
    rows=table(t)
    assert rows[1]==['1940','1959','1970','1979','1987']
    for n,r in enumerate(rows[2:],3):
     for j,y in enumerate(rows[1],2):add(t,n,j,int(y),r[0],'union' if n==3 else 'republic',sex,'thousand persons','Yearbook benchmark')
   publish('su_sex_1987','demography','Male and female population by republic','USSR and 15 republics','1940, 1959, 1970, 1979, 1987','Tables 9 and 10. Census and annual benchmarks. Do not add the union to its components.')
   obs=[]
   for t,yr,body in [(14,1985,'Republic Supreme Soviets'),(15,1987,'Local Soviets'),(16,1985,'Autonomous republic Supreme Soviets')]:
    rows=table(t)
    group=''
    for n,r in enumerate(rows[1:],2):
     if len(r)==1:group=r[0];continue
     if n==2:continue
     assert len(r)==4
     lev='autonomous republic' if t==16 else 'union' if n==3 else 'republic'
     a,b,c=map(number,r[1:])
     mismatch=a and b and c and abs(100*b/a-c)>D('0.051')
     for j,m in enumerate(['All deputies','Women deputies','Share of women'],2):
      add(t,n,j,yr,r[0],lev,m,'percent' if j==4 else 'deputies',body+(' / '+group if group else ''),'share differs from counts' if mismatch and j==4 else '')
   publish('su_deputies_1987','representation','Women and total deputies in Soviet councils','Republic, autonomous republic and local councils','1985, 1987','Tables 14–16. Different institutions and election years. No claims about political competition. Shares checked against counts within 0.051 percentage points.')
  else:
   obs=[];rows=table(7)
   for n,r in enumerate(rows[2:],3):
    assert len(r)==6
    for j,m in enumerate(['All pensioners','Old age','Disability','Survivors','Pensioners per thousand residents'],2):
     add(7,n,j,1991,r[0],'union' if n==3 else 'republic',m,'per thousand residents' if j==6 else 'thousand persons','Start of 1991')
   publish('su_pensions_1991','social protection','Pensioners by republic and benefit type','USSR and 15 republics','Start of 1991','Table 7. Selected categories do not exhaust total pensioners. The final column is a rate.')
  obs=[]
  t,y=(24,1987) if node==9300 else (3,1991)
  table_html=doc.select('table')[t-1]
  rows=table(t)
  fields=[('Area','thousand square kilometres'),('Total population','thousand persons'),('Urban population','thousand persons'),('Rural population','thousand persons'),('Urban share','percent'),('Rural share','percent'),('Density','persons per square kilometre')]
  for n,r in enumerate(rows[2:],3):
   if len(r)==1:
    assert r[0]=='в том числе:'
    continue
   assert len(r) in (6,8)
   shared=bool(table_html.select('tr')[n-1].select('[rowspan="2"]'))
   if len(r)==6:assert table_html.select('tr')[n-2].select('[rowspan="2"]')
   offset=1 if len(r)==6 else 2
   a,b,c,u,v=map(number,r[offset:offset+5])
   conflict=all(x is not None for x in (a,b,c)) and abs(a-b-c)>D('1.5')
   shares=all(x is not None for x in (u,v)) and abs(u+v-100)>D('.11')
   if a and b and u and abs(b-a*u/100)>D('1')+a*D('0.0005'):shares=True
   for j in range(2,len(r)+1):
    ix=j-2+int(len(r)==6)
    measure,unit=fields[ix]
    reason=''
    if ix in (1,2,3) and conflict:reason='population components conflict'
    if ix in (4,5) and (shares or conflict):reason='population shares require review'
    if ix in (0,6) and shared:reason='cell spans two territories'
    add(t,n,j,y,r[0],'union' if n==3 else 'source row',measure,unit,'1 January',reason)
  publish(f'su_territories_{y}','demography','Territory, population and urbanization, '+str(y),'Union, republics, nested administrative areas and selected cities','1 January '+str(y),'Table '+str(t)+'. Overlapping geographies. Do not sum or assume stable borders. Shared area and density tokens appear once and are excluded from single-area analysis. Conflicting component counts and suspect shares are retained in raw_value. No inference from dashes.')
 csvfile(out/'catalog.csv',catalog)
 csvfile(out/'issues.csv',issues)
if __name__=='__main__':
 assert re.fullmatch('run_[a-z]+',sys.argv[1])
 build(folder/sys.argv[1])
