"""No evidence is modified on disk."""
from unittest.mock import patch
import pilot_chain as pc
from release_audit import verify_assets, private
if not __debug__:raise RuntimeError('Assertions required')
folder=private/'verified_a/ussr_population'
pin=pc.sha(folder/'checksums.sha256')
record=pc.read(private/'decisions.json')[pin]['blind_transcription']
def check():return pc.chain(private,folder,record)
def reject(label,func,*args):
    try:func(*args)
    except AssertionError:print('Rejected',label)
    else:raise RuntimeError(label)
assert len(check())==48
files=pc.read(private/record['evidence'])['sha256']
real=pc.sha
for name in files:
    with patch.object(pc,'sha',lambda p:'0'*64 if p.resolve()==(private/name).resolve() else real(p)):
        reject(name,check)
read_rows=pc.rows
def mutated(path):
    result=read_rows(path)
    if path.name=='entry.csv':result[1]['value_2']='147401'
    return result
with patch.object(pc,'rows',mutated):reject('altered count after digest checks',check)
assets=pc.read(private/'rights.json')['records']
for dataset in ('ussr_population','wdi_life_expectancy'):
    key=real(private/'verified_a'/dataset/'checksums.sha256')
    group=[a for a in assets if a['release_pin']==key]
    verify_assets(dataset,group)
    for a in group:reject(a['asset_id']+' omitted',verify_assets,dataset,[x for x in group if x!=a])
    reject(dataset+' replaced asset',verify_assets,dataset,group[:-1]+[group[0]])

