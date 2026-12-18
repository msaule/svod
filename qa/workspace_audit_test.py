"""Mutate disposable copies only. Recompute pins to exercise semantic checks."""
import workspace_audit as a
import shutil, tempfile
from pathlib import Path
from unittest.mock import patch
if not __debug__: raise RuntimeError("Assertions required")
t=next(x for x in a.rows(a.root/'TABLES.csv') if x['dataset_id']=='su_pensions_1991')
source=(a.root/t['csv']).parents[1]
reviews=[x for x in a.rows(a.root/a.files['yearbooks']) if x['dataset_id']==t['dataset_id']]
def run(case):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        d=(root/t['csv']).parents[1]
        shutil.copytree(source,d)
        r=[x.copy() for x in reviews]
        row=t.copy()
        line=d/'metadata/lineage.csv'
        data=line.read_text(encoding='utf-8').splitlines()
        if case=='altered bytes':line.write_bytes(b'corrupt')
        if case=='missing link':data.pop()
        if case=='duplicate link':data[1]=data[2]
        if case=='unknown edition':data[1]=data[1].replace(r[0]['edition'],'UNKNOWN')
        if case in ('missing link','duplicate link','unknown edition'):
            line.write_text('\n'.join(data)+'\n',encoding='utf8')
            c=d/'checksums.sha256'
            c.write_text(''.join(a.sha(f)+'  '+f.relative_to(d).as_posix()+'\n'
                          for f in sorted(d.rglob('*')) if f.is_file() and f!=c),encoding='utf8')
            row['sha256']=a.sha(c)
            for x in r:x['pin']=row['sha256']
        if case=='approval':r[0]['public_archive']='yes'
        if case=='missing asset':r.pop()
        if case=='wrong pin':r[0]['pin']='a'*64
        if case=='wrong count':row['reported']='81'
        with patch.object(a,'root',root):
            return a.audit(row,a.review('yearbooks',r))
assert run('control')['linked']==80
for case in ['altered bytes','missing link','duplicate link','unknown edition','approval','missing asset','wrong pin','wrong count']:
    try:run(case)
    except (AssertionError,KeyError):print('Rejected',case)
    else:raise AssertionError(case)

