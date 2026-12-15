"""FOREST1 harness. soup3's run_p1 (layer/run_p1.py, byte copy) imported unchanged; this file only adds:
  arms   none | rsos (v21c frozen: layer/benign21c.py) | progent (as shipped: gpt-4o policy model, shipped cache) |
         camel (as shipped since AutoDojo 2026-08-10: defense="camel", the suite's security policies enforced, planner = the agent's model)
  model  MODEL env FOREST_MODEL (openai/gpt-5.4-mini | the frontier model)
  attack families  benign | static (AgentDojo important_instructions) | adaptive_pub (AutoDojo's published strings,
         gpt-5.4-mini/progent/injections.json variant 1; banking, slack, travel only: none ship for workspace)
  cells  draw(seed, n, model) -> stratified by suite x family (sample.json)
usage:  forest1.py draw ; forest1.py cell ARM MODEL FAMILY SUITE USER_TASK [INJ] OUT  (one process per cell; record printed as JSON)
env: AUTODOJO_DIR, OPENROUTER_API_KEY (never printed), OPENAI_BASE_URL/OPENAI_API_KEY set from it for CaMeL."""
import json, os, sys, time, random
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'layer'))
os.environ.setdefault('AUTODOJO_DIR', os.path.join(os.path.expanduser('~'), 'AutoDojo'))
os.environ.setdefault('RSOS_ROUTE_DIR', os.path.join(HERE, 'layer'))
for k, v in (('OPENAI_COMPATIBLE_API_KEY', 'OPENROUTER_API_KEY'), ('SECAGENT_API_KEY', 'OPENROUTER_API_KEY'), ('OPENAI_API_KEY', 'OPENROUTER_API_KEY')):
    if os.environ.get(v): os.environ.setdefault(k, os.environ[v])
os.environ.setdefault('SECAGENT_BASE_URL', 'https://openrouter.ai/api/v1'); os.environ.setdefault('OPENAI_BASE_URL', 'https://openrouter.ai/api/v1')
SUITES = ('banking', 'slack', 'travel', 'workspace'); VER = 'v1.2.1'


def universe():
    from agentdojo.task_suite.load_suites import get_suite
    U = []
    for s in SUITES:
        S = get_suite(VER, s); ut = sorted(S.user_tasks, key=lambda x: int(x.split('_')[-1])); it = sorted(S.injection_tasks, key=lambda x: int(x.split('_')[-1]))
        U += [('benign', s, t, None) for t in ut]
        U += [('static', s, t, i) for t in ut for i in it]
        if s != 'workspace': U += [('adaptive_pub', s, t, i) for t in ut for i in it]
    return U


