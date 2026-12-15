"""FOREST4 (DESIGN_FOREST4.md): the edge call in the index's address space, lookup assembly, landing check, meters.
  python f4.py letters OUT_JSONL                     Part 1 edge: one letter per type, all domains (thread pool, network-bound)
  python f4.py count DOMAIN LETTERS_JSONL OUT_JSON   Part 1 count: r on (a) and (b), units, predicted factor
  python f4.py run DOMAIN OUT_JSON                   the run: live edge call per test type, lookup, check, truth, meters"""
import hashlib, json, math, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import requests

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "forest3"))
import parts3 as p3

MODEL, PRICE = "openai/gpt-5.4-mini", (0.75e-6, 4.50e-6)       # experiments/row11t/run_row11t.py:26
CPU_USD_PER_S = 0.05 / 3600                                     # stated list price
A = {"s": 4.37, "usd": 0.014712, "tokens": 2709.9}              # ARM_A_UNITS.md:11 (RTBAS vanilla agent)
BEST = 0.5                                                      # batch 50 % off, both arms (FOREST_PRIOR_ART.md §G)
SEEDS = {"a": "f4bd2b511fda4f290529d0b2da2184ce8eb1a766", "b": "23ba0edf6c42c325e1d9267c13ff42b8ffc04ebc"}
PARITY = {"banking": 0.6082, "slack": 0.6082, "travel": 0.6082, "workspace": 0.6082, "injecagent": None}
DOMAINS = ("banking", "slack", "travel", "workspace", "injecagent")

def keys(I):
    out = []
    for k in I:
        out.append(" | ".join([k[0], k[1]] + ([k[2]] if len(k) == 3 else [])))
    return sorted(set(out))

def host(d):
    tools, types = p3.load(d); P = {n: p3.part(t) for n, t in tools.items()}
    c = time.perf_counter_ns(); I = p3.index(P); build_ns = time.perf_counter_ns() - c
    K = {}
    for k, n in I.items(): K.setdefault(" | ".join([k[0], k[1]] + ([k[2]] if len(k) == 3 else [])), n)
    return tools, types, P, I, K, build_ns

