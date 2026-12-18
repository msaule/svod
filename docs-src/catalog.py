"""Generate the local catalog using just the pinned synthetic release and metadata."""
from pathlib import Path
from html import escape as esc
import csv, hashlib, json, shutil, zipfile

base=Path("docs-src")
site=base/"site"
site.mkdir(exist_ok=True)
for f in ("style.css","filter.js","imports.md"):
    shutil.copyfile(base/f,site/f)
index=json.loads(Path("catalog/index.json").read_text(encoding="utf8"))
demo=Path("pkg/svod/inst/extdata/example")
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))
if not __debug__:raise RuntimeError("Assertions required")
allowed=[r for r in index["entries"] if r["access"]=="fixture"]
assert len(allowed)==1 and index["visibility"]=="local"
pin=sha(demo/'checksums.sha256')
assert pin==allowed[0]["sha256"]
paths=[]
for line in (demo/'checksums.sha256').read_text().splitlines():
    digest,name=line.split('  ',1)
    p=demo/name
    assert p.resolve().is_relative_to(demo.resolve()) and sha(p)==digest
    paths.append(name)
paths.append("checksums.sha256")
manifest=json.loads((demo/"manifest.json").read_text(encoding="utf8"))
assert allowed[0]['id']==manifest['dataset_id']=='example_population'
assert manifest['version']==allowed[0]['version'] and manifest['release_status']=='candidate'
archive=site/"example_population.zip"
with zipfile.ZipFile(archive,'w') as z:
    for name in sorted(paths):
        z.writestr(zipfile.ZipInfo('example_population/'+name), (demo/name).read_bytes())
shutil.copyfile(demo/"data/observations.csv",site/"example_population.csv")
rows=read(demo/"data/observations.csv")
code=read(demo/"metadata/codebook.csv")
assert len(rows)==6
for lang in ['en','ru']:
    def t(en,ru):return en if lang=='en' else ru
    def head(text,other):
        return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{text} | Svod</title>
<link rel="stylesheet" href="style.css"><header><strong lang="ru">СВОД <span lang="en"> / SVOD</span></strong>
<nav><a href="{t('index','ru')}.html">{t('Catalog','Каталог')}</a>
<a href="reference/reference/index.html">{t('R reference','Справка по R (EN)')}</a>
<a href="reference/articles/population.html">{t('Lesson','Урок (EN)')}</a>
<a hreflang="{t('ru','en')}" lang="{t('ru','en')}" data-page="{other}" href="{other}">{t('Русский','English')}</a></nav></header><main>"""
    def write(name,s):
        s+='</main><footer><strong>'+t('Local research preview','Локальная версия')+' · '+index['snapshot']+'</strong>'
        s+=t('Draft translations · Review pending','Предварительный перевод · Требуется проверка')+'</footer></html>'
        (site/name).write_text(s,encoding="utf8",newline="\n")
    tags={'fixture':t('Downloadable example','Учебные файлы'),'metadata':t('Metadata only','Только описание'),'planned':t('Planned','В планах')}
    heading=t('Soviet and Russian Data Archive','Архив данных СССР и России')
    demo_page=t('example.html','example-ru.html')
    s=head(heading,t('ru.html','index.html'))
    s+=f"""<div class="intro"><h1>{heading}</h1><p>{t('Try the fictional population panel offline. Historical data are listed for research review and remain unavailable for redistribution.','Изучите учебные данные без подключения к сети. Исторические материалы проходят проверку и недоступны для распространения.')}</p></div>
<div class="filters" hidden><label>{t('Search','Поиск')} <input type="search"></label>
<label>{t('Access','Доступ')} <select><option value="">{t('All records','Все записи')}</option>"""
    for k,v in tags.items():s+=f'<option value="{k}">{v}</option>'
    s+='</select></label><output aria-live="polite"></output></div>'
    for r in index["entries"]:
        a=r["access"]
        search=esc(" ".join(r.values()))
        s+=f"""<article data-access="{a}" data-text="{search}"><div><div class="tag">{tags[a]}</div>
