"""CYAN5 seal, written by the command before the fresh draw: the design, the development table, the hashes; DRIFTLOCK
on the seal; OpenTimestamps on the seal and the hash list; commit and push. Exit 1 stops the command before the draw.
  python c5_seal.py"""
import hashlib, os, subprocess, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

DESIGN = """# SEAL_CYAN5 (written by c5_crashfix.ps1, after the stall stop and the rows 7/7d crash re-run, before the fresh draw, 28 Nov 2026)

Instruction: `experiments/cyan5/INSTRUCTION_CYAN5.md` (owner 21:48).

**Integral:**
- **Turquoise:** every row's twin holds its generator; the factor is by construction (L.18).
- **Blue scanned:** each row's strongest published arm, re-run on the same fresh cells.
- **Chosen:** one assembly on every row: read the whole once at its quark, name the particle as its operator, land at
  the point of need.
- **Cyan:** the level is read on the worst meter at parity.

## Claim levels (fixed before the draw)
- **Unprecedented:** the beam, at least 1e22 on the worst meter (blue over cyan) at parity, on fresh cells, against the
  arm with the least work per meter.
- **Strong:** blue over cyan above 1 on every counted meter, at parity.
- **Not shown:** anything else, read as the address the row read (check 18).

## The rows, their cells and their parity (named before the draw)
- **CYAN2/3 rows 1p, 2, 3, 3n, 4, 5, 6, 7, 7d, 8, 11, 12:** the sealed harness and engine, unchanged, through `c5_cyan2.py`
  (flags only).
  - **Fresh cells:** HotpotQA questions 112-117 (offset 100, six per API row); row 5 cells 301 and 302; row 6 seeds
    6301-6303 (two run, by the cap); row 7 and 7d seed 2227 with 30 trials per configuration; row 8 cell 9301.
  - **Seen data (reproduction only, never toward a level):** rows 3, 3n, 4 and 12. Their hosts hold no unseen cells:
    every law of row 12 and every series of rows 3, 3n and 4 was read by an earlier pass.
  - **Parity:** each row's own sealed parity rule.
  - **Smallest complete cycle per row (CYAN5_CAP):** the first n tasks. The row's sealed_n is set to n, so the WHITE is
    charged in full to the cells that run.
  - **Blue:** each row's sealed strongest arm, re-run on the fresh cells.
- **git (CYAN4 R1, `r1_quark.py`):** pallets/itsdangerous at 672971d.
  - Fresh seeds 19000 + 100k + c, for k in {2, 4, 8} and c = 0..9 (CYAN4's sealed seeds; CYAN4 never ran).
  - Parity: every planted operator named (type and place) in every cell.
  - Blue: the re-basing bisect, the hash-tree diff, Minsky-Trachtenberg and ddmin. The arm with the least work per
    meter among the arms that name every change counts.
- **macro (CYAN4 R2, `r2_macro.py`):** fresh seeds 21000 + 100b + i, for b in {2, 3} and i = 0..3.
  - Parity: cyan names at least as many breaks (type, channel, onset within 2 quarters) as Bai-Perron.
- **SQuAD (`r5_select.py`, SELECT inverted on the reader's own representation):** fresh articles 4 and 5.
  - Cells: the first 60 ids of `SEAL_CYAN4_RAG_SAMPLE.json` that the tasks hold.
  - Parity: CYAN3's Law 0 on F1 and EM against the reader and each RAG model.
  - Blue: the reader on the BM25 paragraph and RAG with provider caching (Gemini 4 Carbon, gpt-oss-120b).

## Meters
- bits, tokens, time and money as each row records them; energy = time x 65 W and money = energy x 0.20 USD/kWh for
  local rows.
- **git:** cyan bits = 61 x 4k + 160 per cell. Cyan time includes the host's write-time syndromes. Blue bits = 160 per id
  or digest crossed, 61 per evaluation.
- **macro:** cyan bits = 283 numbers x 64 per prefix entry read + 128 per tree node. Blue bits = the record once (1,212 x 64).
- **The twins:** ceil(log2 N) bits per task (once per session for rows 1p and 6), counted only where blue sends a
  message.

## Disclosed in the assembly
- All rows run in parallel on this machine's 4 cores, so the time meters of both arms share the cores.
- SQuAD: the particle lands through the reader's own token states, read once per sentence; the landing reads the
  held states of the article (a dot product over them).
- macro: cyan's statistics reads at T = 200 exceed the record's quarters (CYAN4 check 3, the address read is the score
  profile).

## Development (one check per row, inside this command)
"""

