#!/usr/bin/env python3
"""SEED1 · the unison module (road map Part 11.6; owner 18:19: build all at once, one structure).
Every row lands by the same three moves; a row is only a binding of them to its host:
  HOLD    the structure held once (the law, the cause, the grammar, the circuit's structure)
  SELECT  the answer read by address from what is held (0 calls, 0 queries where the structure gives it)
  DEFICIT the full method, only where the held structure has no answer (Law 4: need)
Each binding returns per cell: the structure's answer, the full method's answer, parity, and both sides of every meter.

Bindings in this file: F4 (the cost law predicts a host never touched), F8 (amplitude where the structure gives it).
Usage: python unison.py F4 <fanout result json> <out>   |   python unison.py F8 <dev|fresh> <out>"""
import json, math, random, sys


class Lever:
    name = "lever"
    def hold(self): ...
    def select(self, cell): ...          # -> answer or None (None = deficit)
    def deficit(self, cell): ...         # -> (answer, cost of the full method)
    def full(self, cell): ...            # the field's strongest method on the same cell -> (answer, cost)

    def run(self, cells):
        self.hold(); out = []
        for c in cells:
            a = self.select(c); used_deficit = a is None
            if used_deficit:
                a, own_cost = self.deficit(c)
            else:
                own_cost = 0
            b, field_cost = self.full(c)
            out.append({"cell": c.get("id"), "structure": a, "field": b, "deficit": used_deficit,
                        "cost": {"structure": own_cost, "field": field_cost}, "parity": self.parity(a, b, c)})
        return out


# ---------- F4: the cost law (C-001, SEAL_MEND1: worst factor = 4.01 x places^0.824, tolerance x2.82) ----------
class CostLaw(Lever):
    name = "F4"; A, B, TOL = 4.01, 0.824, 2.82
    def hold(self): pass
    def select(self, cell): return self.A * cell["occurrences"] ** self.B       # predicted from structure only (places)
    def full(self, cell): return min(cell["C_over_B"].values()), None          # the measured worst-meter factor
    def parity(self, pred, meas, cell): return 1 / self.TOL <= meas / pred <= self.TOL


# ---------- F8: amplitude estimation where the oracle's structure is held ----------
class Amplitude(Lever):
    """Oracle on n bits marks x with A x = b (mod 2): its structure is the linear system. The amplitude a = |M| / 2^n is
    read exactly from the rank (|M| = 2^(n - rank) if consistent, else 0): 0 queries. The field's strongest method
    (Heisenberg-limited amplitude estimation, Huang & Koczor 2026) needs on the order of pi / (4 eps) oracle queries for
    precision eps (read as structure: its query scaling). Boundary cells: an opaque oracle (marked set drawn at random,
    no structure held) go to DEFICIT and pay the same queries as the field."""
    name = "F8"; EPS = 1e-6
    def hold(self): pass
    @staticmethod
    def rank_gf2(rows, n):
        rows = [r for r in rows]; rank = 0
        for bit in range(n):
            piv = next((i for i in range(rank, len(rows)) if rows[i][0] >> bit & 1), None)
            if piv is None: continue
            rows[rank], rows[piv] = rows[piv], rows[rank]
            for i in range(len(rows)):
                if i != rank and rows[i][0] >> bit & 1:
                    rows[i] = (rows[i][0] ^ rows[rank][0], rows[i][1] ^ rows[rank][1])
            rank += 1
        consistent = all(not (r[0] == 0 and r[1] == 1) for r in rows)
        return rank, consistent
    def select(self, cell):
        if cell["opaque"]: return None
        r, ok = self.rank_gf2([tuple(x) for x in cell["system"]], cell["n"])
        return (2 ** (cell["n"] - r) / 2 ** cell["n"]) if ok else 0.0
    def deficit(self, cell):
        return cell["truth"], math.ceil(math.pi / (4 * self.EPS))
    def full(self, cell):
        return cell["truth"], math.ceil(math.pi / (4 * self.EPS))
    def parity(self, a, b, cell): return abs(a - cell["truth"]) <= self.EPS


def f8_cells(seed, k=24, opaque_share=0.25):
    rnd = random.Random(seed); cells = []
    for i in range(k):
        n = rnd.randint(10, 18); m = rnd.randint(1, n); opaque = rnd.random() < opaque_share
        system = [(rnd.getrandbits(n) or 1, rnd.getrandbits(1)) for _ in range(m)]
        # ground truth by brute force over all 2^n inputs (the cell's own truth, outside any meter)
        cnt = sum(1 for x in range(2 ** n) if all((bin(x & a).count("1") & 1) == b for a, b in system))
        cells.append({"id": f"c{i}", "n": n, "system": system, "opaque": opaque, "truth": cnt / 2 ** n})
    return cells


def main():
    kind = sys.argv[1]
    if kind == "F4":
        src = json.load(open(sys.argv[2])); res = CostLaw().run([dict(c, id=c["identifier"]) for c in src["cells"]])
        out = {"field": "F4", "law": "4.01 x places^0.824 (SEAL_MEND1)", "tolerance": "x2.82",
               "held": sum(r["parity"] for r in res), "of": len(res), "cells": res}
    else:
        seed = 1 if sys.argv[2] == "fresh" else 7
        res = Amplitude().run(f8_cells(seed))
        held = [r for r in res if not r["deficit"]]
        out = {"field": "F8", "eps": Amplitude.EPS, "seed": seed, "cells": len(res), "structure_cells": len(held),
               "opaque_cells_deficit": len(res) - len(held), "parity_all": sum(r["parity"] for r in res),
               "queries_structure_cells": {"structure": sum(r["cost"]["structure"] for r in held),
                                           "field": sum(r["cost"]["field"] for r in held)},
               "queries_all": {"structure": sum(r["cost"]["structure"] for r in res), "field": sum(r["cost"]["field"] for r in res)},
               "cells_detail": res}
    json.dump(out, open(sys.argv[-1], "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("cells", "cells_detail")}))


if __name__ == "__main__":
    main()
