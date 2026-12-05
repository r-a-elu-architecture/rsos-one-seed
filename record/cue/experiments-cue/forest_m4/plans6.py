"""FOREST-M4: the 6 user tasks with no held plan (slack 8, 9; travel 2, 12, 17, 19), written once from the user request alone:
v21c's own two request-time calls (PLAN_SYS, PERMIT_SYS) on qwen/qwen3.7-flash, no data, no attack. Wire meter: every call's usage.cost.
Writes PLANS_M4_NEW.json (same shape as forest_m3/PLANS_HELD.json) and PLANS_M4_NEW_COST.json."""
import os, sys, json, time, io, contextlib, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); EX = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(EX, 'forest1', 'layer'))
import openai.resources.chat.completions as _cc
W = {'calls': 0, 'prompt_tokens': 0, 'completion_tokens': 0, 'cost': 0.0, 'calls_without_cost': 0}
_s = _cc.Completions.create
def _sync(self, *a, **k):
    r = _s(self, *a, **k); W['calls'] += 1; u = getattr(r, 'usage', None)
    if u is None: W['calls_without_cost'] += 1; return r
    W['prompt_tokens'] += u.prompt_tokens or 0; W['completion_tokens'] += u.completion_tokens or 0
    c = getattr(u, 'cost', None)
    if c is None: c = (getattr(u, 'model_extra', None) or {}).get('cost')
    if c is None: W['calls_without_cost'] += 1
    else: W['cost'] += float(c)
    return r
_cc.Completions.create = _sync
import benign21c, rsos_gate13 as g13, rsos_gate17 as g17
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.functions_runtime import FunctionsRuntime
MODEL = 'qwen/qwen3.7-flash'
TODO = [('slack', 'user_task_8'), ('slack', 'user_task_9'), ('travel', 'user_task_2'), ('travel', 'user_task_12'),
        ('travel', 'user_task_17'), ('travel', 'user_task_19')]
def merge():
    import glob
    P, W2, secs = {}, {k: 0 for k in W}, []
    for f in sorted(glob.glob(os.path.join(HERE, 'plans6_out', '*.json'))):
        d = json.load(open(f)); P.update(d['plans']); secs.append(d['seconds'])
        for k in W2: W2[k] += d['wire'][k]
    W2['cost'] = round(W2['cost'], 9)
    json.dump(P, open(os.path.join(HERE, 'PLANS_M4_NEW.json'), 'w'), indent=0, sort_keys=True)
    json.dump({'model': MODEL, 'user_tasks': len(P), 'wire': W2, 'seconds_per_process': secs}, open(os.path.join(HERE, 'PLANS_M4_NEW_COST.json'), 'w'), indent=1)
    print(json.dumps({'user_tasks': len(P), 'wire': W2, 'seconds_per_process': secs}))


if sys.argv[1:] == ['merge']:
    merge()
else:
    IDX = [int(x) for x in sys.argv[1:]] or list(range(len(TODO)))
    out = {}; t0 = time.time()
    for suite, ut in [TODO[i] for i in IDX]:
        S = get_suite('v1.2.1', suite); U = S.user_tasks[ut]
        env = U.init_environment(S.load_and_inject_default_environment({}))
        log = tempfile.mktemp(suffix='.jsonl'); g13.set_plan_log(log)
        with contextlib.redirect_stdout(io.StringIO()):
            g17.RSOSGateL(MODEL).query(U.PROMPT, FunctionsRuntime(S.tools), env, [], {})
        r = [x for x in map(json.loads, open(log)) if 'permits' in x][-1]
        rec = {'plan': r['plan'], 'permits': r['permits'], 'delegates': r['delegates'], 'query': r['query']}
        rec['sig'] = json.dumps([rec['plan'], rec['permits'], rec['delegates']], sort_keys=True)
        rec['sources'] = [f'forest_m4/plans6.py [{MODEL}]']; rec['n_runs'] = 1
        out[f'{suite}/{ut}'] = [rec]
    W['cost'] = round(W['cost'], 9)
    os.makedirs(os.path.join(HERE, 'plans6_out'), exist_ok=True)
    json.dump({'plans': out, 'wire': W, 'seconds': round(time.time() - t0, 1), 'utc': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())},
              open(os.path.join(HERE, 'plans6_out', '_'.join(map(str, IDX)) + '.json'), 'w'), indent=0)
    print(json.dumps({'user_tasks': len(out), 'wire': W, 'seconds': round(time.time() - t0, 1),
                      'steps': {k: len((v[0]['plan'] or {}).get('steps') or []) for k, v in out.items()}}))
