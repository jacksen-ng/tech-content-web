"""Paired, tie-aware tests. All p-values include the observed outcome."""
from collections import Counter
from itertools import permutations
from math import comb
import numpy as np
from scipy import stats

def holm(p):
    p=np.asarray(p,float)
    k=len(p)
    idx=np.argsort(p)
    result=np.empty(k)
    result[idx]=np.minimum(1,np.maximum.accumulate(p[idx]*np.arange(k,0,-1)))
    # Independent single-step verification for every ordered hypothesis
    for j,i in enumerate(idx):
        assert abs(result[i]-min(1,max(p[h]*(k-r) for r,h in enumerate(idx[:j+1]))))<1e-12
    return result

def correct(rows,p='p',key='holm'):
    for r,v in zip(rows,holm([a[p] for a in rows])):
        r[key]=v

def friedman(x):
    chi,p=stats.friedmanchisquare(*x.T)
    # Doubled, centred within-person midranks. Last coordinate equals minus first two.
    z=np.rint(2*stats.rankdata(x,axis=1)-4).astype(int)
    obs=int(sum(z.sum(axis=0)**2))
    assert np.isclose(chi,2*obs/(z*z).sum())
    dist=Counter({(0,0):1})
    for row in z.tolist():
        step=Counter((a,b) for a,b,c in permutations(row))
        nextdist=Counter()
        for (a,b),count in dist.items():
            for (u,v),freq in step.items():
                nextdist[a+u,b+v]+=freq*count
        dist=nextdist
    assert sum(dist.values())==6**len(x)
    extreme=sum(count for (a,b),count in dist.items() if a*a+b*b+(a+b)**2>=obs)
    return dict(chi2=chi,df=2,W=chi/(2*len(x)),p=p,exact=extreme/6**len(x),
                all_equal=int((np.ptp(x,axis=1)==0).sum()))

def vote(count):
    n=sum(count)
    chi,p=stats.chisquare(count)
    observed=sum(v*v for v in count)
    total=extreme=0
    for a in range(n+1):
        for b in range(n-a+1):
            w=comb(n,a)*comb(n-a,b)
            total+=w
            if a*a+b*b+(n-a-b)**2>=observed:
                extreme+=w
    assert total==3**n
    return dict(chi2=chi,df=2,p=p,exact=extreme/total)

