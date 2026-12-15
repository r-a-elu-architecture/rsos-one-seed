#!/usr/bin/env python3
"""SEED1 field FN · topology-free (SEAL_SEED1_A1.md): the same letters on the same nodes arranged as star, mesh, chain,
partitioned-then-rejoined, and one link behind a long delay. Prediction: identical letters and results in 5/5 arrangements;
only the routes differ. $0, local, standard library.

Usage: python fn_topology.py --letters <dir of SRC-X.5 record JSON files> --out <result.json> [--nodes 7] [--seed 0]
"""
import argparse, glob, hashlib, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import seed_kernel as K


def build_letters(record_dir, n_nodes, rnd):
    letters = []
    for i, p in enumerate(sorted(glob.glob(os.path.join(record_dir, "*.json")))):
        rec = json.load(open(p, encoding="utf-8"))
        addr = {"level": rnd.randint(-3, 3), "coords": [rnd.randint(0, 9) for _ in range(rnd.randint(1, 5))],
                "vakog": "".join(rnd.sample("VAKOG", 5)), "state": f"s{i}", "wall": None}
        structure = {"operators": ["LETTER", "LAND", "SIGNAL"], "source": os.path.basename(p)}
        letters.append(K.make_letter(rec, addr, structure))
    # one letter that does not verify (tampered content), to show it is held apart identically everywhere
    bad = json.loads(json.dumps(letters[0])); bad["structure"]["source"] = "tampered"; letters.append(bad)
    return letters


def need_for(node_index, n_nodes):
    # each node needs the letters whose first coordinate falls in its own residue class (landing by need, Law 4)
    return lambda L: (L["address"]["coords"] or [0])[0] % n_nodes == node_index % n_nodes or node_index == 0


def edges_for(kind, n):
    if kind == "star":   return [(0, i) for i in range(1, n)]
    if kind == "mesh":   return [(i, j) for i in range(n) for j in range(i + 1, n)]
    if kind == "chain":  return [(i, i + 1) for i in range(n - 1)]
    if kind in ("partition", "delay"): return [(i, i + 1) for i in range(n - 1)] + [(0, n - 1)]   # a ring
    raise ValueError(kind)


def run(kind, letters, n, seed):
    rnd = random.Random(seed)
    nodes = [K.Node(f"n{i}", need_for(i, n)) for i in range(n)]
    # letters enter at different nodes (origin chosen by seed), exactly as they would be written anywhere
    for L in letters:
        nodes[rnd.randrange(n)].receive(L)
    edges, routes, tick = edges_for(kind, n), {}, 0
    half = n // 2
    while True:
        tick += 1
        moved = 0
        for (a, b) in edges:
            if kind == "partition" and tick <= 5 and ((a < half) != (b < half)):
                continue                                    # cut between the halves for 5 ticks, then rejoined
            if kind == "delay" and (a, b) == (0, n - 1) and tick <= 50:
                continue                                    # one link behind a long delay
            for x, y in ((a, b), (b, a)):
                for lid in nodes[x].lacks(nodes[y]):        # pass on what the other node lacks
                    if nodes[y].receive(nodes[x].held[lid]):
                        moved += 1; routes[f"{x}->{y}"] = routes.get(f"{x}->{y}", 0) + 1
        if moved == 0 and tick > (50 if kind == "delay" else 5):
            break
        if tick > 10000:
            raise RuntimeError("no convergence")
    snaps = {nd.name: nd.snapshot() for nd in nodes}
    result_hash = hashlib.sha256(K.canon(snaps)).hexdigest()
    return {"kind": kind, "ticks": tick, "result_sha256": result_hash, "routes": routes, "nodes": snaps}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--letters", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--nodes", type=int, default=7); ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    letters = build_letters(a.letters, a.nodes, random.Random(a.seed))
    kinds = ["star", "mesh", "chain", "partition", "delay"]
    runs = [run(k, letters, a.nodes, a.seed) for k in kinds]
    hashes = {r["kind"]: r["result_sha256"] for r in runs}
    out = {"field": "FN", "letters": len(letters), "letters_verifying": sum(K.verify(L) for L in letters),
           "nodes": a.nodes, "seed": a.seed, "result_sha256_by_arrangement": hashes,
           "identical_in": sum(1 for h in hashes.values() if h == hashes["star"]), "of": len(kinds),
           "routes_differ": len({json.dumps(r["routes"], sort_keys=True) for r in runs}) > 1,
           "ticks": {r["kind"]: r["ticks"] for r in runs}, "runs": runs}
    json.dump(out, open(a.out, "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: out[k] for k in ("letters", "letters_verifying", "identical_in", "of", "routes_differ", "ticks")}))


if __name__ == "__main__":
    main()
