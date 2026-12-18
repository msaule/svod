from panel_regions import check,finish,norm
from panel_fetch import raw,root,collect
from expand_pack import sha,release,source,csvfile,defs
from pathlib import Path
import re,sys,openpyxl
from openpyxl.utils import get_column_letter
urls={'wpp.xlsx':'https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/EXCEL_FILES/1_General/WPP2024_GEN_F01_DEMOGRAPHIC_INDICATORS_COMPACT.xlsx','ebrd.html':'https://www.ebrd.com/content/ebrd_dxp/uk/en/home/what-we-do/office-of-the-chief-economist/transition-indicators-methodology-1989-2014.html','ebrd.xlsx':'https://www.ebrd.com/content/dam/ebrd_dxp/assets/xlsx/office-of-the-chief-economist/economic-surveys/ebrd-assess-transition-qualities/transition-indicators-(1989-2014)/Transition-indicators-by-country.xlsx'}
def wpp(out):
 ref=check('wpp.xlsx')
 book=openpyxl.load_workbook(raw/'wpp.xlsx',read_only=True,data_only=True)
 sheet=book['Estimates']
 assert sheet['E12'].value=='POP/DB/WPP/Rev.2024/GEN/F01/Rev.1'
 heads=next(sheet.iter_rows(min_row=17,max_row=17,values_only=True))
 roster=set('ARM AZE BLR EST GEO KAZ KGZ LVA LTU MDA RUS TJK TKM UKR UZB POL CZE SVK HUN ROU BGR'.split())
 groups=[('structure',11,18),('change',18,23),('fertility',23,30),('deaths',30,34),('life',34,46),('mortality',46,63),('migration',63,65)]
 data={k:[] for k,a,b in groups}
 for i,r in enumerate(sheet.iter_rows(min_row=18,values_only=True),18):
  if r[5] not in roster:continue
  assert r[1]=='Estimates' and 1950<=r[10]<=2023
  for k,a,b in groups:
   for j in range(a,b):
    v=r[j]
    assert v is None or isinstance(v,(float,int)) or str(v).strip() in ('...','…','..','-',''),(r[5],r[10],j,v)
    tag=get_column_letter(j+1)
    series=r[5]+'_'+tag
    unit=heads[j].split('(')[-1].rstrip(')')
    value=v if isinstance(v,(float,int)) else None
    row=dict(obs_id=series+'_'+str(r[10]),iso3=r[5],country=r[2],year=r[10],indicator=tag,measure=heads[j],unit=unit,value=value,note=str(r[3]) if r[3]!=None else None,source_flag=None if value!=None else str(v or 'blank'))
    data[k].append((row,'S30_WPP2024','Estimates!'+tag+str(i),series,str(r[10])))
 src=source('S30_WPP2024','World Population Prospects 2024','United Nations DESA Population Division',2024,ref,'United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024, Online Edition. GEN/01/REV1. https://population.un.org/wpp')
 src['rights_summary']='Workbook states CC BY 3.0 IGO. https://creativecommons.org/licenses/by/3.0/igo/ Modified subset, internal review pending.'
 for k,a,b in groups:
  assert len(data[k])==21*74*(b-a)
  name='wpp_'+k
  item=release(out,name,'demography','comparison','UN population estimates, '+k,', '.join(sorted(roster)),'1950–2023','Estimates worksheet only. Retrospective national series are not observations of the USSR. Preserve UN territorial notes and source-specific denominators. The indicator column is the original Excel column. No projection rows.',[src],dict(capture=ref['sha256'],script=sha(Path(__file__))),data[k],'ISO3, reference year and workbook column')
  yield finish(out/name,item,[])
def transition(out):
 ref=check('ebrd.xlsx');method=check('ebrd.html')
 book=openpyxl.load_workbook(raw/'ebrd.xlsx',read_only=True,data_only=True)
 a=list(book['Page1_1'].values)
 years=a[1][2:]
 assert list(map(int,years))==list(range(1989,2015))
 obs=[]
 for i,r in enumerate(a[2:],3):
  if r[0]:country=r[0]
  for j,(yr,v) in enumerate(zip(years,r[2:],strict=True),3):
   assert v is None or 1<=v<=4.33
   row=dict(obs_id=f'r{i:03}_{yr}',country=country,year=int(yr),measure=r[1],unit='ordinal score',value=v,source_flag='blank' if v is None else None)
   obs.append((row,'S27_EBRD','Page1_1!'+get_column_letter(j)+str(i),country+'_'+r[1],yr))
 assert len(obs)==5460
 src=source('S27_EBRD','Transition indicators by country','European Bank for Reconstruction and Development',None,ref,'EBRD. Transition indicators by country, 1989–2014. '+ref['url'])
 src['methods']=method['url']
 item=release(out,'ebrd_transition','economy','comparison','Transition indicator ratings','35 economies in the country workbook','1989–2014','Six ordinal measures per economy. Source cells contain numbers, including both 3.7 and 3.67. Preserve stored values without rounding to display format, inferring +/- grades or averaging categories. Retain blank cells. Country labels carried down within each block.',[src],dict(capture=ref['sha256'],method=method['sha256'],script=sha(Path(__file__))),obs,'economy, rating dimension and year')
 return finish(out/'ebrd_transition',item,[])
if __name__=='__main__':
 if sys.argv[1]=='fetch':
  for k,u in urls.items():collect(k,u)
 else:
  assert re.fullmatch('[a-z][a-z0-9_]+',sys.argv[1])
  out=root/sys.argv[1]
  out.mkdir()
  csvfile(out/'social.csv',[transition(out),*wpp(out)])
