"""Run: python resample.py articles.jsonl features.csv output_folder"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
import pandas as pd
from scipy.stats import t
SEED=20250101
N=1000
names=['followers_log','article_age_days','body_length','code_block_count','heading_count','link_count','image_count','tag_count']
time={'post_hour_band':['morning','afternoon','evening','late_night'],'post_weekday':['Mon','Tue','Wed','Thu','Fri','Sat','Sun']}
def load(a,b):
    d=pd.read_csv(b,dtype={'id':str})
    raw=[]
    with a.open(encoding='utf8') as f:
        for r in map(json.loads,f):
            raw.append((r['id'],r['user']['permanent_id'],len(r['body']),r['likes_count']))
    raw=pd.DataFrame(raw,columns=['id','account','length_src','likes_src'])
    df=d.merge(raw,validate='one_to_one').sort_values(['account','id']).reset_index(drop=True)
    assert len(df)==len(d)==len(raw)==1000 and df.account.notna().all()
    assert df['length_src'].equals(df['body_length']) and df['likes_src'].equals(df['likes_count'])
    assert np.allclose(df.followers_log,np.log1p(df.followers_count),atol=5.1e-7,rtol=0)
    for col,v in time.items(): assert df[col].isin(v).all()
    return df
def prepare(d):
    x=d[names].to_numpy(dtype=float,copy=True)
    x[:,2]=np.log(x[:,2])
    y=np.log1p(d.likes_count.to_numpy(dtype=float))
    extra=np.column_stack([np.ones(len(d))]+[(d[k]==v).to_numpy(dtype=float) for k,vs in time.items() for v in vs[1:]])
    return x,extra,y
def design(i):
    x=X[i];sd=x.std(axis=0,ddof=1)
    return np.column_stack(((x-x.mean(axis=0))/sd,E[i])),sd
def fit(i,w=None):
    z,sd=design(i); y=Y[i]
    if w is None:w=np.ones(len(i))
    r=np.sqrt(w)
    A=z*r[:,None]
    q,R=np.linalg.qr(A,mode='reduced')
    assert np.abs(np.diag(R)).min()>1e-8
    beta=np.linalg.solve(R,q.T@(y*r))
    residual=(y-z@beta)*r
    r2=1-residual@residual/(w@((y-np.average(y,weights=w))**2))
    b=beta[:len(names)]
    # HC3 intervals for a single draw only. They do not measure selection variability.
    inv=np.linalg.solve(R,q.T)[:len(names)]
    leverage=np.sum(q*q,axis=1)
    se=np.sqrt(np.sum((inv*(residual/(1-leverage)))**2,axis=1))
    bound=t.ppf(.975,len(y)-len(beta))*se
    return b,r2,b*SD/sd,b-bound,b+bound
def summary(vals,base):
    data=pd.DataFrame(dict(reference=base,mean=vals.mean(0),median=np.median(vals,axis=0),
              p025=np.quantile(vals,.025,axis=0),p975=np.quantile(vals,.975,axis=0),
              positive_n=(vals>0).sum(0),negative_n=(vals<0).sum(0),
              same_sign_pct=(np.sign(vals)==np.sign(base)).mean(0)*100),index=names)
    data.index.name='term'
    return data
def save(df,name,index=True):
    df.to_csv(out/(name+'.csv'),index=index,float_format='%.10g',encoding='utf-8-sig')
if __name__=='__main__':
    a,b,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True,parents=True)
    df=load(a,b)
    X,E,Y=prepare(df)
    SD=X.std(axis=0,ddof=1)
    accounts=df.account.to_numpy()
    ids,starts,sizes=np.unique(accounts,return_index=True,return_counts=True)
    assert len(ids)==679 and (sizes==1).sum()==544 and sizes.max()==23
    orig=fit(np.arange(len(df)))
    weighted=fit(np.arange(len(df)),1/np.repeat(sizes,sizes))
    assert abs(orig[1]-.278115913)<1e-8 and abs(weighted[1]-.265033234)<1e-8
    biggest=df.body_length.idxmax()
    group=np.where(ids==accounts[biggest])[0].item()
    assert sizes[group]==2
    alt=starts[group]+1-(biggest-starts[group])
    rng=np.random.Generator(np.random.PCG64(SEED))
    idx=starts+rng.integers(0,sizes,size=(N,len(ids)))
    assert (accounts[idx]==ids).all()
    inc=idx[:,group]==biggest
    raw=[];other=[]
    for ix in idx:
        raw.append(fit(ix))
        flip=ix.copy();flip[group]=alt if ix[group]==biggest else biggest
        other.append(fit(flip))
    B,r2,Bfixed,lo,hi=map(np.array,zip(*raw))
    otherB,otherr2,otherFixed,_,_=map(np.array,zip(*other))
    result=summary(B,orig[0])
    result.insert(1,'equal_author',weighted[0])
    result['hc3_excludes_zero_same_sign_n']=np.where(orig[0]>0,lo>0,hi<0).sum(0)
    save(result,'summary')
    print(result.round(4).to_string())
    save(summary(Bfixed,orig[0]),'fixed_scale')
    draws=pd.DataFrame(dict(draw=np.arange(1,N+1),longest_selected=inc.astype(int),r2=r2))
    for j,k in enumerate(names):
        draws[k]=B[:,j];draws[k+'_lo_hc3']=lo[:,j];draws[k+'_hi_hc3']=hi[:,j]
    save(draws,'draws',False)
    paired=pd.DataFrame({'draw':np.arange(1,N+1)})
    for lab,arr,arr2 in [('sample',B,otherB),('fixed',Bfixed,otherFixed)]:
        on=np.where(inc[:,None],arr,arr2)
        off=np.where(inc[:,None],arr2,arr)
        for j,k in enumerate(names):
            paired[lab+'_with_'+k]=on[:,j];paired[lab+'_without_'+k]=off[:,j]
        summ=summary(on,orig[0]).add_prefix('with_').join(summary(off,orig[0]).add_prefix('without_'))
        summ['median_paired_change']=np.median(on-off,axis=0)
        save(summ,'pair_'+lab)
        print(lab,summ[['with_median','without_median','with_same_sign_pct','without_same_sign_pct','median_paired_change']].round(4).to_string())
    save(paired,'paired_draws',False)
    audit=dict(seed=SEED,draws=N,n_articles=len(df),n_accounts=len(ids),missing_author_ids=int(df.account.isna().sum()),
               singletons=int((sizes==1).sum()),repeat_accounts=int((sizes>1).sum()),max_count=int(sizes.max()),
               longest_selected_n=int(inc.sum()),longest_length=int(df.body_length.max()),other_length=int(df.body_length[alt]),
               unique_draws=len(np.unique(idx,axis=0)),sample_size=idx.shape[1],
               r2={'original':orig[1],'equal_author':weighted[1],'mean':r2.mean(),'median':np.median(r2),
               'p025':np.quantile(r2,.025),'p975':np.quantile(r2,.975)},
               input_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [a,b]})
    print(audit)
    (out/'audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
