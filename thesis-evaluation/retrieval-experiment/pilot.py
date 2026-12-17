"""One fixed topic, three dynamic retrieval settings. No deployment or writes to the app."""
import os, sys, json, argparse, re, hashlib, csv, io, logging, zipfile, secrets, random
from pathlib import Path
from datetime import datetime, timezone
from dataclasses import asdict
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import quote
from importlib.metadata import version
ROOT=Path(__file__).resolve().parent
BACKEND=Path(os.getenv("THESIS_BACKEND") or ROOT.parents[1]/"backend").resolve()
sys.path[:0]=[str(BACKEND),str(ROOT)]
REV='1c2f3f740fe5af193ff46cab0d14d8b8e77eca9d'
BASE='https://tech-content-backend.vercel.app/library/posts/'
def digest(t):return hashlib.sha256(t.encode()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def dump(obj):return json.dumps(obj,ensure_ascii=False,indent=2,default=str)
class Stop(Exception):pass
def load_config():
    from dotenv import dotenv_values
    file=os.environ.get('PHASE20C_ENV')
    opts=[Path(file).expanduser()] if file else [ROOT/'.env']
    path=next((p for p in opts if p.is_file()),None)
    if file and not path: raise Stop('The file set in PHASE20C_ENV does not exist.')
    if os.getenv("PHASE20C_VERCEL")=="1":
        path=None
    values=dotenv_values(path,interpolate=False) if path else {}
    for k in ('OPENAI_API_KEY','SERPER_API_KEY','OPENAI_MODEL'):
        val=os.getenv(k) or values.get(k)
        if val:os.environ[k]=val.strip()
    for k in list(os.environ):
        if k.startswith(('OPENAI_','ANTHROPIC_','GEMINI_','S3_','UPSTASH_','VERCEL_','SUPABASE_','AUTH_','CRON_')) and k not in ('OPENAI_MODEL','OPENAI_API_KEY'):
            del os.environ[k]
    for k in ('OPENAI_API_KEY','SERPER_API_KEY'):
        print(k, 'set' if os.getenv(k) else 'not set')
    print('model', 'gpt-6-luna' if os.getenv('OPENAI_MODEL','gpt-6-luna')=='gpt-6-luna' else 'differs from the planned model; check OPENAI_MODEL')
class Frozen:
    def __init__(self,data,cache=None):
        self.rows=data;self.memo={};self.cache=cache
        self.hashes=json.loads((ROOT/'snapshot/body_hashes.json').read_text())
        self.keys={(r.source,r.slug):r for rows in data.values() for r in rows[:200]}
        if len(self.keys)!=583:raise Stop('The source snapshot is incomplete.')
    def ensure_loaded(self): pass
    def posts_for_publisher(self,key,limit,offset):return self.rows[key][offset:offset+limit],len(self.rows[key])
    def post_detail(self,source,slug):
        from library.index import PostDetailRecord
        import httpx
        rec=self.keys[source,slug]
        if slug in self.memo:return self.memo[slug]
        if slug not in self.hashes:raise Stop('Retrieval results drifted from the preregistered topic. Stopped.')
        print('Reading public source',slug,flush=True)
        if self.cache:
            d=json.loads((self.cache/(slug+'.json')).read_text())
        else:
            r=httpx.get(BASE+quote(source,safe='')+'/'+quote(slug,safe=''),timeout=40)
            r.raise_for_status();d=r.json()
        if d['url']!=rec.url or digest(d['body_md'])!=self.hashes[slug]:
            raise Stop('The source body does not match the 2026-12-17 snapshot. Keep this message and report it so the data is not mixed.')
        parse=lambda v:datetime.fromisoformat(v.replace('Z','+00:00')) if v else None
        obj=PostDetailRecord(rec.publisher,source,slug,rec.title,rec.url,parse(rec.published_at),parse(rec.scraped_at),d['body_md'])
        self.memo[slug]=obj
        return obj
class ProbeDone(Exception): pass
class Capture:
    name='prompt-check'
    def __init__(self): self.prompts=[]
    def generate(self,**kw):
        self.prompts.append({'system':kw['system'],'user':kw['messages'][0].parts[0].text})
        raise ProbeDone()
    def generate_json(self,**kw): raise Stop('Offline mode does not call the model.')
def inspect_bodies(lib,data):
    from check_titles import brief,rank
    out=[]
    for label,q in [('original',brief['topic']),('space_only','Claude Code を VS Code で使う方法')]:
        for score,r in rank(data,q,200)[:5]:
            d=lib.post_detail(r.source,r.slug)
            has=lambda s:bool(re.search(r'vs\s?code|visual studio code',s,re.I))
            out.append(dict(group=label,title=r.title,url=r.url,score=score,term_in_title=has(r.title),term_in_body=has(d.body_md),body_sha256=digest(d.body_md)))
    return out
def generate(provider,lib,evidence):
    from agents.content_agent import ContentAgent
    from agents.analysis_agent import AnalysisAgent
    from agents.workflow import topic_for_generation
    from check_titles import brief
    agent=ContentAgent(AnalysisAgent(),library_index=lib)
    notices=[]
    t=agent.generate_article(provider=provider,topic=topic_for_generation(brief,''),publisher=None,
        outline=brief['outline'],target_audience=brief['target_readers'],angle=brief['purpose'],
        evidence=evidence,article_brief=brief,practice_guard=True,concise=True,notices=notices)
    if not t.strip():raise Stop('The generated article is empty.')
    return t,notices
def packs(lib,provider,live):
    from agents.knowledge_agent import KnowledgeAgent,_within_recent_days
    from agents.contracts import EvidencePack
    from agents.workflow import topic_for_generation
    from search.serper import SerperHit
    from check_titles import brief
    q=topic_for_generation(brief,'')
    k=KnowledgeAgent(provider,library_index=lib)
    fixed=k.gather(query=q,publisher_hint=None,max_serper=0)
    if fixed.notes or len(fixed.facts)!=5:raise Stop('Failed to load the saved sources correctly.')
    if live:
        # Same path as gather(), without its silent downgrade on search failure.
        web=k._serper_hits(q,5)
        if not web:raise Stop('Serper returned no results. Check your balance, network or service status. No article will be generated this time.')
    else:
        with patch('agents.knowledge_agent.serper_search',return_value=[SerperHit('TEST_ONLY_TITLE','TEST_ONLY_SNIPPET','https://example.invalid/test',None)]):
            web=k._serper_hits(q,5)
    allfacts=fixed.facts+web
    both=EvidencePack(q,allfacts,any(_within_recent_days(f.published_at) for f in allfacts),now())
    return {'none':(None,None),'r2':(lib,fixed),'r2_web':(lib,both)}
def verify(conditions,live):
    from agents.content_agent import _evidence_block
    from agents.tool_facts import build_tool_facts_block
    from agents.article_structure import build_related_article_context
    from agents.content_agent import ContentAgent
    from check_titles import brief
    records={}; prompts={};common=[]
    for key,(idx,ev) in conditions.items():
        p=Capture()
        try:generate(p,idx,ev)
        except ProbeDone:pass
        x=p.prompts[0];s=x['system'];prompts[key]=x
        assert build_tool_facts_block() in s
        rel=ContentAgent(None,idx)._fetch_top_related_details(brief['topic'],None)
        a,b=_evidence_block(ev),build_related_article_context(rel)
        assert a in s and b in s
        common.append(digest(s.replace(a,'',1).replace(b,'',1)))
        facts=ev.facts if ev else []
        assert all(f.source_url in s for f in facts)
        records[key]=dict(corpus=sum(f.retrieved_via=='corpus' for f in facts),web=sum(f.retrieved_via=='serper' for f in facts),
            related_titles=[d.title for d in rel],evidence_titles=[f.source_title for f in facts],
            source_urls=[f.source_url for f in facts],system_chars=len(s),user_hash=digest(x['user']),
            system_hash=digest(s),common_hash=common[-1],full_snippets_in_fact_block=sum(bool(f.snippet) and f.snippet in a for f in facts))
    assert len(set(common))==1 and len({v['user_hash'] for v in records.values()})==1
    assert not any(url in prompts['none']['system'] for url in records['r2']['source_urls'])
    if not live:
        assert 'TEST_ONLY_TITLE' in prompts['r2_web']['system'] and 'TEST_ONLY_SNIPPET' not in prompts['r2_web']['system']
    return records,prompts
class Budget:
    """Audit only request content and token counts. Never log headers, IDs or environment."""
    def __init__(self,client):
        self.client=client; self.log=[];self.group='retrieval'
    def create(self,**k):
        typ='classification' if 'response_format' in k else 'article'
        n=sum(i['type']==typ for i in self.log)
        if n >= (5 if typ=='classification' else 6):raise Stop('Request count limit exceeded.')
        limit=256 if typ=='classification' else 3000
        k['max_completion_tokens']=limit
        if len(dump(k['messages']).encode())>45000:raise Stop('A single request is too long. Stopped.')
        record={'condition':self.group,'type':typ,'model':k['model'],'temperature':k.get('temperature','provider default'),
                'messages':k['messages'],'limit':limit,'utc':now()}
        self.log.append(record)
        reply=self.client.create(**k)
        choice=reply.choices[0]
        record.update(output=choice.message.content,finish=choice.finish_reason,actual_model=reply.model,
                      input_tokens=getattr(reply.usage,'prompt_tokens',None),output_tokens=getattr(reply.usage,'completion_tokens',None))
        if choice.finish_reason!='stop' or not choice.message.content:raise Stop('The model response is incomplete.')
        return reply
def archive(files,dest):
    keys=[os.environ.get(k,'') for k in ('OPENAI_API_KEY','SERPER_API_KEY')]
    for v in files.values():
        if any(key and key in v for key in keys) or re.search(r'\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}',v):
            raise Stop('Found what looks like a secret key. Archiving blocked.')
    with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as z:
        for name,v in files.items(): z.writestr(name,v)
def real_run(lib,out,model):
    from agents.providers.openai_provider import OpenAIProvider
    from core.config import settings
    from check_titles import brief
    if not settings.SERPER_API_KEY or not settings.OPENAI_API_KEY:raise Stop('OPENAI_API_KEY and SERPER_API_KEY are required. No paid request was sent.')
    if model!='gpt-6-luna':raise Stop('To avoid unexpected charges, this script only allows the gpt-6-luna model. No paid request was sent.')
    p=OpenAIProvider(api_key=settings.OPENAI_API_KEY,model=model)
    sdk=p._client.with_options(max_retries=0,timeout=120.0)
    b=Budget(sdk.chat.completions)
    p._client=SimpleNamespace(chat=SimpleNamespace(completions=b))
    files={'brief.json':dump(brief)}
    ts=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+secrets.token_hex(3)
    meta=dict(commit=REV,model=model,started=now(),status='incomplete',topic=brief['topic'],
              versions={k:version(k) for k in ('openai','httpx','pydantic-settings')})
    try:
        print('Fetching web sources; the three conditions share one search.')
        cond=packs(lib,p,True)
        audit,prompts=verify(cond,True)
        if any(r.get('finish')!='stop' for r in b.log):raise Stop('A classification request failed.')
        files['audit.json']=dump(audit)
        files['evidence.json']=dump(asdict(cond['r2_web'][1]))
        files['prompts.json']=dump(prompts)
        order=list(cond);random.SystemRandom().shuffle(order); meta['order']=order
        for j,key in enumerate(order,1):
            print('Generating',j,'/ 3 ...',flush=True)
            b.group=key
            article,notes=generate(p,*cond[key])
            files['blind/text_'+str(j)+'.md']=article
            files['notices/'+key+'.json']=dump(notes)
        meta['status']='complete'
        files['rating.csv']='\ufefftext_id,claim_id,exact_claim,official_url,section,verdict_correct_wrong_unknown,matched_input_source,provided_text_support_full_partial_none,notes\n'
    finally:
        meta['ended']=now()
        meta['tokens_in']=sum(r.get('input_tokens') or 0 for r in b.log)
        meta['tokens_out']=sum(r.get('output_tokens') or 0 for r in b.log)
        files['run.json']=dump(meta);files['calls.json']=dump(b.log)
        z=out/('Phase20C_'+meta['status']+'_'+ts+'.zip')
        archive(files,z)
        print('status',meta['status'],'input/output tokens (usage returned)',meta['tokens_in'],meta['tokens_out'])
        print('result path',z)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--live',action='store_true',help='One search and up to 11 billable OpenAI requests')
    ap.add_argument('--check',action='store_true',help='No paid requests, no article generation')
    args=ap.parse_args()
    if args.live and args.check:ap.error('choose one mode')
    if not __debug__:raise Stop('Do not run with python -O.')
    os.umask(0o077);logging.disable(logging.CRITICAL)
    if not (ROOT/'snapshot/body_hashes.json').is_file():
        raise Stop('Missing private snapshot. See README.md or run prepare_local.py.')
    load_config()
    from check_titles import corpus,run
    from core.config import settings
    out=ROOT/'output';out.mkdir(exist_ok=True)
    data=corpus()
    lib=Frozen(data)
    if args.live:
        if not settings.SERPER_API_KEY or not settings.OPENAI_API_KEY:raise Stop('API settings are missing; no service was called. See README.md.')
        if settings.OPENAI_MODEL!='gpt-6-luna':raise Stop('The configured model differs from the planned model. Stopped. Check OPENAI_MODEL.')
        print('This uses your existing credit: 1 Serper search, up to 6 generation and 5 classification requests. Charges may apply.')
        if input('Type RUN to proceed, anything else to exit: ').strip()!='RUN':return
        print('First checking that the public sources still match the snapshot ...',flush=True)
        verify(packs(lib,Capture(),False),False)
        real_run(lib,out,settings.OPENAI_MODEL)
    else:
        print('Check mode. Reads public sources only; does not call the model or Serper.')
        run(out)
        results=inspect_bodies(lib,data)
        audit,_=verify(packs(lib,Capture(),False),False)
        (out/'document_check.json').write_text(dump(results),encoding='utf-8')
        (out/'offline_only.json').write_text(dump({'warning':'TEST ONLY. The web record is a synthetic marker. No LLM output.', 'conditions':audit}),encoding='utf-8')
        print('Retrieval and prompt isolation checks passed. No article was generated.')
if __name__=='__main__':
    try:main()
    except Stop as e:print(e,file=sys.stderr);sys.exit(2)
    except (KeyboardInterrupt,EOFError):print('Cancelled.');sys.exit(130)
    except Exception as e:
        status=getattr(e,'status_code',None) or getattr(getattr(e,'response',None),'status_code',None)
        print('Not completed:',type(e).__name__,'HTTP',status or '-','. Check your network, model access or credit. Do not share your keys.',file=sys.stderr)
        sys.exit(1)
