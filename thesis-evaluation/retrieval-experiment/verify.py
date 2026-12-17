"""Offline integrity and count checks for the supplied pilot; Python 3.10+ standard library."""
from pathlib import Path
import hashlib, re, json, zipfile, csv, sys
root=Path(__file__).resolve().parent/'private'
def digest(b):
    return hashlib.sha256(b.encode() if isinstance(b,str) else b).hexdigest()
def csvrows(n):
    with (root/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
if not __debug__:sys.exit('Run without -O')
if len(sys.argv)>2:sys.exit('python3 verify.py [PATH_TO_ORIGINAL_ZIP]')
source=Path(sys.argv[1]) if len(sys.argv)==2 else root/'original.zip'
if not source.is_file():sys.exit('Missing original run. See prepare_local.py.')
assert digest(source.read_bytes())=='9bfd116e23a2cbd5fcdd814319fd1e4410c5b0c7dad561ee4b4e62a5fdab5963'
for line in (root/'blind_lock.sha256').read_text(encoding='utf-8').splitlines():
    sha,name=line.split('  ')
    assert digest((root/name).read_bytes())==sha
z=zipfile.ZipFile(source)
assert z.testzip() is None
def get(name):return json.loads(z.read(name+'.json'))
r=get('run')
a=get('audit')
ev=get('evidence')['facts']
calls=get('calls')
assert [c['condition'] for c in calls]==r['order']==['r2','none','r2_web']
assert sum(c['input_tokens'] for c in calls)==r['tokens_in']==12878
assert sum(c['output_tokens'] for c in calls)==r['tokens_out']==3040
assert len(calls)==3
for i,c in enumerate(calls,1):
    k=c['condition']
    record=csvrows('conditions.csv')[i-1]
    assert c['type']=='article' and c['finish']=='stop' and c['actual_model']==r['model']
    assert c['input_tokens']==int(record['input_tokens']) and c['output_tokens']==int(record['output_tokens'])
    s,u=[m['content'] for m in c['messages']]
    assert {'system':s,'user':u}==get('prompts')[k]
    assert digest(u)==a[k]['user_hash']==a['none']['user_hash']
    assert digest(s)==a[k]['system_hash']
    common=re.sub('【取得済みの根拠.*?(?=【主要ツールの提供元)','',s,flags=re.S)
    common=re.sub('\n\n【関連記事の構造分析】.*?(?=\n\n\n【分析データ)','',common,flags=re.S)
    assert common==get('prompts')['none']['system'] and digest(common)==a[k]['common_hash']
    seen=[f for f in ev if f['source_url'] in s]
    assert [f['source_url'] for f in seen]==a[k]['source_urls']
    assert all(f['source_title'] in s and f['source_title']==f['claim'] for f in seen)
    assert not any(f['snippet'] in s+u for f in ev)
    t=z.read(f'blind/text_{i}.md').decode()
    assert digest(t)==record['final_sha256']
    # This exact check is specific to the three prose-only samples.
    raw=c['output']
    assert not re.search(r'^ *(?:\x60\x60\x60|~~~)',raw,re.M)
    notice='この手順の確認方法は著者が未確認です。'
    v=re.sub('^## 確認方法\n\\s*'+notice+'\n?','',raw,flags=re.M)
    assert re.sub(r'\n{3,}','\n\n',v.replace(notice,'')).strip()==t
    body=sum(len(re.sub(r'\s','',re.sub(r'[#*_\x60>|\-\[\]()!:]','',re.sub(r'\]\([^)]*\)',']',l.strip())))) for l in t.splitlines() if not l.startswith('# '))
    assert body==int(record['body_chars'])
    claims=[row for row in csvrows('blind_claims.csv') if row['text_id']==f'T{i}']
    assert len(claims)==[10,11,10][i-1] and all(row['exact_excerpt'] in t for row in claims)
    statuses=[row['rating'] for row in csvrows('blind_steps.csv') if row['text_id']==f'T{i}']
    assert len(statuses)==6 and statuses.count('充分')==[2,5,2][i-1]
    assert [f['source_url'] for f in seen if f['source_url'] in t]==(['https://code.claude.com/docs/ja/vs-code'] if i==3 else [])
    print('T',i,k,'input',c['input_tokens'],'output',c['output_tokens'],'body',body,'candidates',len(seen),'full steps',statuses.count('充分'))
print('OK. Local file, prompt, excerpt and count checks only. No API or human ratings.')
