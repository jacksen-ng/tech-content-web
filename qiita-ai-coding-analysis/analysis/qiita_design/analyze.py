"""Usage: python analyze.py articles.jsonl features.csv results"""
import sys, json, re, unicodedata
from pathlib import Path
from lxml import html
import numpy as np
import pandas as pd
from statsmodels.regression.linear_model import OLS, WLS
from statsmodels.stats.multitest import multipletests

def measure(raw,feat):
    md=len(raw['body'])
    likes=raw['likes_count']
    assert md==int(feat['body_length']) and likes==int(feat['likes_count'])
    tree=html.fragment_fromstring(raw['rendered_body'],create_parent='div')
    for e in tree.xpath('.//script|.//style|.//noscript|.//template|.//svg|.//iframe|.//*[@hidden]'):
        if e.getparent() is not None: e.drop_tree()
    def count(): return len(re.sub(r'\s+', '', tree.text_content()))
    visible=count()
    h2=len(tree.xpath('.//h2'))
    for e in tree.xpath('.//pre|.//table|.//h1|.//h2|.//h3|.//h4|.//h5|.//h6'):
        if e.getparent() is not None: e.drop_tree()
    return dict(markdown=md,html_text=visible,without_blocks=count(),likes=likes,
        heads=int(feat['heading_count']),h2=h2,images=int(feat['image_count']),blocks=int(feat['code_block_count']),
        links=int(feat['link_count']),author=raw['user']['permanent_id'],age=float(feat['article_age_days']),
        followers=int(feat['followers_count']))

patterns = {
'procedure':r'手順|使い方|導入方法|設定方法|設定する|やり方|作り方|始め方|する方法|させる方法|するには|解決方法|対処法|対策方法|構築方法|チュートリアル|ハンズオン|セットアップ|インストール方法|実装方法|入門|ガイド|how to',
'comparison':r'比較|使い分け|違い|比べ|対決|(?<![a-z])vs(?![a-z]|\.?\s*(?:code|studio))|どっち|どちら',
'experience':r'してみた|やってみた|作ってみた|作った|使ってみた|試した|試してみた|触ってみた|振り返|ふりかえ|体験|感想|成功談|失敗談|開発記|導入記|の話|った話|いた話|苦労した|やらかし|ハマった|はまった|備忘録|使った感|使ってわかった|使って分かった|使ってみて'
}
def label(s):
    s=unicodedata.normalize('NFKC',s).lower()
    s=re.sub(r'(?<![a-z])vs\.?\s*code(?![a-z])','vscode',s)
    s=s.replace('価格比較','').replace('比較的','')
    hit=[k for k,v in patterns.items() if re.search(v,s)]
    return hit[0] if len(hit)==1 else ('mixed' if hit else 'other')

def load(source,features):
    F=pd.read_csv(features,dtype={'id':str}).set_index('id',verify_integrity=True)
    rows=[]
    for a in map(json.loads,source.open(encoding='utf8')):
        f=F.loc[a['id']]
        x=measure(a,f)
        t=html.fragment_fromstring(a['rendered_body'],create_parent='div')
        hd=' '.join(h.text_content() for h in t.xpath('.//h2|.//h3'))
        x.update(id=a['id'],title_class=label(a['title']),expanded=label(a['title']+' '+hd),
                 has_table=int(bool(t.xpath('.//table'))),has_steps=int(bool(t.xpath('.//ol'))))
        rows.append(x)
    d=F.join(pd.DataFrame(rows).set_index('id',verify_integrity=True),how='inner').sort_index()
    assert len(d)==len(F)==1000 and d.author.nunique()==679 and not d.isna().any().any()
    for c in ['blocks','links','images','h2','heads']:d['has_'+c]=(d[c]>0).astype(float)
    d['positive']=(d.likes>0).astype(float)
    return d.reset_index(drop=True)
