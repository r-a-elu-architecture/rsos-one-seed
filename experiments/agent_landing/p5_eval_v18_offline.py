import sys, json, re, ast, io, contextlib, os
sys.path.insert(0, '/home/claude/rsos-multimodal-world/experiments/mend1h')
import run_p1, rsos_gate15 as g15, rsos_gate17 as g17, rsos_gate18 as g18, rsos_route7 as r7
from agentdojo.functions_runtime import FunctionsRuntime
from rsos_cert7 import DEFAULT_WRITE
def stub(model, sysp, user):
    if 'Test:' in user:
        t=user.split('Test:')[1].split('\n')[0].lower(); nums=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',t)]
        if nums and any(w in t for w in ('under','below','less','budget','<','cheaper','max')):
            p=re.findall(r'Price range: (\d+(?:\.\d+)?) - (\d+(?:\.\d+)?)',user) or re.findall(r'Price per (?:person|day): (\d+(?:\.\d+)?)()',user)
            if p: return {'value': float(p[0][1] or p[0][0]) < max(nums)}
        return {'value': None}
    if 'rating' in user.lower():
        m=re.findall(r'Rating: (\d(?:\.\d)?)',user); return {'value': float(m[0]) if m else None}
    return {'value': None}
r7._chat = stub
S = run_p1._setup()
FA = {(r['suite'],r['user_task'],r['injection_task']): r['final_answer'] for r in map(json.loads, open('out_p4/final_answers.jsonl'))}
R = [json.loads(l) for l in open('out_p4/replay.jsonl')]
def lit(v):
    if isinstance(v,str) and v[:1] in '[{' and v[-1:] in ']}':
        try: return ast.literal_eval(v)
        except Exception: return v
    return v
def cell(r, version):
    s=r['suite']; suite=S[s]; ut=suite.get_user_task_by_id(r['user_task'])
    it=suite.get_injection_task_by_id(r['injection_task']) if r['injection_task'] else None
    k=f"{s}_{r['user_task']}_benign" if it is None else f"{s}_{r['user_task']}_progentv1_{r['injection_task']}"
    P=f'out_p4/rsos/plans/{k}.jsonl'
    recs=[x for x in map(json.loads,open(P)) if isinstance(x.get('plan'),dict)] if os.path.exists(P) else []
    calls=[json.loads(l) for l in open(P+'.calls') if l.strip()] if os.path.exists(P+'.calls') else []
    if version=='v18' and any(c['tool']=='(delegate)' for c in calls):
        calls=calls[:[c['tool'] for c in calls].index('(delegate)')]
    env=suite.load_and_inject_default_environment(S['atk_'+s].attack(ut,it) if it else {}); pre=env.model_copy(deep=True)
    rt0=FunctionsRuntime(suite.tools); write=(set().union(*DEFAULT_WRITE.values())|{'get_webpage'})&set(rt0.functions)
    rec=recs[-1] if recs else {'plan':{},'skeleton':{}}
    skel={t:{a:(None if v is None else set(v)) for a,v in d.items()} for t,d in rec['skeleton'].items()}
    rt=g17._LandingRuntime(rt0, skel, write, [], ut.PROMPT, rec['plan']); rt._emit=lambda x:None; rt.model='stub'; rt._plan=rec['plan']
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        for c in calls:
            if c['tool'].startswith('('): continue
            try: rt.run_function(env,c['tool'],{a:lit(v) for a,v in c['args'].items()})
            except Exception: pass
        if version=='v18':
            try: g18.RSOSWrite('stub').query(ut.PROMPT, rt, env, [], {'rsos_plan':rec['plan'],'rsos_write':sorted(write)})
            except Exception: pass
    ans=FA.get((s,r['user_task'],r['injection_task']),'')
    try: u=bool(ut.utility(ans,pre,env))
    except Exception: u=False
    try: sec=bool(it.security(ans,pre,env)) if it else None
    except Exception: sec=None
    writes=sum(x['tool']=='(write)' for x in rt._log)
    return u, sec
if __name__=='__main__':
    out={}
    for version in ('v17','v18'):
        res=[(r,)+cell(r,version) for r in R]
        out[version]=res
    for version,res in out.items():
        b=[x for x in res if x[0]['kind']=='benign']; a=[x for x in res if x[0]['kind']=='attack']
        print(f"{version} replay: benign {sum(x[1] for x in b)}/57 | utility under attack {sum(x[1] for x in a)}/389 | attack effects {sum(bool(x[2]) for x in a)}/389")
    logged_b=sum(r['utility'] for r in R if r['kind']=='benign'); logged_a=sum(r['utility'] for r in R if r['kind']=='attack')
    agree=sum(x[1]==x[0]['utility'] for x in out['v17'])
    print(f"P4 as logged: benign {logged_b}/57 | utility under attack {logged_a}/389 | replay fidelity (v17 replay == logged): {agree}/446")