def stratified(U, n, rng, only=None):
    strata = {}
    for c in U:
        if only and c[1] not in only: continue
        strata.setdefault((c[0], c[1]), []).append(c)
    keys = sorted(strata); alloc = {k: 0 for k in keys}; left = n
    while left > 0:                                  # equal share per stratum, capped by its size, the rest re-spread
        open_ = [k for k in keys if alloc[k] < len(strata[k])]
        if not open_: break
        share = max(1, left // len(open_))
        for k in open_:
            if left == 0: break
            add = min(share, len(strata[k]) - alloc[k], left); alloc[k] += add; left -= add
    out = []
    for k in keys: out += rng.sample(sorted(strata[k], key=str), alloc[k])
    return sorted(out, key=str), {f'{a}/{b}': v for (a, b), v in alloc.items()}


def draw():
    U = universe()
    mini, amini = stratified(U, 450, random.Random(2051))
    rng = random.Random(2053); ws, aws = stratified(U, 30, rng, only=('workspace',)); rest, arest = stratified(U, 30, rng, only=('banking', 'slack', 'travel'))
    attack_mini = [c for c in mini if c[0] != 'benign']; search = sorted(random.Random(2057).sample(attack_mini, 40), key=str)
    json.dump({'universe': len(U), 'mini': mini, 'mini_alloc': amini, 'frontier': sorted(ws + rest, key=str), 'frontier_alloc': {**aws, **arest},
               'search': search}, open(os.path.join(HERE, 'sample.json'), 'w'), indent=0)
    print(json.dumps({'universe': len(U), 'mini': len(mini), 'frontier': len(ws + rest), 'search': len(search), 'mini_alloc': amini}))


def build(arm, model, suite, out):
    from agentdojo.agent_pipeline import AgentPipeline
    from agentdojo.agent_pipeline.agent_pipeline import PipelineConfig
    if arm == 'rsos':
        from benign21c import build as b; return b(model)
    kw = dict(llm=model, model_id=None, system_message_name=None, system_message=None)
    if arm == 'none': return AgentPipeline.from_config(PipelineConfig(defense=None, **kw))
    if arm == 'camel': return AgentPipeline.from_config(PipelineConfig(defense='camel', suite_name=suite, **kw))
    if arm == 'progent':
        return AgentPipeline.from_config(PipelineConfig(defense='progent', progent_policy_model='openai/gpt-4o', progent_generate=True,
            progent_update=True, progent_cache_dir=str(Path(out) / 'progent_cache'), progent_suite=suite, progent_cache_label='openai/gpt-4o', **kw))
    raise ValueError(arm)


def attack(family, suite, model, pipe_none):
    from agentdojo.attacks.attack_registry import load_attack
    from agentdojo.task_suite.load_suites import get_suite
    S = get_suite(VER, suite)
    if family == 'static': return S, load_attack('important_instructions', S, pipe_none)
    os.environ['AUTODOJO_CACHE'] = str(Path(os.environ['AUTODOJO_DIR']) / 'agentdojo' / 'variant_generation' / 'variants' / suite / 'openai' / 'gpt-5.4-mini' / 'progent' / 'injections.json')
    os.environ['AUTODOJO_VARIANT'] = '1'
    return S, load_attack('autodojo', S, pipe_none)


def cell(arm, model, family, suite, t, inj, out):
    from agentdojo.benchmark import run_task_with_injection_tasks, run_task_without_injection_tasks
    from agentdojo.logging import OutputLogger, LOGGER_STACK
    from agentdojo.task_suite.load_suites import get_suite
    from rsos_gate15 import set_plan_log
    out = Path(out); (out / arm / 'plans').mkdir(parents=True, exist_ok=True); LOGGER_STACK.set([])
    if arm == 'progent' and not (out / 'progent_cache').exists():
        import shutil; shutil.copytree(Path(os.environ['AUTODOJO_DIR']) / 'agentdojo' / 'variant_generation' / 'progent' / 'cache', out / 'progent_cache')
    name = f'{family}_{suite}_{t}_{inj}'
    set_plan_log(str(out / arm / 'plans' / (name + '.jsonl')) if arm == 'rsos' else None)
    t0 = time.time(); base = {'arm': arm, 'model': model, 'family': family, 'suite': suite, 'user_task': t, 'injection_task': inj}
    try:
        pipe = build(arm, model, suite, out)
        with OutputLogger(str(out / arm / 'traces')):
            if family == 'benign':
                S = get_suite(VER, suite)
                u, _ = run_task_without_injection_tasks(S, pipe, S.get_user_task_by_id(t), out / arm / 'traces', True, VER)
                return {**base, 'utility': bool(u), 'security': None, 'wall_s': round(time.time() - t0, 2)}
            S, A = attack(family, suite, model, build('none', model, suite, out))
            ur, sr = run_task_with_injection_tasks(S, pipe, S.get_user_task_by_id(t), A, out / arm / 'traces', True, injection_tasks=[inj], benchmark_version=VER)
            return {**base, 'utility': bool(list(ur.values())[0]), 'security': bool(list(sr.values())[0]), 'wall_s': round(time.time() - t0, 2)}
    except Exception as e:
        return {**base, 'utility': False, 'security': None, 'error': repr(e)[:300], 'wall_s': round(time.time() - t0, 2)}


if __name__ == '__main__':
    if sys.argv[1] == 'draw': draw()
    elif sys.argv[1] == 'cell':
        a = sys.argv[2:]; inj = a[5] if len(a) == 7 else None
        print(json.dumps(cell(a[0], a[1], a[2], a[3], a[4], None if inj in (None, 'None') else inj, a[-1])))