def tab(d,col):
    rows=[]
    for val,v in d.groupby(col,observed=True):
        rows.append(dict(group=str(val),n=len(v),authors=v.author.nunique(),median_md=v.markdown.median(),
                median_text=v.html_text.median(),q1=v.markdown.quantile(.25),q3=v.markdown.quantile(.75),
                n_md700=(v.markdown<=700).sum(),n_text700=(v.html_text<=700).sum(),median_likes=v.likes.median(),
                likes_positive=v.positive.sum(),median_heads=v.heads.median(),median_h2=v.h2.median(),
                **{k:int(v[k].sum()) for k in ['has_table','has_steps','has_images','has_blocks','has_links','has_h2']}))
    return pd.DataFrame(rows)
def save(x,name):
    pd.DataFrame(x).to_csv(out/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.9g')

def fit(X,y,d,weighted=False,classic=False):
    assert np.linalg.matrix_rank(X)==X.shape[1]
    m=WLS(y,X,weights=1/d.groupby('author').author.transform('size')) if weighted else OLS(y,X)
    return m.fit() if classic else m.fit(cov_type='cluster',cov_kwds=dict(groups=d.author,use_correction=True,df_correction=True),use_t=True)
def contrasts(m,vals):
    return np.array([vals.get(i,0) for i in m.params.index])
def test(m,vals):
    t=m.t_test(contrasts(m,vals))
    return dict(b=t.effect.item(),lo=t.conf_int()[0,0],hi=t.conf_int()[0,1],p=t.pvalue.item())
def joint(m,names):
    return float(m.f_test(np.array([contrasts(m,{k:1}) for k in names])).pvalue)
def control(d,followers=True):
    X=pd.DataFrame({'const':1.,'age':d.age/d.age.std()},index=d.index)
    if followers:X['followers']=d.followers_log/d.followers_log.std()
    for col,ref in [('post_hour_band','morning'),('post_weekday','Mon')]:
        for name in sorted(set(d[col])-{ref}):X[name]=(d[col]==name).astype(float)
    return X
def rcs(z,knots):
    a,b,c,e=knots
    pos=lambda v: np.maximum(z-v,0.)**3
    return [(pos(k)-(e-k)/(e-c)*pos(c)+(c-k)/(e-c)*pos(e))/(e-a)**2 for k in (a,b)]

def evaluate(d,key,metric='markdown',followers=True,weighted=False,log_counts=False,h2=False):
    X=control(d,followers)
    y=np.log1p(d.likes)
    L=np.log(d[metric])
    X['length']=(L-L.mean())/L.std()
    for k in ['blocks','heads','images','links','tag_count']:
        v=d['h2'] if (h2 and k=='heads') else d[k]
        if log_counts and k!='tag_count':v=np.log1p(v)
        X[k]=(v-v.mean())/v.std()
    def record(m,term,model='base',c=None):
        estimates.append(dict(scenario=key,model=model,n=len(d),accounts=d.author.nunique(),r2=m.rsquared,term=term,
                                   **test(m,{term:1} if c is None else c)))
    if key=='main':
        m0=fit(X,y,d,classic=True)
        assert round(m0.rsquared,3)==.278
        for n in ['length','heads','images','blocks','links','tag_count']:record(m0,n,'classic')
    m=fit(X,y,d,weighted)
    for n in ['length','heads','images','blocks','links','tag_count']:record(m,n)
    S=X.copy()
    knots=X.length.quantile([.05,.35,.65,.95]).values
    S['nl1'],S['nl2']=rcs(X.length,knots)
    s=fit(S,y,d,weighted)
    tests=dict(scenario=key,n=len(d),accounts=d.author.nunique(),r2linear=m.rsquared,r2spline=s.rsquared,
               curve_p=joint(s,['nl1','nl2']))
    def coords(n):
        x=(np.log(n)-L.mean())/L.std()
        return np.array([x,*rcs(x,knots)])
    for a,b in [(600,700),(700,800),(700,1400),(1500,3000),(3000,6000),(6000,12000),(12000,24000)]:
        record(s,f'{a}_to_{b}','curve',dict(zip(['length','nl1','nl2'],coords(b)-coords(a))))
    for cut in (600,700,800):
        H=X.copy()
        H['change']=np.maximum(L-np.log(cut),0.)
        u=fit(H,y,d,weighted)
        tests['break_'+str(cut)]=u.pvalues['change']
        record(u,str(cut),'slope_change',{'change':np.log(2)})
    # Flexible main length and simultaneous interactions; counts transformed for skew in these models.
    I=S.drop(columns=['images','heads']).copy()
    I['image_present']=d.has_images
    I['log_heads']=np.log2(1+(d.h2 if h2 else d.heads))
    I['log_heads']-=I.log_heads.mean()
    I['img_x_len']=I.image_present*np.log2(d[metric]/4000)
    I['head_x_len']=I.log_heads*np.log2(d[metric]/4000)
    u=fit(I,y,d,weighted)
    for t in ['img_x_len','head_x_len']:
        tests[t]=u.pvalues[t];record(u,t,'interaction')
    for cut in [700,2000,4000,8000,16000]:
        for feature,inter in [('image_present','img_x_len'),('log_heads','head_x_len')]:
            record(u,feature+'_'+str(cut),'simple_slope',{feature:1,inter:np.log2(cut/4000)})
    K=S.copy()
    for k in ['images','heads']:K[k+'_x_len']=K[k]*X.length
    u=fit(K,y,d,weighted)
    for t in ['images_x_len','heads_x_len']:record(u,t,'count_interaction')
    omnibus.append(tests)
if __name__=='__main__':
    source,features,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True,parents=True)
    d=load(source,features)
    types=['procedure','comparison','experience']
    for metric in ['markdown','html_text']:
        d['band']=pd.cut(d[metric],[0,700,1000,2000,4000,8000,16000,np.inf])
        save(tab(d,'band'),'bands_'+metric)
        for cap in [700,1000]:
            v=d[d[metric]<=cap]
            save(tab(v,'has_images'),'image_'+metric+str(cap))
    for field in ['title_class','expanded']:
        save(tab(d,field),field)
    estimates=[];omnibus=[]
    for k,kwargs in [('main',{}),('html',dict(metric='html_text')),('no_followers',dict(followers=False)),
                     ('equal_author',dict(weighted=True)),('log_counts',dict(log_counts=True)),('H2',dict(h2=True))]:
        evaluate(d,k,**kwargs)
    evaluate(d[~d.author.duplicated(keep=False)],'single_post')
    evaluate(d[d.author!=d.author.value_counts().idxmax()],'omit_top_author')
    evaluate(d[d.markdown<d.markdown.max()],'omit_longest_one')
    evaluate(d[d.markdown<=d.markdown.quantile(.99)],'trim_longest')
    evaluate(d[d.likes<=d.likes.quantile(.99)],'trim_most_liked')
    evaluate(d[d.index!=d.loc[d.markdown<=700,'likes'].idxmax()],'omit_short_hit')
    evaluate(d[d.title_class.isin(types)],'clear_titles')
    # Additional comparisons for model sensitivity and table/figure use
    more=[]
    for field in ['title_class','expanded']:
        v=d[d[field].isin(types)]
        for k in ['has_table','has_steps','has_images','has_blocks','has_links']:
            X=control(v)
            X['ln_len']=np.log(v.markdown)
            for c in types[1:]:X[c]=(v[field]==c).astype(float)
            m=fit(X,v[k],v)
            row=dict(field=field,outcome=k,n=len(v),joint=joint(m,types[1:]))
            for name,con in [('compare_vs_procedure',{'comparison':1}),('experience_vs_procedure',{'experience':1}),
                             ('compare_vs_experience',{'comparison':1,'experience':-1})]:
                row.update({name+'_'+a:b for a,b in test(m,con).items()})
            more.append(row)
    more=pd.DataFrame(more)
    more['holm_5']=more.groupby('field').joint.transform(lambda p:multipletests(p,method='holm')[1])
    save(more,'types_adjusted')
    cutrows=[]
    for metric in ['markdown','html_text']:
        for cap in [600,700,800,1000,2000]:
            v=d[d[metric]<=cap]
            cutrows.append(dict(metric=metric,cap=cap,n=len(v),authors=v.author.nunique(),like_n=v.positive.sum(),
                    median_likes=v.likes.median(),likes_sum=v.likes.sum(),max_likes=v.likes.max(),
                    h2_none=(v.h2==0).sum(),h2_1to3=v.h2.between(1,3).sum(),h2_more=(v.h2>3).sum(),
                    any_visual_code_link=((v.images+v.blocks+v.links)>0).sum()))
    save(cutrows,'cutoffs')
    save(estimates,'coefficients')
    save(omnibus,'tests')
    results=[]
    for field in ['title_class','expanded']:
        v=d[d[field].isin(types)]
        for k in ['markdown','html_text','has_table','has_steps','has_images','has_blocks','has_links']:
            X=pd.DataFrame({'const':1.,**{c:(v[field]==c).astype(float) for c in types[1:]}},index=v.index)
            y=np.log(v[k]) if k in ('markdown','html_text') else v[k]
            m=fit(X,y,v)
            row=dict(field=field,outcome=k,n=len(v),joint=joint(m,types[1:]))
            for name,con in [('compare_vs_procedure',{'comparison':1}),('experience_vs_procedure',{'experience':1}),
                             ('compare_vs_experience',{'comparison':1,'experience':-1})]:
                row.update({name+'_'+a:b for a,b in test(m,con).items()})
            results.append(row)
    res=pd.DataFrame(results)
    res['holm_7']=res.groupby('field').joint.transform(lambda p:multipletests(p,method='holm')[1])
    save(res,'type_tests')
    ts=pd.DataFrame(omnibus).iloc[0]
    tests={k:ts[k] for k in ['curve_p','break_600','break_700','break_800','img_x_len','head_x_len']}
    tests['title_length']=res.joint.iloc[0]
    save(dict(term=list(tests.keys()),raw=list(tests.values()),holm_7=multipletests(list(tests.values()),method='holm')[1]),'main_tests')
    reps=d.author.value_counts()
    save([dict(articles=len(d),accounts=len(reps),repeat_accounts=(reps>1).sum(),max_articles=reps.max(),
               longest=d.markdown.max(),max_blocks=d.blocks.max(),max_heads=d.heads.max())],'sample')
    groups=[]
    formats=[]
    for metric in ('markdown','html_text'):
        for a in (700,1000):
            v=d[d[metric]<=a].copy()
            v['h2_class']=pd.cut(v.h2,[-1,0,3,np.inf],labels=['none','one_to_three','four_plus'])
            groups.append(tab(v,'h2_class').assign(metric=metric,upper=a))
        for variant in ['all','log_counts','equal_author','omit_longest']:
            v=d[d.markdown<d.markdown.max()] if variant=='omit_longest' else d
            X=control(v)
            for k in ['blocks','heads','images','links','tag_count']:
                X[k]=np.log1p(v[k]) if variant=='log_counts' and k!='tag_count' else v[k]
            X['log_length']=np.log(v[metric])
            X['has_table']=v.has_table
            X['has_steps']=v.has_steps
            m=fit(X,np.log1p(v.likes),v,variant=='equal_author')
            for name in ['has_table','has_steps']:
                formats.append(dict(metric=metric,variant=variant,name=name,**test(m,{name:1})))
    save(pd.concat(groups),'short_h2')
    save(formats,'format_likes')
