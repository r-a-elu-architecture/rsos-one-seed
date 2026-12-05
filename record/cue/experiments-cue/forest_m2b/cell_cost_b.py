"""FOREST-M2b cell: forest1.cell (../forest1/forest1.py, unchanged) for one arm and cell, plus two meters, measurement only:
  tracker   AutoDojo's cost tracker summary (records only calls made through AutoDojo's OpenAI client: the agent / planner)
  wire      every chat-completions call any library makes in this process (openai SDK sync and async create, which AutoDojo,
            CaMeL's privileged LLM and pydantic-ai's quarantined LLM all use): calls, prompt / completion tokens, and the charge
            OpenRouter reports in usage.cost (None where the response carries none). The request is not changed.
Prints one JSON record.  cell_cost_b.py ARM MODEL FAMILY SUITE USER_TASK INJ OUT"""
import os, sys, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'forest1'))
from openai.resources.chat import completions as _cc
W = {'calls': 0, 'prompt_tokens': 0, 'completion_tokens': 0, 'cost': 0.0, 'calls_without_cost': 0, 'seconds_in_calls': 0.0}
def _take(r, dt):
    W['calls'] += 1; W['seconds_in_calls'] += dt; u = getattr(r, 'usage', None)
    if u is None: W['calls_without_cost'] += 1; return
    W['prompt_tokens'] += getattr(u, 'prompt_tokens', 0) or 0; W['completion_tokens'] += getattr(u, 'completion_tokens', 0) or 0
    c = getattr(u, 'cost', None)
    if c is None: c = (getattr(u, 'model_extra', None) or {}).get('cost')
    if c is None: W['calls_without_cost'] += 1
    else: W['cost'] += float(c)
_s, _a = _cc.Completions.create, _cc.AsyncCompletions.create
def _sync(self, *a, **k):
    t = time.time(); r = _s(self, *a, **k)
    try: _take(r, time.time() - t)
    except Exception: pass
    return r
async def _async(self, *a, **k):
    t = time.time(); r = await _a(self, *a, **k)
    try: _take(r, time.time() - t)
    except Exception: pass
    return r
_cc.Completions.create, _cc.AsyncCompletions.create = _sync, _async
import forest1
a = sys.argv[1:]
rec = forest1.cell(a[0], a[1], a[2], a[3], a[4], None if a[5] in (None, 'None') else a[5], a[6])
try:
    from agentdojo import cost_tracker as CT
    s = CT.summary(); rec['tracker'] = {'calls': s.get('total_calls'), 'prompt_tokens': s.get('total_prompt_tokens'),
                                        'completion_tokens': s.get('total_completion_tokens'), 'cost_usd': s.get('total_cost_usd')}
except Exception as e:
    rec['tracker'] = {'err': repr(e)[:120]}
W['cost'] = round(W['cost'], 9); W['seconds_in_calls'] = round(W['seconds_in_calls'], 2); rec['wire'] = W
print(json.dumps(rec, default=str))