<div class="meta">{r['id']} {r.get('version','')}</div></div><div><h2>{esc(r[lang])}</h2><p>{esc(r[lang+'_note'])}</p>"""
        if a=='fixture':s+=f'<a href="{demo_page}">{t("Inspect six observations and download","Просмотреть и скачать шесть наблюдений")} →</a>'
        if r.get('url'):s+=f'<a href="{esc(r["url"])}">{t("Provider page (online)","Сайт источника (онлайн)")} ↗</a>'
        s+='</div></article>'
    s+='<script src="filter.js"></script><details><summary>'+t('Report a correction','Как описать ошибку')+'</summary><p>'
    s+=t('Record the dataset, edition, release, cell, current value, expected value and evidence. Omit personal data. Keep the note local until a project contact is approved.','Укажите набор данных, издание, версию, ячейку, текущее и ожидаемое значения и источник. Исключите личные данные. Сохраните заметку локально до назначения ответственного лица.')+'</p></details>'
    write(t('index.html','ru.html'),s)
    title=allowed[0][lang]
    s=head(title,t('example-ru.html','example.html'))
    s+=f"""<h1>{title}</h1><p class="meta">example_population · {manifest['version']} · 2000 / 2010</p>
<p>{t('Each row is one fictional territory on one date. These files are for local testing only. No public license is granted.','Каждая строка описывает одну вымышленную территорию на одну дату. Файлы только для локальной проверки. Публичная лицензия не предоставлена.')}</p>
<div class="wrap" tabindex="0" role="region" aria-label="{title}"><table><caption>{t('Population in thousands','Население в тысячах человек')}</caption><thead><tr>"""
    for h in ['ID',t('Place','Территория'),t('Date','Дата'),t('Thousands','Тысяч')]:
        s+=f'<th scope="col">{h}</th>'
    s+='</tr></thead><tbody>'
    for row in rows:
        s+='<tr>'+''.join('<td>'+esc(row[k])+'</td>' for k in ['entity_id','name_'+lang,'reference_date','population_thousands'])+'</tr>'
    s+='</tbody></table></div><p>'+t('T00 already includes T01 and T02. The two children added 3 and 7 thousand people respectively, for total growth of 10%.','T00 включает T01 и T02. Прирост составил 3 и 7 тысяч человек соответственно. Общий прирост равен 10%.')+'</p>'
    s+='<h2>'+t('Files and verification','Файлы и проверка')+'</h2>'
    for p in [archive,site/'example_population.csv']:
        s+=f'<p><a href="{p.name}" download>{p.name}</a> · {p.stat().st_size:,} B<br><code>SHA-256 {sha(p)}</code></p>'
    s+='<p>'+t('Extract the ZIP and open the example_population folder. Compare checksums.sha256 with this reference digest.','Распакуйте ZIP и откройте папку example_population. Сверьте хеш файла checksums.sha256 с эталоном.')+f'</p><code>{pin}</code>'
    s+='<details><summary>'+t('Field definitions','Определения полей (EN)')+'</summary><dl lang="en">'
    for r in sorted(code,key=lambda r:int(r['ordinal'])):
        s+=f'<dt><code>{r["field_name"]}</code></dt><dd>{r["definition_en"]} · {r["logical_type"]} · {r["notes"]}</dd>'
    s+='</dl></details><details><summary>'+t('Source and citation','Источник и цитирование (EN)')+'</summary><p lang="en">'+esc(manifest['citation_text'])+'. Guide section 29. '+esc(manifest['methodology'])+'. '+esc(manifest['change_summary'])+'. No previous public versions.</p></details>'
    s+='<p><a href="imports.md" download>'+t('Python, Stata and spreadsheet instructions (Markdown)','Импорт в Python, Stata и электронные таблицы (EN)')+'</a></p>'
    write(demo_page,s)
print('Local catalog',index['snapshot'],pin,sha(archive))
