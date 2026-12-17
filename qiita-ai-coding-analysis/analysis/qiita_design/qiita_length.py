"""Run with Python 3 and lxml. Pass articles.jsonl, features.csv and an output directory."""
from pathlib import Path
import csv, json, re, sys
from statistics import mean,median
from lxml import html


def save(name, rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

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

def summary(metric,series,lo,hi):
    r=[a for a in rows if lo<=a[metric]<=hi]
    def col(k):return [a[k] for a in r]
    likes=col('likes')
    n=len(r)
    if not n: return
    return dict(metric=metric,series=series,min_inclusive=lo,max_inclusive=hi if hi<10**9 else '',n=n,
        sample_pct=round(n*100/len(rows),2),authors=len(set(col('author'))),median_chars=median(col(metric)),
        median_likes=median(likes),mean_likes=round(mean(likes),3),positive_n=sum(x>0 for x in likes),
        positive_pct=round(100*sum(x>0 for x in likes)/n,2),likes_sum=sum(likes),max_likes=max(likes),
        median_heads=median(col('heads')),median_h2=median(col('h2')),no_h2=col('h2').count(0),
        h2_1_to_3=sum(1<=x<=3 for x in col('h2')),h2_4_plus=sum(x>3 for x in col('h2')),
        has_image=sum(x>0 for x in col('images')),has_code_block=sum(x>0 for x in col('blocks')),
        has_link=sum(x>0 for x in col('links')),
        has_image_code_or_link=sum(a['images']+a['blocks']+a['links']>0 for a in r),
        median_followers=median(col('followers')),median_age_days=round(median(col('age')),2))

if __name__=='__main__':
    source,features,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    with features.open(encoding='utf-8-sig') as f: F=list(csv.DictReader(f))
    rem={a['id']:a for a in F}
    assert len(rem)==len(F)==1000
    rows=[]
    with source.open(encoding='utf-8-sig') as f:
        for line in f:
            a=json.loads(line)
            rows.append(measure(a,rem.pop(a['id'])))
    assert not rem and len(rows)==1000
    result=[]
    for m in ['markdown','html_text','without_blocks']:
        for s,intervals in [('all',[(0,10**9)]),('cap',[(0,t) for t in [500,600,700,800,1000]]),
                        ('target',[(500,600)]),('above',[(701,10**9)]),
                        ('bands',[(0,499),(500,600),(601,700),(701,800),(801,1000),(1001,2000),(2001,4000),(4001,8000),(8001,10**9)])]:
            for lo,hi in intervals:
                item=summary(m,s,lo,hi)
                if item:result.append(item)
    save('summary.csv',result)
