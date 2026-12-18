"""Validate private candidates using the same offline validator as the fixture."""
import csv, decimal
from verify import check, Path
from reconcile import read_csv
def audit(root):
    soviet = root.name=='ussr_population'
    actual = read_csv(root/'data/observations.csv')
    reference = read_csv(Path('../soviet_population.csv' if soviet else '../life_expectancy.csv'))
    assert actual==reference
    if soviet:
        assert read_csv(root/'metadata/lookup.csv')==read_csv(Path('../svod-private/lookup.csv'))
        rows=read_csv(Path('../svod-private/republic_changes.csv'))
        assert len(rows)==15
        for row in rows:
            observed=[int(r['population_thousands']) for r in actual
                      if r['entity_id']==row['entity_id'] and r['basis']=='census']
            a,b=observed
            assert int(row['added_thousands'])==b-a
            assert abs(float(row['growth_pct'])-100*(b-a)/a)<1e-12
    print(root.name,len(actual),'observations verified, exact input strings')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    for name in ['ussr_population','wdi_life_expectancy']:
        a=Path('../svod-private/verified_a')/name
        b=Path('../svod-private/verified_b')/name
        assert check(a,private=True)==check(b,private=True)
        audit(a)
