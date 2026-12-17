from pathlib import Path
from types import SimpleNamespace
import json, csv, sys
import os
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(os.getenv("THESIS_BACKEND") or ROOT.parents[1]/"backend").resolve()))
from library.search import score_by_title
from library.publishers import all_publishers
from agents.knowledge_agent import _MAX_LIBRARY_SCAN
from agents.content_agent import _RELATED_SCAN_LIMIT, _RELATED_FETCH_LIMIT
brief=json.loads((ROOT/'brief.json').read_text(encoding='utf-8'))
def load(name):
    return json.loads((ROOT/'snapshot'/name).read_text(encoding='utf-8'))
def corpus():
    data={}
    for pub in load('publishers.json')['publishers']:
        k=pub['key']
        rows=[]
        for start in range(0,pub['post_count'],200):
            page=load(f'{k}_{start}.json')
            assert page['publisher']==k and page['total']==pub['post_count']
            rows.extend(SimpleNamespace(**p) for p in page['posts'])
        assert len(rows)==pub['post_count']
        data[k]=rows
    return data
def rank(data, q, limit):
    return sorted([pair for k in all_publishers() for pair in score_by_title(q,data[k][:limit])],key=lambda x:-x[0])
def run(out):
    out.mkdir(exist_ok=True,parents=True)
    data=corpus()
    print('Records', {k:len(v) for k,v in data.items()})
    queries=[brief['topic'],'Claude Code を VS Code で使う方法','Claude Codeの利用方法','OpenAI APIキーの管理方法','Google AI Studioを使った地図アプリの試作','AIに短いPythonコードをわかりやすく説明してもらう方法','AI に短い Python コードをわかりやすく説明してもらう方法']
    with (out/'retrieval.csv').open('w',newline='',encoding='utf-8-sig') as f,(out/'top_hits.csv').open('w',newline='',encoding='utf-8-sig') as g:
        w=csv.writer(f);t=csv.writer(g)
        w.writerow(['id','query','tokens','raw_matches_873_rows','fact_pool','fact_matches','fact_top','structure_pool','structure_matches','structure_top','common'])
        t.writerow(['id','path','rank','score','source','slug','title','url'])
        for i,q in enumerate(queries,1):
            full=rank(data,q,10**6);a=rank(data,q,_MAX_LIBRARY_SCAN);b=rank(data,q,_RELATED_SCAN_LIMIT)
            ranked={'fact':a[:5],'structure':b[:_RELATED_FETCH_LIMIT]}
            common=len({p.url for _,p in ranked['fact']}&{p.url for _,p in ranked['structure']})
            row=[i,q,' | '.join(s.lower() for s in q.split() if len(s)>=2),len(full),sum(len(v[:_MAX_LIBRARY_SCAN]) for v in data.values()),len(a),len(ranked['fact']),sum(len(v[:_RELATED_SCAN_LIMIT]) for v in data.values()),len(b),len(ranked['structure']),common]
            print(row);w.writerow(row)
            for mode,hits in ranked.items():
                for j,(sc,p) in enumerate(hits,1):
                    t.writerow([i,mode,j,sc,p.source,p.slug,p.title,p.url])
                    if i<=2: print(mode,sc,p.title)
if __name__=='__main__': run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results')
