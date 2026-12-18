"""Check recomputed outputs against a read-only reference and invariants."""
from reproduce import run, BASE
from math import isclose
import csv
from stats24 import holm

def same(x,y):
    try:
        return isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-12)
    except ValueError:
        return x==y

results=run()
for key,rows in results.items():
    with (BASE/'expected'/(key+'.csv')).open(encoding='utf-8-sig') as f:
        expected=list(csv.DictReader(f))
    assert len(rows)==len(expected)
    for i,(r,t) in enumerate(zip(rows,expected)):
        assert set(r)==set(t) and all(same(r[k],t[k]) for k in r), (key,i)
assert all(r['higher']+r['tie']+r['lower']==23 for r in results['pairs'])
assert all((r['holm']<.05)==(r['exact_holm']<.05) for k in ('friedman','vote_tests','six_tests') for r in results[k])
assert same(results['pairs'][0]['sign_holm'],.0703125)
assert same(results['vote_tests'][3]['holm'],.05623131949794407)
assert list(holm([.03,.01,.02]))==[.04,.03,.04]
print("OK: 8 Friedman, 4 vote tests, 3 exact sign tests, 6 jointly adjusted tests and 24 score summaries.")

