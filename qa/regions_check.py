from regions_next import root,raw,check,query
from library_build import inventory,read,sha,write
from library_evidence import check_release
import json
a=root/'run_a'
b=root/'run_b'
if __name__=='__main__':
 assert inventory(a)==inventory(b)
 print('matched files',len(inventory(a)),flush=True)
 c=query()
 c.execute("SET threads=2")
 idx=read(a/'catalog.csv')
 assert len(idx)==40
 for x in idx:check_release(a/x['dataset_id'],x['sha256'])
 files={'obs':'data/observations','series_data':'metadata/series','ed':'metadata/editions','notes':'metadata/notes','links':'metadata/lineage'}
 for view,rel in files.items():
  path=(a/'ru26_*'/(rel+'.csv')).as_posix()
  c.execute(f"create view {view} as select * from read_csv('{path}',header=true,all_varchar=true,parallel=false)")
 c.execute("""create temp table dims as select distinct * from series_data;
 create temp table pub as select distinct * from ed;
 create temp table memo as select distinct * from notes""")
 for table,key in [('dims','series'),('pub','edition'),('memo','note_id')]:
  n,distinct=c.sql(f'select count(*),count(distinct {key}) from {table}').fetchall()[0]
  assert n==distinct
  print(table,n,flush=True)
 c.execute("""create view decoded as
 select cast(substr(o.obs_id,2) as bigint)-1 pos,o.obs_id, s.section_ru, o.indicator, s.measure_ru, s.subsection_ru,
 territory,level,oktmo,okato,o.year::integer y,raw_value::double v,s.unit_ru,coalesce(m.note,'CD') comment_text,
 e.source_ru,e.version_date,o.value::double val,o.source_flag,o.status,l.source_locator
 from obs o join dims s on o.series=s.series and s.indicator=o.indicator and o.series=o.unit
 join pub e using(edition) left join memo m using(note_id) join links l using(obs_id)""")
 result=c.sql("""select count(*),count(distinct pos),count(val), count(*) filter(where
 (section_ru,indicator,measure_ru,subsection_ru,territory,level,oktmo,okato,y,v,unit_ru,comment_text,source_ru,d.version_date)
 is distinct from
 (section,indicator_code,indicator_name,subsection,object_name,object_level,object_oktmo,object_okato,p.year,indicator_value,indicator_unit,p.comment,p.source,p.version_date)
 or source_locator is distinct from 'Parquet row '||cast(pos+1 as varchar)
 or case when v in (-77777777,-99999999) then val is not null or source_flag is distinct from cast(v as bigint)::varchar or status!='missing'
 else val is distinct from v or source_flag is not null or status!='reported' end)
 from decoded d join panel p on d.pos=p.file_row_number""").fetchall()[0]
 print('joined, unique, numeric, differences',result,flush=True)
 assert result==(1969010,1969010,1819542,0)
 stats=c.sql("""select year, count(*) as cells,count(distinct indicator_code) as codes,count(distinct object_name) as territories,
 count(*) filter(where indicator_value not in (-77777777,-99999999)) as reported,
 count(*) filter(where indicator_value=-99999999) as absent_or_invalid,
 count(*) filter(where indicator_value=-77777777) as symbol,
 count(*) filter(where indicator_unit='ND') as unknown_unit from panel group by 1 order by 1""")
 write(root/'years.csv',[dict(zip(stats.columns,r)) for r in stats.fetchall()])
 print('pin',sha(a/'catalog.csv'))

