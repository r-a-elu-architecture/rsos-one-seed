"""CYAN5 results addendum (owner, after the seal; no sealed file changed): appended to RESULTS_CYAN5.md after
c5_fresh.ps1 wrote it. Per row: the worst counted meter of C/B and of T/B with its value, the triangle and the level;
then the SQuAD DEFICIT disclosure.
  python c5_addendum.py"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ["1p", "2", "3", "3n", "4", "5", "6", "7", "7d", "8", "11", "12", "git", "macro", "squad"]

def num(x):
    if x in (None, "None"): return None
    if x in ("inf", math.inf): return math.inf
    return float(x)

def worst(d):
    v = {k: num(x) for k, x in d.items() if num(x) is not None}
    if not v: return "n/a"
    k = min(v, key=v.get); return f"{k} {v[k]:.3g}" if v[k] != math.inf else f"{k} inf"

def main():
    tab = json.load(open(os.path.join(HERE, "RESULTS_CYAN5.json"))); dev = json.load(open(os.path.join(HERE, "DEV_C5_SQUAD.json")))["notes"]
    L = ["", "## Level on the worst meter, every row (fresh cells; addendum, owner 22:4x) [measured]", "",
         "| Row | Data | Parity | Worst meter C/B (cyan) | Worst meter T/B (turquoise) | Worst meter T/C | Triangle | Level |",
         "|---|---|---|---|---|---|---|---|"]
    for k in ORDER:
        v = tab.get(k)
        if v is None: continue
        if "crash" in v: L.append(f"| {k} | crash | | | | | | {str(v['crash'])[:100]} [measured] |"); continue
        L.append(f"| {k} | {v.get('data')} | {'yes' if v['parity'] else 'no'} | {worst(v['C/B'])} | {worst(v['T/B'])} | {worst(v['T/C'])} | {v.get('triangle')} | {v['level']} |")
    q = dev["quality_mean_f1_em"]; lv = dev["levels_opened"]
    L += ["", "## Disclosure: the SQuAD row's DEFICIT path (owner, after the seal) [measured]", "",
          f"- The SQuAD row's development F1 was {q['cyan'][0]:.3f} (EM {q['cyan'][1]:.3f}) against the reader's "
          f"{q['blue_reader'][0]:.3f}, with {lv.get('paragraph', 0)} of {sum(lv.values())} questions at DEFICIT "
          "(`DEV_C5_SQUAD.json`) [measured].",
          "- This points to a defect in the row's DEFICIT path: at DEFICIT the reader is the same reader blue uses, so its "
          "answers should track the reader's own F1 [measured]. The address the DEFICIT path reads is checked from the raw "
          "outputs after the run, without changing any sealed file [measured].",
          "- **The check, read from the development raw outputs only (no sealed file changed):** at DEFICIT the reader's answer "
          "equalled the blue reader's answer on 2 of the 9 DEFICIT questions [measured]. The address the DEFICIT path reads is the "
          "paragraph of the nearest held (sentence minus particle) state, the read that disagreed with the whole-state read "
          "(`r5_select.py`, select); the BM25 address, which blue's reader reads, is used only when the article holds no particle "
          "state [measured].",
          "- The fresh SQuAD line above comes from the sealed build, run in the second crash re-run (`STALL_CYAN5.md`), and is "
          "reported as it came out [measured].",
          "- Rows 1p, 2 and 11 above come from the second crash re-run and row 6 from its run alone; the first fresh pass's crash "
          "and timeout records stay on file (`RESULTS_CYAN1_run_c5run.json`, `rowlogs/*_first.log`, `rowlogs/*_rerun1.log`) [measured]."]
    open(os.path.join(HERE, "RESULTS_CYAN5.md"), "a", newline="\n", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__":
    main()
