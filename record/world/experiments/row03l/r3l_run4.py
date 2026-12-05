"""Runs a launcher (r3l_launch_s) unchanged with at most MAX processes at once (owner, 2 Dec: 26 processes on 4 cores moved
the range). subprocess.Popen is wrapped so that each new process waits for a free slot; the launcher's code, its
aggregation and its wall measure are untouched. One process per series; the launcher starts them in its own order.
  python r3l_run4.py <launcher module> dev|run <tag>"""
import importlib, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MAX = 4
_Popen = subprocess.Popen; _live = []

def gated(*a, **k):
    while True:
        _live[:] = [p for p in _live if p.poll() is None]
        if len(_live) < MAX: break
        time.sleep(1.0)
    p = _Popen(*a, **k); _live.append(p); return p

if __name__ == "__main__":
    mod = importlib.import_module(sys.argv[1])
    mod.subprocess.Popen = gated
    sys.argv = [sys.argv[1] + ".py"] + sys.argv[2:]
    mod.main()