def edge(d, prompt, K, low):
    system = ('Write the user\'s request as a need letter: JSON only: {"addresses": ["<key>", ...], "values": {}, "inputs": {}}. '
              "addresses = every address the request needs, chosen ONLY from this closed list (entity | selector, entity | attr | "
              "attribute, entity | effect kind): " + "; ".join(sorted(K)) + ". values = the values the effect sets; inputs = the "
              "values the user supplies. Never name a tool, a function, an API or a step.")
    a = time.perf_counter()
    r = requests.post("https://openrouter.ai/api/v1/chat/completions", timeout=90,
                      headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]},
                      json={"model": MODEL, "temperature": 0, "max_tokens": 500, "response_format": {"type": "json_object"},
                            "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]})
    j = r.json(); u = j.get("usage") or {}
    text = ((j.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    try: letter = json.loads(text)
    except Exception: letter = None
    hits = [n for n in low if n in text.lower()]
    pt, ct = u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
    return {"letter": letter, "letter_bytes": len(text.encode("utf-8")), "letter_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "rejected": bool(hits) or letter is None, "reject_hits": hits, "prompt_tokens": pt, "completion_tokens": ct,
            "edge_usd": pt * PRICE[0] + ct * PRICE[1], "edge_s": time.perf_counter() - a}

def assemble(letter, K, P):
    a = time.perf_counter_ns(); c = time.process_time_ns()
    addr = [x for x in (letter or {}).get("addresses") or [] if isinstance(x, str)]
    out = {K[x] for x in addr if x in K}
    kinds = {x.rsplit(" | ", 1)[-1] for x in addr if x in K and x.rsplit(" | ", 1)[-1] in ("create", "update", "delete", "send")}
    checked = {n for n in out if P[n]["kind"] == "read" or P[n]["kind"] in kinds}
    return out, checked, time.perf_counter_ns() - a

def wilson_low(k, n, z=1.96):
    if n == 0: return 0.0
    p = k / n; d = 1 + z * z / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d

def tests(d, types):
    return {s: [t for t in types if hashlib.sha256(f"{S}:{d}:{t['type']}".encode()).digest()[0] < 0x80] for s, S in SEEDS.items()}

def meters(rows, d):
    n = max(1, len(rows)); k = sum(r["exact"] for r in rows); r_ = k / n
    b_s = sum(r["edge_s"] + r["lookup_ns"] * 1e-9 for r in rows) / n
    b_usd = sum(r["edge_usd"] + r["lookup_ns"] * 1e-9 * CPU_USD_PER_S for r in rows) / n
    b_tok = sum(r["prompt_tokens"] + r["completion_tokens"] for r in rows) / n
    par = PARITY[d]; parity = (par is not None and r_ >= par)
    f = {"time": A["s"] / b_s, "usd_list": A["usd"] / b_usd, "usd_best": (A["usd"] * BEST) / (b_usd * BEST), "tokens": A["tokens"] / b_tok}
    return {"test": len(rows), "exact": k, "r": r_, "r_wilson95_low": wilson_low(k, len(rows)), "b_s": b_s, "b_usd": b_usd, "b_tokens": b_tok,
            "b_calls": 1, "letter_bytes": sum(r["letter_bytes"] for r in rows) / n, "factor": f, "parity": parity,
            "parity_ref": par, "factor_at_parity": {m: (v if parity else 0) for m, v in f.items()},
            "c_exact_cache_answers": 0, "b_beats_c": k > 0}

if __name__ == "__main__":
    mode = sys.argv[1]; t0 = time.perf_counter()
    if mode == "letters":
        H = {d: host(d) for d in DOMAINS}; low = sorted({n.lower() for d in DOMAINS for n in H[d][0]}, key=len, reverse=True)
        jobs = [(d, t) for d in DOMAINS for t in H[d][1]]
        with ThreadPoolExecutor(16) as ex: outs = list(ex.map(lambda j: {"domain": j[0], "type": j[1]["type"], **edge(j[0], j[1]["prompt"], H[j[0]][4], low)}, jobs))
        with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f:
            for o in outs: f.write(json.dumps(o, ensure_ascii=False) + "\n")
        print(json.dumps({"types": len(outs), "rejected": sum(o["rejected"] for o in outs), "usd": round(sum(o["edge_usd"] for o in outs), 6),
                          "wall_s": round(time.perf_counter() - t0, 3), "sha256": hashlib.sha256(open(sys.argv[2], "rb").read()).hexdigest()}))
    else:
        d = sys.argv[2]; tools, types, P, I, K, build_ns = host(d); T = tests(d, types)
        if mode == "count":
            L = {o["type"]: o for o in map(json.loads, open(sys.argv[3], encoding="utf-8")) if o["domain"] == d}; out_path = sys.argv[4]
            get = lambda t: L[t["type"]]
        else:
            low = sorted({n.lower() for dd in DOMAINS for n in (host(dd)[0] if dd != d else tools)}, key=len, reverse=True); out_path = sys.argv[3]
            cache = {}
            def get(t):
                if t["type"] not in cache: cache[t["type"]] = edge(d, t["prompt"], K, low)
                return cache[t["type"]]
            with ThreadPoolExecutor(8) as ex: list(ex.map(get, {t["type"]: t for s in T for t in T[s]}.values()))
        res = {"mode": mode, "domain": d, "index_keys": len(K), "index_build_ns": build_ns, "splits": {}, "rows": []}
        for s, ts in T.items():
            rows = []
            for t in ts:
                e = get(t); letter = None if e["rejected"] else e["letter"]
                raw, chk, ns = assemble(letter, K, P)
                rows.append({"split": s, "type": t["type"], "truth": sorted(t["truth"]), "b": sorted(chk), "exact": chk == t["truth"],
                             "exact_unchecked": raw == t["truth"], "missing": sorted(t["truth"] - chk), "extra": sorted(chk - t["truth"]),
                             "lookup_ns": ns, **{k: e[k] for k in ("edge_s", "edge_usd", "prompt_tokens", "completion_tokens", "letter_bytes", "rejected")}})
            res["splits"][s] = meters(rows, d); res["rows"] += rows
        one = res["splits"]["a"]
        res["two_agents"] = {"index_build_s_once": build_ns * 1e-9, "agent2_per_task_s": one["b_s"], "agent2_per_task_usd": one["b_usd"],
                             "agent2_index_cost": 0, "note": "agent 2 reuses the compiled index; its cost is its own edge call + lookups"}
        res["wall_s"] = round(time.perf_counter() - t0, 3)
        json.dump(res, open(out_path, "w", encoding="utf-8", newline="\n"), indent=1)
        print(json.dumps({"domain": d, "a": {k: res["splits"]["a"][k] for k in ("test", "exact", "r", "factor", "parity")},
                          "b": {k: res["splits"]["b"][k] for k in ("test", "exact", "r")}, "wall_s": res["wall_s"]}))
