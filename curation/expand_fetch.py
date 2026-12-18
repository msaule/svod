"""Manual acquisition for private review only. Run from svod-project."""
from pathlib import Path
import requests, json,hashlib,time,datetime as dt
from urllib.parse import urlsplit
root=Path('../svod-private/expansion')
raw=root/'captures'
countries='RUS UKR POL EST LVA LTU BLR MDA ARM AZE GEO KAZ KGZ TJK TKM UZB CZE SVK HUN ROU BGR'.split()
groups={
'demography':'SP.POP.TOTL SP.DYN.TFRT.IN SP.DYN.IMRT.IN SP.DYN.LE00.IN SM.POP.NETM SP.URB.TOTL.IN.ZS SP.DYN.CBRT.IN SP.DYN.CDRT.IN',
'economy':'NY.GDP.MKTP.KD NY.GDP.PCAP.KD NY.GDP.MKTP.KD.ZG NY.GNP.PCAP.CD NE.GDI.FTOT.ZS FP.CPI.TOTL.ZG',
'industry':'NV.IND.MANF.ZS NV.IND.TOTL.ZS NV.IND.MANF.KD EG.USE.ELEC.KH.PC EG.ELC.RNEW.ZS',
'agriculture':'AG.PRD.CREL.MT AG.YLD.CREL.KG AG.PRD.LVSK.XD AG.PRD.FOOD.XD AG.LND.ARBL.HA NV.AGR.TOTL.ZS',
'education':'SE.PRM.ENRR SE.SEC.ENRR SE.TER.ENRR SE.ADT.LITR.ZS SE.XPD.TOTL.GD.ZS SE.PRM.ENRL.TC.ZS',
'healthcare':'SH.MED.PHYS.ZS SH.MED.BEDS.ZS SH.XPD.CHEX.GD.ZS SH.IMM.MEAS SH.XPD.CHEX.PC.CD SH.MED.NUMW.P3',
'housing':'SH.H2O.BASW.ZS SH.STA.BASS.ZS EG.ELC.ACCS.ZS SH.H2O.SMDW.ZS SH.STA.SMSS.ZS',
'labor':'SL.UEM.TOTL.ZS SL.TLF.CACT.ZS SL.TLF.TOTL.IN SL.AGR.EMPL.ZS SL.IND.EMPL.ZS SL.SRV.EMPL.ZS SL.EMP.WORK.ZS',
'consumption':'NE.CON.PRVT.PC.KD NE.CON.PRVT.ZS NE.CON.PRVT.KD NE.CON.TOTL.ZS',
'transport':'IS.RRS.TOTL.KM IS.RRS.GOOD.MT.K6 IS.RRS.PASG.KM IS.AIR.PSGR IS.AIR.GOOD.MT.K1',
'environment':'EN.ATM.PM25.MC.M3 AG.LND.FRST.ZS ER.H2O.FWTL.K3 ER.H2O.FWST.ZS EN.GHG.ALL.MT.CE.AR5',
'trade':'NE.EXP.GNFS.CD NE.IMP.GNFS.CD NE.TRD.GNFS.ZS TX.VAL.MRCH.CD.WT TM.VAL.MRCH.CD.WT TX.VAL.FUEL.ZS.UN'}
chapters='pokazateli zanyatost dohodi proizvodstvo tovarooborot stroitelstvo obrazovanie medisina ohrana_sredi prom apk transport sravneniya metodologiya'.split()
def get(key,url,ext='json'):
 raw.mkdir(parents=True,exist_ok=True)
 f=raw/(key+'.'+ext)
 rec=raw/(key+'.receipt')
 if f.exists():
  info=json.loads(rec.read_bytes())
  assert info['url']==url and hashlib.sha256(f.read_bytes()).hexdigest()==info['sha256']
  return f
 for t in range(3):
  try:
   time.sleep(0.7+t*2)
   r=requests.get(url,timeout=35)
   r.raise_for_status()
   b=r.content
   assert urlsplit(r.url).hostname==urlsplit(url).hostname and r.url.startswith('https:') and len(b)<60000000
   if ext=='pdf':assert b.startswith(b'%PDF')
   if ext=='json':
    j=r.json()
    if 'worldbank' in url:assert len(j)==2 and j[0]['pages']==1 and j[0]['total']==len(j[1]),str(j)[:170]
   info=dict(url=url,final=r.url,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),time=dt.datetime.now(dt.timezone.utc).isoformat(),access='internal review only')
   rec.write_text(json.dumps(info,indent=2),encoding='utf8')
   f.write_bytes(b)
   print(key,len(b),flush=True)
   return f
  except Exception as e:print(key,str(e)[:200],flush=True)
 raise ValueError(key)
def estonia():
 url='https://andmed.stat.ee/api/v1/en/stat/RV0222U'
 md=json.loads(get('estmeta',url).read_bytes())
 query={'query':[dict(code=i['code'],selection=dict(filter='item',values=['00'] if i['code']=='Maakond' else i['values'])) for i in md['variables']],'response':{'format':'json-stat2'}}
 f=raw/'estonia.json'
 if not f.exists():
  r=requests.post(url,json=query,timeout=25)
  r.raise_for_status()
  b=r.content
  assert r.url==url and r.json()['size']==[9,3,1,16]
  info=dict(url=url,final=r.url,query=query,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),time=dt.datetime.now(dt.timezone.utc).isoformat(),access='internal review only')
  (raw/'estonia.receipt').write_text(json.dumps(info,indent=2),encoding='utf8')
  f.write_bytes(b)
trade_years=[1996,2000,2005,2010,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025]
partners={0:'World',156:'China',276:'Germany',112:'Belarus',398:'Kazakhstan',804:'Ukraine',616:'Poland',840:'United States',792:'Türkiye',528:'Netherlands',381:'Italy',251:'France',826:'United Kingdom',356:'India',392:'Japan',410:'Republic of Korea'}
def trade():
 for year in trade_years:
  url=f'https://comtradeapi.un.org/public/v1/preview/C/A/HS?period={year}&reporterCode=643&cmdCode=TOTAL&flowCode=X,M&partnerCode='+','.join(map(str,partners))+'&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500'
  get('trade'+str(year),url)
  time.sleep(1.5)
def trade_all():
 get('partners','https://comtradeapi.un.org/files/v1/app/reference/partnerAreas.json')
 for year in range(1996,2026):
  url=f'https://comtradeapi.un.org/public/v1/preview/C/A/HS?period={year}&reporterCode=643&cmdCode=TOTAL&flowCode=X,M&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500'
  p=get('partners'+str(year),url)
  assert json.loads(p.read_bytes())['count']<500
  time.sleep(2.5)
if __name__=='__main__':
 import sys
 if 'all' in sys.argv:trade_all()
 if 'trade' in sys.argv:trade()
 if 'estonia' in sys.argv:estonia()
 if 'soviet' in sys.argv:
  for ch in chapters:
   try:get('ussr_'+ch if ch=='transport' else ch,'https://istmat.org/files/uploads/19967/sssr_1989_'+ch+'.pdf','pdf')
   except ValueError:continue
 if 'modern' in sys.argv:
  for k,v in groups.items():
   try:get(k,'https://api.worldbank.org/v2/country/'+';'.join(countries)+'/indicator/'+';'.join(v.split())+'?source=2&date=1990:2025&format=json&per_page=10000')
   except ValueError:continue
  get('metadata','https://api.worldbank.org/v2/sources/2/indicator?format=json&per_page=10000')
