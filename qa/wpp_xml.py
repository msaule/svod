"""Independent cell comparison using OOXML, avoiding the release builder and openpyxl."""
from library_build import private,dest,read,write,sha,json
import xml.etree.ElementTree as ET
import zipfile,re
from decimal import Decimal
from collections import Counter
p=private/'panel/inputs/wpp.xlsx'
assert sha(p)=='98e34d9b65b53858cd08a57a566e45050b08093ad85ba5714fe6fbd78055ae6d'
countries=set('ARM AZE BLR EST GEO KAZ KGZ LVA LTU MDA RUS TJK TKM UKR UZB POL CZE SVK HUN ROU BGR'.split())
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def extract():
 with zipfile.ZipFile(p) as book:
  sheets=ET.fromstring(book.read('xl/workbook.xml')).find(ns+'sheets')
  assert sheets[0].attrib['name']=='Estimates'
  rid=sheets[0].attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
  path=next(x.attrib['Target'] for x in ET.fromstring(book.read('xl/_rels/workbook.xml.rels')) if x.attrib['Id']==rid)
  strings=[''.join(t.text or '' for t in elem.iter(ns+'t')) for elem in ET.fromstring(book.read('xl/sharedStrings.xml'))]
  with book.open('xl/'+path) as stream:
   for event,elem in ET.iterparse(stream):
    if elem.tag!=ns+'row':continue
    n=int(elem.attrib['r'])
    row={}
    for c in elem.iter(ns+'c'):
     v=c.findtext(ns+'v')
     if v is None:continue
     key=re.match('[A-Z]+',c.attrib['r'])[0]
     row[key]=strings[int(v)] if c.get('t')=='s' else v
    elem.clear()
    if n==17:heads=row
    if n<18 or row.get('F') not in countries:continue
    assert row['B']=='Estimates' and 1950<=int(row['K'])<=2023
    yield n,heads,row
def audit():
 items={}
 for folder in (dest/'data').glob('wpp_*'):
  links={r['obs_id']:r['source_locator'] for r in read(folder/'metadata/lineage.csv')}
  for row in read(folder/'data/observations.csv'):
   addr=links.pop(row['obs_id'])
   assert addr not in items
   items[addr]=row
  assert not links
 assert len(items)==83916
 seen=set();totals=Counter();blanks=0
 cols=[chr(i) for i in range(76,91)]+['A'+chr(i) for i in range(65,91)]+['B'+chr(i) for i in range(65,78)]
 for n,heads,row in extract():
  pair=(row['F'],row['K'])
  assert pair not in seen
  seen.add(pair)
  for key in cols:
   addr='Estimates!'+key+str(n)
   r=items.pop(addr)
   assert (r['iso3'],r['year'])==pair and r['country']==row['C'] and r['indicator']==key and r['measure']==heads[key],addr
   v=row[key]
   if v=='...':
    assert r['value']=='' and r['source_flag']==v and r['status']=='missing'
    blanks+=1
   else:
    assert r['status']=='reported' and abs(Decimal(r['value'])-Decimal(v))<=Decimal('1e-12')*max(1,abs(Decimal(v))),(addr,r['value'],v)
   totals[key]+=1
 assert not items and len(seen)==1554 and set(totals.values())=={1554} and blanks==631
 print('Verified',sum(totals.values()),'source cells across',len(cols),'measures and',len(seen),'country-years, including',blanks,'ellipses')
if __name__=='__main__':audit()
