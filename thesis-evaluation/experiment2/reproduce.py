"""Reproduce the thesis results from grouped counts. No network or survey files."""
import csv
from pathlib import Path
import json
from itertools import combinations
import numpy as np
from scipy.stats import binomtest
from stats24 import friedman, vote, correct

BASE = Path(__file__).resolve().parent

def analyze(data):
    results = {k: [] for k in ['ratings','friedman','pairs','vote_tests','six_tests','sensitivity']}
    for n in (23,21):
        ratings, votes = [], []
        for block in data:
            if block['n'] != n:
                continue
            info = dict(theme=block['theme'],n=n)
            assert sum(block['votes']) == n
            votes.append(dict(**info,item='Q08',**dict(zip('ABC',block['votes'])),**vote(block['votes'])))
            for r in block['ratings']:
                label = dict(**info,item=r['item'])
                # For marginal summaries only. No pairing reconstructed from score counts.
                for v, counts in zip('ABC',r['scores']):
                    y = np.repeat(np.arange(1,6),counts)
                    assert len(y) == n
                    lo,med,hi = np.percentile(y,[25,50,75],method='linear')
                    results['ratings'].append(dict(**label,version=v,mean=y.mean(),sd=y.std(ddof=1),
                             median=med,q1=lo,q3=hi,iqr=hi-lo,**{f'score{k+1}':cnt for k,cnt in enumerate(counts)}))
                # Joint within-person ranks allow ties, without a respondent identifier.
                x = np.array([row[:3] for row in r['rank_counts'] for _ in range(row[3])])
                assert x.shape == (n,3) and np.all(x.sum(axis=1)==6)
                ratings.append(dict(**label,**friedman(x)))
                if n == 23 and r['item']=='読みやすさ' and block['theme']=='開発方法の比較':
                    pairs=[]
                    for a,b in combinations(range(3),2):
                        plus = int(sum(x[:,a]>x[:,b]))
                        minus = int(sum(x[:,a]<x[:,b]))
                        m = plus + minus
                        p = binomtest(plus,m,.5,alternative='two-sided').pvalue
                        pairs.append(dict(**label,pair='ABC'[a]+'−'+'ABC'[b],higher=plus,
                                     tie=n-m,lower=minus,effective=m,sign_p=p))
                    correct(pairs,'sign_p','sign_holm')
                    results['pairs']=pairs
        assert len(ratings)==4 and len(votes)==2
        for family in (ratings,votes):
            correct(family)
            correct(family,'exact','exact_holm')
        results['friedman']+=ratings
        results['vote_tests']+=votes
    main=[r for r in results['friedman'][:4] if r['holm']<.05]
    assert len(main)==1 and main[0]['theme']=='開発方法の比較' and main[0]['item']=='読みやすさ'
    joint=[{k:r[k] for k in ('theme','item','n','p','exact')} for r in
           results['friedman'][:4]+results['vote_tests'][2:]]
    correct(joint)
    correct(joint,'exact','exact_holm')
    results['six_tests']=joint
    for a,b in zip(results['ratings'][:12],results['ratings'][12:]):
        keys=('theme','item','version')
        assert all(a[k]==b[k] for k in keys)
        results['sensitivity'].append(dict(**{k:a[k] for k in keys},mean23=a['mean'],
                                      mean21=b['mean'],delta=a['mean']-b['mean']))
    return results

def run():
    return analyze(json.loads((BASE/'grouped.json').read_text(encoding='utf-8')))

if __name__=='__main__':
    (BASE/'results').mkdir(exist_ok=True)
    for key,rows in run().items():
        with (BASE/'results'/(key+'.csv')).open('w',newline='',encoding='utf-8-sig') as handle:
            out=csv.DictWriter(handle,fieldnames=rows[0].keys())
            out.writeheader()
            out.writerows(rows)
            print(key,len(rows))

