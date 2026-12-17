"""Check all draws using statsmodels. Run after resample.py with same three arguments."""
from pathlib import Path
import numpy as np, pandas as pd, sys
from statsmodels.regression.linear_model import OLS, WLS
from resample import load,names
a,b,folder=map(Path,sys.argv[1:])
d=load(a,b)
x=d[names].copy().astype(float)
x.body_length=np.log(x.body_length)
x=x.to_numpy()
z=pd.get_dummies(d[['post_hour_band','post_weekday']],drop_first=True,dtype=float)
z['const']=1.
z=z.to_numpy()
y=np.log1p(d.likes_count.to_numpy())
def model(i,weights=None):
    x0=x[i]
    X=np.column_stack([(x0-x0.mean(0))/x0.std(0,ddof=1), z[i]])
    if weights is None: return OLS(y[i],X).fit(cov_type='HC3',use_t=True)
    return WLS(y[i],X,weights=weights).fit()
def eq(a,b): np.testing.assert_allclose(a,b,atol=1e-9,rtol=1e-9)
summ=pd.read_csv(folder/'summary.csv',index_col=0).loc[names]
eq(model(slice(None)).params[:8],summ.reference)
eq(model(slice(None),1/d.groupby('account').account.transform('size')).params[:8],summ.equal_author)
groups=[v.index.to_numpy() for _,v in d.groupby('account',sort=True)]
rng=np.random.default_rng(20250101)
r=pd.read_csv(folder/'draws.csv')
p=pd.read_csv(folder/'paired_draws.csv')
inds=rng.integers(low=0,high=[len(v) for v in groups],size=(1000,679))
selections=np.array([v[inds[:,j]] for j,v in enumerate(groups)]).T
j=next(j for j,v in enumerate(groups) if d.body_length.idxmax() in v)
for l,i in enumerate(selections):
    m=model(i)
    eq(m.params[:8],r.loc[l,names])
    eq(m.rsquared,r.r2.iloc[l])
    eq(m.conf_int()[:8],np.array([r.loc[l,[k+s for k in names]] for s in ('_lo_hc3','_hi_hc3')]).T)
    i2=i.copy()
    i2[j]=groups[j][1-inds[l,j]]
    for arr,m0 in [(i,m),(i2,model(i2))]:
        prefix='with_' if d.body_length.idxmax() in arr else 'without_'
        eq(m0.params[:8],p.loc[l,['sample_'+prefix+k for k in names]])
        eq(m0.params[:8]*x.std(0,ddof=1)/x[arr].std(0,ddof=1),p.loc[l,['fixed_'+prefix+k for k in names]])
print('PASS: full and weighted estimates, 1000 OLS draws with R2 and HC3 intervals, 1000 paired contrasts on both scales.')
