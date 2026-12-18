from trade_compare import results,ref,base,pdf,r,dest,sha,json,read
from expand_pack import js,release,csvfile,source
from panel_regions import finish,save
from library_build import inventory
from pathlib import Path
import sys
def build(out):
 out.mkdir()
 cap=json.loads(r.read_bytes())
 items=[]
 for k in ['ussr_foreign_flows','ussr_trade_partners']:
  annual=k=='ussr_foreign_flows'
  old=dest/'data'/k
  prior=json.loads((old/'manifest.json').read_bytes())
  version='0.1.1' if annual else '0.2.0'
  note='Correct page reference to printed p. 6 (PDF page 5). All 114 magnitudes retained.' if annual else 'Added 12 observations from two previously omitted partners. Retained 492 existing IDs and values. Added source_flag for printed zeros.'
  method=('Table I, printed p. 6, PDF page 5. Billion current rubles. Years before 1955 are selected observations. Preserve published precision.' if annual else 'Table V, printed pp. 10–15. Million current rubles. Printed zeros are numerical at source precision. Exact absence versus rounding is unresolved. Do not add world to partners or assume listed partners exhaust world. Preserve both German and both Yemeni states separately.')+' Visual re-entry from scan checked against earlier extract. Independent human review pending. Do not force agreement between Tables I and V.'
  src=source('EXT_1989','Внешние экономические связи СССР в 1989 г.','Финансы и статистика',1990,cap,'Внешние экономические связи СССР в 1989 г. Москва, 1990. '+('Table I, p. 6.' if annual else 'Table V, pp. 10–15.')+' '+cap['url'])
  src['title_en']='USSR external economic relations, 1989'
  obs=[]
  for x in results:
   name=x['category'];tag=x['measure'];y=x['year']
   if bool(name)==annual:continue
   val=float(x['printed'])
   oid=x['obs_id']
   if not oid:
    idx={'Йеменская Арабская Республика':'82','Саудовская Аравия':'83'}[name]
    oid=f'{y}_p{idx}_{tag}'
   if annual:
    row=dict(obs_id=oid,year=y,measure=tag,unit='billion current rubles',value=val,page=x['printed_page'])
   else:
    row=dict(obs_id=oid,year=y,category=name,level='world' if name=='Всего' else 'partner',measure=tag,unit='million rubles',value=val,source_flag='printed zero, exactness unknown' if val==0 else None)
   loc='Table '+('I' if annual else 'V')+f" / printed p. {x['printed_page']} / PDF p. {x['pdf_page']} / block {x['block']} / {tag} / {y}"
   obs.append((row,'EXT_1989',loc,(name or 'USSR')+' '+tag,str(y)))
  inputs=dict(capture=sha(pdf),entry=sha(ref/'trade-tenths.txt'),prior_pin=sha(old/'checksums.sha256'),script=sha(Path(__file__)),comparison=sha(Path('qa/trade_compare.py')))
  item=release(out,k,'trade','soviet',prior['title_en'],prior['scope'] if annual else 'USSR, world and 83 listed partners',prior['coverage']['period_label'],method,[src],inputs,obs,prior['grain'])
  d=out/k
  for file in ['manifest.json','validation.json']:
   obj=json.loads((d/file).read_bytes())
   obj['version']=version
   if file=='manifest.json':
    obj['citation_text']=obj['citation_text'].replace('0.1.0',version)
    obj['change_summary']=note
   js(d/file,obj)
  save(d/'CHANGELOG.md',version+' '+note+'\n\n0.1.0 Initial private selection.\n')
  save(d/'CITATION.bib',(d/'CITATION.bib').read_text(encoding='utf8').replace('0.1.0',version))
  items.append(dict(**finish(d,item,[]),version=version))
 csvfile(out/'catalog.csv',items)
if __name__=='__main__':
 a=base/'trade_a';b=base/'trade_b'
 build(a);build(b)
 assert inventory(a)==inventory(b)
 print('identical',len(inventory(a)),'files')
