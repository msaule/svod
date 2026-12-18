from library_evidence import base,read,write,sha,dest,receipt,json
from decimal import Decimal
ref=base/'reference'
pdf=ref/'trade.pdf'
r=ref/'trade.pdf.receipt'
receipt(r,json.loads(r.read_bytes()),sha(pdf),pdf.stat().st_size)
assert sha(pdf)=='d3317be1c6492ebd2c1afa3bfcea58fb4393dcc2a64a7de1463f11d17696012d'
nums=(ref/'trade-tenths.txt').read_text(encoding='utf-8-sig').splitlines()
flows=read(dest/'data/ussr_foreign_flows/data/observations.csv')
partners=read(dest/'data/ussr_trade_partners/data/observations.csv')
prior={(int(r['year']),r.get('category',''),r['measure']):r for r in flows+partners}
categories=[r['category'] for r in partners if r['year']=='1988' and r['measure']=='turnover']
assert len(categories)==82
categories.insert(36,'Йеменская Арабская Республика')
categories.insert(47,'Саудовская Аравия')
def record(year,k,page,row,values):
 assert len(values)==3 and values[0]==values[1]+values[2],(k,page,row,year,values)
 for tag,n in zip(['turnover','exports','imports'],values):
  old=prior.pop((year,k,tag),None)
  v=Decimal(n)/10
  if old is not None and Decimal(old['value'])!=v:print('mismatch',old['obs_id'],k,tag,old['value'],v)
  results.append(dict(obs_id=old['obs_id'] if old else '',printed_page=page,pdf_page=page-1,block=row,year=year,category=k,measure=tag,unit='million current rubles' if k else 'billion current rubles',printed=str(v),comparison='added' if not old else 'match' if Decimal(old['value'])==v else 'mismatch'))
results=[]
for i,year in enumerate([1938,1946,1950,*range(1955,1990)]):record(year,'',6,i+1,list(map(int,nums[i].split())))
i=0
for line in nums[38:]:
 vals=list(map(int,line.split()))
 if len(vals)==1:page=vals[0];row=0;continue
 row+=1
 for j,y in enumerate([1988,1989]):record(y,categories[i],page,row,vals[j::2])
 i+=1
assert i==84 and not prior and len(results)==618
write(base/'trade-recheck.csv',results)
print('matched',sum(x['comparison']=='match' for x in results),'new',sum(x['comparison']=='added' for x in results))
assert all(x['comparison']!='mismatch' for x in results)
assert {x['category'] for x in results if not x['obs_id']}=={'Йеменская Арабская Республика','Саудовская Аравия'}
