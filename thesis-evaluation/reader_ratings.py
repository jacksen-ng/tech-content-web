"""Descriptive summaries of experiment 1. No independence assumption across articles."""
import csv
import json
from pathlib import Path

KEY = ((2, 3), (2, 3), (1, 2))

def calculate(rows):
    articles = []
    for row in rows:
        for i, key in enumerate(KEY, 1):
            def answer(name):
                return int(row[f'a{i}_{name}'])
            correct = [int(answer(f'q{k}') == val) for k, val in enumerate(key, 1)]
            articles.append(dict(participant=row['id'], article=i, group=row['group'],
                done=answer('read') == 1, hits=correct, score=sum(correct),
                programming=row['programming'], reading=row['reading_frequency'],
                clarity=answer('readability'), try_score=answer('try'),
                comment=answer('comment')))
    def count(group):
        return len({x['participant'] for x in group})
    items = {}
    for j in range(6):
        sample = [x for x in articles if x['article']==j//2+1]
        items[f'Q{5+j:02}'] = {
            label: [sum(x['hits'][j%2] for x in s),len(s)]
            for label,s in [('all',sample),('read',[x for x in sample if x['done']]),
                            ('incomplete',[x for x in sample if not x['done']])]}
    background = {}
    for name, groups in [('programming',('4','1','2','3')), ('reading',('1234','5'))]:
        background[name] = {}
        for codes in groups:
            sub = [x for x in articles if x[name] in codes]
            n=count(sub)
            assert len(sub)==3*n
            sums = [sum(x['hits'][j%2] for x in sub if x['article']==j//2+1) for j in range(6)]
            background[name][codes] = dict(n=n,n_A=count([x for x in sub if x['group']=='A']),
                  per_item=sums,mean_per_six=sum(sums)/n if n else None)
    def describe(sub):
        joint = [x for x in sub if x['try_score']<=3 and x['score']==2]
        return dict(n=len(sub), participants=count(sub),
             both_correct_try_lte3_n_people=count(joint),
             both_correct_try_1_2_3=[sum(x['try_score']==k for x in joint) for k in range(1,4)],
             correct_0_1_2=[sum(x['score']==k for x in sub) for k in range(3)],
             try_low_mid_high=[sum(x['try_score'] in k for x in sub) for k in ((1,2),(3,),(4,5))],
             try_lte3_participants=count([x for x in sub if x['try_score']<=3]),
             both_correct_and_try_lte3=sum(x['try_score']<=3 and x['score']==2 for x in sub),
             not_both_and_try_lte3=sum(x['try_score']<=3 and x['score']<2 for x in sub))
    clarity = {str(k):describe([x for x in articles if x['clarity']==k]) for k in range(1,6)}
    for key,sub in [('high',[x for x in articles if x['clarity']>=4]),('read_high',[x for x in articles if x['done'] and x['clarity']>=4])]:
        clarity[key]=describe(sub)
    comments={x['participant'] for x in articles if x['comment']}
    reasons={r['id'] for r in rows if r['best_reason']=='1'}
    return dict(items=items,background=background,clarity=clarity,
            text=dict(q15_entries=sum(x['comment'] for x in articles),q15_unique=len(comments),
                      q17_unique=len(reasons),either=len(comments|reasons)))

if __name__=='__main__':
    with (Path(__file__).resolve().parent / 'data' / 'experiment1.csv').open(encoding='utf-8-sig',newline='') as f:
        print(json.dumps(calculate(list(csv.DictReader(f))),indent=2))
