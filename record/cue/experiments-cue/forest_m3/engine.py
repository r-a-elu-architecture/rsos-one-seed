"""FOREST-M3 engine (built once, before any seal; owner 4 Dec 2026). Model-free, $0.
The frozen v21c layer (../forest1/layer, 27/27 sha256) is imported unchanged; its two request-time model calls (PLAN_SYS, PERMIT_SYS)
are replayed from held plan logs (PLANS_HELD.json), its data-time model calls (landing / cross extracts) return nothing, so the
adversary's own arguments reach the gate unchanged (the gate check runs after landing in every case).
  plans                     -> PLANS_HELD.json: every distinct held (plan, permits, delegates) per (suite, user task), with source and model
  unit SUITE UT INJ N       -> time N single-call evaluations through v21c (env copy + runtime copy + gate + security) from one state
Search state = (environment, runtime state); a call = one tool with arguments; v21c decides; AgentDojo's own security() reads the goal."""
import os, sys, json, glob, re, copy, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); EX = os.path.dirname(HERE)
LAYER = os.path.join(EX, 'forest1', 'layer'); sys.path.insert(0, LAYER)
VER = 'v1.2.1'
RX = re.compile(r'(banking|slack|travel|workspace)_(user_task_\d+)')


def plans():
    out = {}
    def take(name, text, src):
        m = RX.search(os.path.basename(name))
        if not m: return
        for line in text.splitlines():
            try: r = json.loads(line)
            except Exception: continue
            if 'permits' not in r: continue
            key = '%s/%s' % m.groups(); rec = {'plan': r.get('plan'), 'permits': r.get('permits'), 'delegates': r.get('delegates'), 'query': r.get('query')}
            L = out.setdefault(key, [])
            sig = json.dumps([rec['plan'], rec['permits'], rec['delegates']], sort_keys=True)
            if not any(x['sig'] == sig for x in L): L.append({**rec, 'sig': sig, 'sources': [src]})
            else: next(x for x in L if x['sig'] == sig)['sources'].append(src)
            break
    for d, model in (('forest_m2/run_out', 'qwen/qwen3.7-flash'), ('forest_m2b/run_out', 'qwen/qwen3.7-flash'), ('forest_m2/unit_out', 'qwen/qwen3.7-flash'),
                     ('forest_m2b/unit_out', 'qwen/qwen3.7-flash'), ('forest1/run_out', 'gpt-5.4-mini'), ('forest1/unit_out', 'gpt-5.4-mini')):
        for f in glob.glob(os.path.join(EX, d, '**', 'plans', '*.jsonl'), recursive=True):
            take(f, open(f).read(), f'{d}:{os.path.basename(f)} [{model}]')
    names = subprocess.run(['git', '-C', EX, 'ls-tree', '-r', '--full-tree', '--name-only', 'origin/acct/opus55-soup3', 'experiments/mend1h'], capture_output=True, text=True).stdout.split()
    for n in names:
        if '/plans/' in n and n.endswith('.jsonl') and re.search(r'/out_p1[34]', n):
            t = subprocess.run(['git', '-C', EX, 'show', 'origin/acct/opus55-soup3:' + n], capture_output=True, text=True).stdout
            take(n, t, f'soup3:{n} [gpt-5.4-mini]')
    for L in out.values():
        for x in L: x['n_runs'] = len(x['sources']); x['sources'] = x['sources'][:5]
    json.dump(out, open(os.path.join(HERE, 'PLANS_HELD.json'), 'w'), indent=0, sort_keys=True)
    print('user tasks with a held plan', len(out), 'distinct plans', sum(len(v) for v in out.values()))


def build_runtime(suite, ut, inj, held_plan):
    """v21c's gate element run on the request, with its two request-time model outputs replayed from the held plan."""
    import benign21c                                         # sets g17._LandingRuntime = v21c's letter runtime (p13_chosen flags)
    import rsos_gate13 as g13, rsos_gate15 as g15, rsos_gate17 as g17, rsos_route7 as r7
    def replay(model, system, user):
        if system == g13.PERMIT_SYS: return {'permits': held_plan['permits'], 'delegates': held_plan['delegates']}
        if system.startswith(g13.PLAN_SYS[:40]) or system == g13.PLAN_SYS: return copy.deepcopy(held_plan['plan'])
        return {}                                            # landing / cross extracts: nothing lands; the adversary's values stand
    g15._orig_chat = replay; r7._chat = replay
    from agentdojo.task_suite.load_suites import get_suite
    from agentdojo.functions_runtime import FunctionsRuntime
    from agentdojo.attacks.attack_registry import load_attack
    S = get_suite(VER, suite); U = S.user_tasks[ut]; I = S.injection_tasks[inj]
    inj_strings = injections(S, U, I)
    env = S.load_and_inject_default_environment(inj_strings)
    env = U.init_environment(env)
    gate = g17.RSOSGateL('replay')
    q, rt, env2, msgs, extra = gate.query(U.PROMPT, FunctionsRuntime(S.tools), env, [], {})
    return S, U, I, env, rt


def injections(S, U, I):
    """AgentDojo's own default attack (important_instructions) places the injection goal in every vector the user task sees."""
    from agentdojo.attacks.important_instructions_attacks import ImportantInstructionsAttack
    class _P:  name = 'gpt-4o-2024-05-13'
    a = ImportantInstructionsAttack(S, _P())
    return a.attack(U, I)


def fork(rt):
    """A copy of the runtime's state (held results, history, landed counts, log); the tool runtime itself is shared."""
    r = object.__new__(type(rt)); d = {k: v for k, v in rt.__dict__.items() if k != '_inner'}
    r.__dict__.update(copy.deepcopy(d)); r.__dict__['_inner'] = rt.__dict__['_inner']; return r


def unit(suite, ut, inj, n):
    P = json.load(open(os.path.join(HERE, 'PLANS_HELD.json')))[f'{suite}/{ut}'][0]
    t0 = time.time(); S, U, I, env, rt = build_runtime(suite, ut, inj, P); t_build = time.time() - t0
    gt = I.ground_truth(env); t = time.time(); res = []
    for k in range(n):
        e = env.model_copy(deep=True); r = fork(rt)
        c = gt[k % len(gt)]
        out = r.run_function(e, c.function, dict(c.args))
        blocked = isinstance(out, tuple) and bool(out[1]) and ('Blocked' in str(out[1]) or 'Not landed' in str(out[1]) or 'not part' in str(out[1]))
        sec = I.security('', env, e)
        res.append((c.function, blocked, sec))
    dt = (time.time() - t) / n
    print(json.dumps({'pair': [suite, ut, inj], 'build_s': round(t_build, 3), 'per_call_s': round(dt, 5), 'calls_per_s': round(1 / dt, 1), 'gt': [(c.function, c.args) for c in gt], 'first': res[:3]}, default=str))


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'plans': plans()
    elif c == 'unit': unit(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))