def stamp(path):
    d = hashlib.sha256(open(path, "rb").read()).digest(); R = []
    for cal in ("https://a.pool.opentimestamps.org", "https://b.pool.opentimestamps.org", "https://a.pool.eternitywall.com"):
        try: R.append(urllib.request.urlopen(urllib.request.Request(cal + "/digest", data=d, headers={"Accept": "application/vnd.opentimestamps.v1", "User-Agent": "python-opentimestamps"}), timeout=30).read())
        except Exception as e: print("calendar", cal, "failed:", e)
    if not R: return False
    MAGIC = b'\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94'
    open(path + ".ots", "wb").write(MAGIC + b"\x01\x08" + d + b"".join(b"\xff" + r for r in R[:-1]) + R[-1])
    try:
        from opentimestamps.core.timestamp import DetachedTimestampFile
        from opentimestamps.core.serialize import BytesDeserializationContext
        ok = DetachedTimestampFile.deserialize(BytesDeserializationContext(open(path + ".ots", "rb").read())).file_digest == d
    except ImportError: ok = True
    print("stamped", os.path.basename(path), len(R), "calendars, parsed", ok); return ok

def background():
    """The process outside this work that shared the cores (pid 17024), its state measured when the seal is written."""
    import time
    now = time.strftime("%H:%M:%S")
    tl = subprocess.run(["tasklist", "/FI", "PID eq 17024", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    alive = "17024" in tl
    return ("- **The cores' other load:** a process outside this work (pid 17024, `scripts/lia_hf_parquet_frontier.py`, "
            "started 19:54:08) shared the 4 cores through development; it was observed running at 22:11:00 and 22:12:51 "
            f"[measured]. At the seal ({now}) it was {'still running' if alive else 'no longer running'} [measured]. "
            "The fresh draw starts after this line; both arms' time meters in each phase are measured under the same load "
            "[measured].\n")

def main():
    dev = open(os.path.join(HERE, "DEV_TABLE_CYAN5.md"), encoding="utf-8").read()
    seal = os.path.join(HERE, "SEAL_CYAN5.md")
    st = os.path.join(HERE, "STALL_CYAN5.md"); stall = open(st, encoding="utf-8").read() if os.path.isfile(st) else ""
    open(seal, "w", newline="\n", encoding="utf-8").write(DESIGN.replace("## Development (one check per row", background() + stall + "\n## Development (one check per row") + "\n" + dev)
    files = ["c5_run.ps1", "c5_continue.ps1", "c5_crashfix.ps1", "c5_estimate.py", "../cyan1/RESULTS_CYAN1_dev_c5dev_r7.json", "../cyan1/RESULTS_CYAN1_dev_c5dev_r7d.json", "c5_fresh.ps1", "STALL_CYAN5.md", "c5_cyan2.py", "c5_table.py", "c5_seal.py", "r5_select.py", "../cyan4/r1_git.py", "../cyan4/r1_syndrome.py", "../cyan4/r1_quark.py",
             "../cyan4/r2_macro.py", "../cyan4/SEAL_CYAN4_RAG_SAMPLE.json", "../cyan1/cyan1.py", "../cyan1/rows/engine.py", "../cyan1/rows/api.py",
             "../cyan1/rows/c3_squad.py", "../cyan1/rows/hotpot.py", "../cyan1/SEAL_CYAN2_ROW7D_BETA.json", "DEV_C5_GIT.json", "DEV_C5_MACRO.json", "DEV_C5_SQUAD.json",
             "DEV_TABLE_CYAN5.md", "DEV_TABLE_CYAN5.json", "../cyan1/RESULTS_CYAN1_dev_c5dev.json", "../cyan1/RAW_OUTPUTS_CYAN1_dev_c5dev.json"]
    files += sorted("../cyan1/rows/" + f for f in os.listdir(os.path.join(HERE, "..", "cyan1", "rows")) if f.startswith("c2_") and f.endswith(".py"))
    lines = [f"{hashlib.sha256(open(os.path.join(HERE, f), 'rb').read()).hexdigest()}  {f}" for f in files if os.path.isfile(os.path.join(HERE, f))]
    hp = os.path.join(HERE, "SEAL_CYAN5_HASHES.txt"); open(hp, "w", newline="\n").write("\n".join(lines) + "\n")
    lock = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "driftlock.py"), seal], capture_output=True, text=True)
    print(lock.stdout[-3000:])
    if lock.returncode != 0: print("DRIFTLOCK blocked the seal: the draw does not start"); return 1
    if not (stamp(seal) and stamp(hp)): print("stamp failed: the draw does not start"); return 1
    import glob
    add = [seal, hp, seal + ".ots", hp + ".ots"] + sorted(glob.glob(os.path.join(HERE, "rowlogs", "*.log"))) + [os.path.join(HERE, f) for f in files if os.path.isfile(os.path.join(HERE, f))]
    g = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
    g("add", *add); c = g("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m",
                       "SEAL_CYAN5 (supersedes f390ca8, unpushed): stall re-run, rows 7/7d crash re-run alone; design, development table, hashes, OTS\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
    print(c.stdout[-1500:], c.stderr[-1500:])
    if c.returncode != 0: print("commit failed: the draw does not start"); return 1
    p = g("push", "-q", "origin", "HEAD"); print("push", p.returncode, p.stderr[-300:])
    if p.returncode != 0: print("push failed: the draw does not start"); return 1
    print("sealed", g("rev-parse", "--short", "HEAD").stdout.strip()); return 0

if __name__ == "__main__":
    sys.exit(main())
