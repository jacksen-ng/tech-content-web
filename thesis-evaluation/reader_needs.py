"""Reproduce Tables 5.12–5.15 from the two separate, anonymized response tables."""
import csv
import json
from pathlib import Path

def summarize(rows):
    def counts(group, keys):
        return {k:sum(k in r['additions'] for r in group) for k in keys}
    def subset(group, keys):
        return dict(n=len(group), **counts(group, keys))

    lengths = [r for r in rows if r[r['best'] + '_length']=='2']
    long_c = [r for r in rows if r['C_length']=='3']
    return {
        'q11':subset(rows,'ABCDEFGHIJ'),
        'mixed_none':sum('I' in r['additions'] and len(r['additions'])>1 for r in rows),
        'q03_q11':[subset([r for r in rows if r['reading_frequency'] in codes], 'ABEF')
                   for codes in ('1234','5')],
        'q02_q11':[subset([r for r in rows if r['programming']==code], 'B')
                   for code in '123'],
        'q08_q07_q11':dict(subset(lengths,'BECF'),
                          want=sum(bool(set(r['additions'])-{'I'}) for r in lengths)),
        'q07_q06':dict(n=len(long_c), high=sum(int(r['C_quality'])>=4 for r in long_c)),
        'q10':sum(int(r['reason']) for r in rows),
        'q12_within_theme':sum(int(r['overall_comment']) for r in rows)
    }

def main():
    for theme in (1,2):
        with (Path(__file__).resolve().parent / 'data' / f'experiment2-theme{theme}.csv').open(encoding='utf-8-sig',newline='') as data:
            yield summarize(list(csv.DictReader(data)))

if __name__=='__main__':
    print(json.dumps(list(main()),indent=2))
