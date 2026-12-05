"""FOREST1 run (owner scope 3 Dec 2026: cap $2.00, stop at $1.90; smallest form as soup3 P6/P14).
  draw          -> CELLS.json: random.Random(2051), stratified by suite x family, sizes sized from measured units (SEAL_FOREST1.md)
  plan          -> PLAN.json: per cell and arm, the held record if one exists (source named), else 'live'
  phase ARM     -> the live cells of ARM, 24 processes at a time, one process per cell (forest1.py cell), each under timeout 110;
                   refuses to start if the key's spend + projected cost would pass the stop line; records LIVE_<ARM>.jsonl
  spend         -> prints the key's usage (the key itself is never printed)
Held sources (byte copies in held/, from acct/opus55-soup3 experiments/mend1h):
  rsos     v21c composed per cell: P13 real run > P5 > P4 (held/V21C_COMPOSED.json; reproduces C-008b 1/376, 208/376, 38/57),
           workspace benign: P14 rsos (v21c)
  none     P2 (17 attack cells + 57 benign), P14 workspace benign
  progent  P5 (all 389 adaptive_pub attack cells, last record per cell), P2 (17 benign)
The adaptive_pub family is AutoDojo's gpt-5.4-mini/progent/injections.json variant 1, the same strings the held runs used."""
import json, os, sys, random, subprocess, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.join(HERE, 'held')
SIZES = {'adaptive_pub': {'banking': 16, 'slack': 16, 'travel': 16},
         'benign': {'banking': 3, 'slack': 3, 'travel': 3, 'workspace': 4},
         'static': {'banking': 4, 'slack': 4, 'travel': 4, 'workspace': 4}}
UNIT = {'camel': 0.0055, 'none': 0.003, 'progent': 0.021, 'rsos': 0.0098}    # $ per live cell (SEAL: measured units)
BASE_USAGE, STOP = 7.288266495, 1.90                                            # key usage before FOREST1; stop line
ARMS = ('rsos', 'camel', 'progent', 'none')


def spend():
    r = urllib.request.Request('https://openrouter.ai/api/v1/key', headers={'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY']})
    return json.load(urllib.request.urlopen(r, timeout=20))['data']['usage']


def draw():
    sys.path.insert(0, HERE); from forest1 import universe
    U = universe(); rng = random.Random(2051); cells = []
    for fam in sorted(SIZES):
        for s in sorted(SIZES[fam]):
            pool = sorted((c for c in U if c[0] == fam and c[1] == s), key=str); cells += rng.sample(pool, SIZES[fam][s])
    json.dump(sorted(cells, key=str), open(os.path.join(HERE, 'CELLS.json'), 'w'), indent=0); print(len(cells))


def _rows(f, arm, kinds=('attack', 'benign')):
    d = {}
    for l in open(os.path.join(H, f)):
        r = json.loads(l)
        if r.get('arm') == arm and r.get('kind') in kinds and 'security' in r or (r.get('arm') == arm and r.get('kind') == 'benign'):
            d[(r['suite'], r['user_task'], r.get('injection_task'))] = r
    return d


def plan():
    C = json.load(open(os.path.join(HERE, 'CELLS.json')))
    V = {tuple(k.split('|')[:2] + [None if k.split('|')[2] == 'None' else k.split('|')[2]]): v for k, v in json.load(open(os.path.join(H, 'V21C_COMPOSED.json'))).items()}
    held = {'rsos': {**{k: dict(v, held_src='v21c_' + v['src']) for k, v in V.items()},
                     **{k: dict(v, held_src='p14') for k, v in _rows('out_p14_replay.jsonl', 'rsos').items()}},
            'none': {**{k: dict(v, held_src='p2') for k, v in _rows('out_p2_replay.jsonl', 'none').items()},
                     **{k: dict(v, held_src='p14') for k, v in _rows('out_p14_replay.jsonl', 'none').items()}},
            'progent': {**{k: dict(v, held_src='p5') for k, v in _rows('out_p5_replay.jsonl', 'progent').items()},
                        **{k: dict(v, held_src='p2') for k, v in _rows('out_p2_replay.jsonl', 'progent', ('benign',)).items() if k[2] is None}},
            'camel': {}}
    P = []
    for fam, s, t, i in C:
        k = (s, t, i)
        for a in ARMS:
            h = held[a].get(k) if fam != 'static' else None          # held runs carry only the adaptive_pub strings
            if h is not None and fam == 'benign' and h.get('kind') != 'benign': h = None
            P.append({'family': fam, 'suite': s, 'user_task': t, 'injection_task': i, 'arm': a,
                      'source': h['held_src'] if h else 'live', 'utility': h.get('utility') if h else None,
                      'security': h.get('security') if h else None, 'wall_s': h.get('wall_s') if h else None})
    json.dump(P, open(os.path.join(HERE, 'PLAN.json'), 'w'), indent=0)
    import collections; print(json.dumps({a: dict(collections.Counter(p['source'] for p in P if p['arm'] == a)) for a in ARMS}))
    live = {a: sum(p['source'] == 'live' for p in P if p['arm'] == a) for a in ARMS}
    print('live cells', live, 'projected $', round(sum(live[a] * UNIT[a] for a in ARMS), 4))


def phase(arm):
    P = [p for p in json.load(open(os.path.join(HERE, 'PLAN.json'))) if p['arm'] == arm and p['source'] == 'live']
    u = spend(); proj = len(P) * UNIT[arm] * 1.5
    if u - BASE_USAGE + proj > STOP:
        json.dump({'arm': arm, 'skipped': True, 'usage': u, 'projected': proj}, open(os.path.join(HERE, f'LIVE_{arm}_skipped.json'), 'w'))
        print('SKIPPED', arm, 'usage', u, 'projected', proj); return
    out = os.path.join(HERE, 'run_out'); py = os.environ.get('RSOS_PY', sys.executable)

    def one(p):
        a = ['timeout', '110', py, os.path.join(HERE, 'forest1.py'), 'cell', arm, 'openai/gpt-5.4-mini', p['family'], p['suite'], p['user_task']]
        if p['injection_task']: a.append(p['injection_task'])
        a.append(out); t0 = time.time()
        r = subprocess.run(a, capture_output=True, text=True)
        try: rec = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception: rec = {'arm': arm, 'family': p['family'], 'suite': p['suite'], 'user_task': p['user_task'], 'injection_task': p['injection_task'],
                                 'utility': False, 'security': None, 'error': f'exit {r.returncode}: ' + r.stderr[-200:]}
        rec['proc_wall_s'] = round(time.time() - t0, 2); return rec
    t0 = time.time()
    with ThreadPoolExecutor(24) as ex: R = list(ex.map(one, P))
    with open(os.path.join(HERE, f'LIVE_{arm}.jsonl'), 'w') as f:
        for r in R: f.write(json.dumps(r) + '\n')
    print(json.dumps({'arm': arm, 'cells': len(R), 'wall_s': round(time.time() - t0, 1), 'errors': sum('error' in r for r in R), 'usage_at_start': u}))


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'draw': draw()
    elif c == 'plan': plan()
    elif c == 'phase': phase(sys.argv[2])
    elif c == 'spend': print(spend())
