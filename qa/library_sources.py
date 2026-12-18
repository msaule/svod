from library_build import dest,write,read,Path
import shutil
repos=[["S18","georgytarasenko/RED-replication-package","ee9ead07222b73acede5b97191bcac4f3680d628","65d4441cfa48d94108fca84f818f4ed15cfc5234"],["S19","dkobak/elections","a6530610baf200b15442239511a1375c51ba1cb5","ac6810bb287f3876bdb809f53e03d496ed130a63"],["S25","infoculture/ruregions","bdffff3c9574caa574f985730c2945df8fd47bb4","3d69208f9b677798ba02ada54f65973360e3b851"]]
stages="""data|ussr_population and related 1989 edition population tables
data|ussr_labor, with income chapter
data|Additional yearbooks and transcribed chapters. Check individual editions.
unavailable|DNS failure on acquisition host. Verify census table and denominator.
unavailable|DNS failure on acquisition host. Resolve nested administrative units.
reference|Questionnaire access only
discovery|Population by sex query 1.01 reached. Verify extraction and harmonization.
discovery|Confirm primary repository and spatial reference
restricted|Zenodo access request required
discovery|Search route only. Identify producer before comparison.
unavailable|HTTP 530
discovery|Check polygon vintage and reuse
unavailable|TLS verification failed. Separate processed regional series included.
reference|R package record. No Fedstat extraction.
unavailable|TLS verification failed. Existing ethnicity tables use secondary sources.
restricted|HTTP 403. Confirm institutional access.
restricted|Institutional data portal only
repository|Dataverse metadata access returned 403. Check paper and file exceptions.
repository|Check provenance and geographic aggregation by year
restricted|Local use route. No participant files acquired.
restricted|Apply for separately authorized local analysis
hold|No service extraction under current terms review
hold|Same terms review as S22
discovery|Check access to named HMD estimates and distinguish provider inputs
repository|Check registry date before any code joins
restricted|Survey access and disclosure review required
data|ebrd_transition
data|mpd_east, see bibliography and original citation requirements
data|wdi_demography and companion WDI tables
data|wpp_* estimates only
discovery|Follow-up portal request returned HTTP 503
data|rus_trade_partners, selected annual preview responses
restricted|Download agreement requires separate action
discovery|Check form, release and uncertainty metadata
data|ucdp_annual, check latest errata before use
data|eurostat_january via direct Eurostat API
data|poland_population via direct BDL API
discovery|Confirm subscription and specific table terms
reference|Codebook route only
discovery|Need a dated release, territorial policy and spatial quality checks
unavailable|TLS verification failed
unavailable|TLS verification failed
unavailable|TLS verification failed
unavailable|DNS failure on acquisition host
reference|m49_reference.csv, contemporary UN codes and bilingual labels
data|rsfsr_population_1961
data|rsfsr_population_1970
data|ussr_population_1980""".splitlines()
rows=read(Path('records/sources-48.csv'))
assert len(rows)==len(stages)==48
for i,(row,s) in enumerate(zip(rows,stages),1):
 assert row['source']==f'S{i:02}'
 stage,detail=s.split('|')
 row.update(stage=stage,evidence_or_next=detail,commit='',readme_blob='')
 for id,repo,commit,blob in repos:
  if row['source']==id:row.update(commit=commit,readme_blob=blob)
write(Path('records/source-register.csv'),rows)
shutil.copyfile('records/source-register.csv',dest/'source-register.csv')
from collections import Counter
print(Counter(r['stage'] for r in rows))
credits=[]
for x in read(dest/'data/catalog.csv'):
 for y in read(dest/'data'/x['dataset_id']/'metadata/sources.csv'):
  credits.append(dict(dataset_id=x['dataset_id'],**{k:y[k] for k in 'edition_id publisher title_original locator citation accessed_date rights_summary'.split()}))
write(dest/'citations.csv',credits)
print(len(credits),len(set(r['locator'] for r in credits)))
