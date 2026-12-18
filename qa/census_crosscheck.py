from library_build import private,panel,dest,read,write,sha,json
src=panel/'extra/s04_web.json'
ref=json.loads(src.read_text(encoding='utf-8-sig'))
assert len(ref['rows'])==131
values={label:value for n,label,value in ref['rows']}
assert len(values)==131 and sum(values.values())==2*values['Все национальности']
obs=[r for r in read(dest/'data/ussr_nationalities/data/observations.csv') if r['measure']=='Population']
assert len(obs)==131
rows=[]
for r in obs:
 name=r['label_ru']
 v=values['Все национальности'] if r['level']=='total' else values.get(name)
 method='total' if r['level']=='total' else 'literal' if v is not None else 'unmatched'
 if name=='Другие национальности¹':
  v=values['Лица других национальностей']+values['Лица, не указавшие национальности']
  method='footnote on unspecified responses'
 if name=='Саами':
  v=values['Саамы']
  method='tentative spelling match'
 delta=None if v==None else round(float(r['value'])*1000)-v
 state='unmatched' if delta==None else 'within rounding' if abs(delta)<=(50 if '.' in r['value'] else 500) else 'review'
 rows.append(dict(method=method,obs_id=r['obs_id'],printed_thousands=r['value'],comparison_persons=v,delta_persons=delta,state=state))
 if state!='within rounding':print(r['obs_id'],name,state,delta)
write(panel/'s04_comparison.csv',rows)
print('within rounding',sum(x['state']=='within rounding' for x in rows))
print('source digest',sha(src))
a=read(dest/'data/ussr_population/data/observations.csv')
for k,total,men,women,urban,rural in [('SU00',286730817,135360790,151370027,188813355,97917462),('SU01',147400537,69039087,78361450,108425580,38974957)]:
 assert total==men+women==urban+rural
 [x]=[r for r in a if r['entity_id']==k and r['reference_date']=='1989-01-12']
 print(k,'difference in persons',int(x['population_thousands'])*1000-total)
print('S05 minus S04',286730817-values['Все национальности'])


