"""Create blank local transcription materials or compare a signed entry.
No automatic distribution, adjudication or approval.
"""
import argparse, csv, hashlib, json
from pathlib import Path
from reconcile import private, pins, read_csv

columns=['row_number','label_original','value_1','value_2','value_3']
notes=['caption','units','column_1','column_2','column_3','date_note','population_note']
def blank(folder):
    folder.mkdir()
    with (folder/'entry.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns)
        for n in range(1,17):w.writerow([n,'','','',''])
    meta=dict.fromkeys(notes,'')
    meta.update(reviewer='',review_date='',blind_read=False,source_sha256=pins['S01'])
    (folder/'context.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
    (folder/'README.md').write_text("""# Independent transcription

Use only the approved PDF chapter with the SHA-256 in context.json and these blank forms. Do not open the existing pilot, analysis or comparison files. Review printed pages 35 and 36. Enter the row labels and numeric cells in printed order, including the aggregate. Use decimal digits with no thousands separators and mark unclear cells with a question mark, without guessing. Transcribe the caption, units, column labels and two numbered notes separately in context.json. Record your name, date and blind_read true only after an independent reading. Return privately under the approved access procedure. An editor must review every discrepancy and all definition notes before sign-off.
""",encoding='utf8')

def compare(folder):
    ctx=json.loads((folder/'context.json').read_text(encoding='utf8'))
    rows=read_csv(folder/'entry.csv')
    if (ctx.get('blind_read') is not True or ctx.get('source_sha256')!=pins['S01']
        or not all(str(ctx.get(k) or '').strip() for k in notes+['reviewer','review_date'])
        or len(rows)!=16 or not all(list(r)==columns and r['row_number']==str(i)
        and all(r.values()) for i,r in enumerate(rows,1))):
        raise ValueError('Incomplete independent review. No comparison issued.')
    source=private/'captures'/('S01-'+pins['S01'])/'capture.pdf'
    if hashlib.sha256(source.read_bytes()).hexdigest()!=pins['S01']:
        raise ValueError('Source differs from assigned image')
    ref=read_csv(private/'page36.csv')
    if len(ref)!=16:raise ValueError('Invalid comparison file')
    diff=[]
    for i,(r,t) in enumerate(zip(rows,ref),1):
        for key,field in zip(columns[1:],['name_ru','1979','1989','1990']):
            if r[key]!=t[field]:diff.append([i,field,t[field],r[key]])
    with (private/'discrepancies.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['row','field','previous','new','decision','adjudicator','reason','utc'])
        for row in diff:w.writerow(row+['']*4)
    print(len(diff),'discrepancies. Manual reconciliation of entries, labels and notes remains required.')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['blank','compare'])
    a=parser.parse_args()
    (blank if a.action=='blank' else compare)(private/'blind-review')
