"""LETTER1 replay, series host: one UTSA run series through adapt_series.land_series, compared with its sealed row log
(experiments/row03l/rowlogs/utsarun_<name>.json, RESULTS_ROW03_UTSA): cps_final (equal lists) and letters_byte_exact (equal counts;
every letter checked by land_exact). Nothing else is compared.
Fields: series, n, cps_equal, letters_equal, sealed_letters, replay_letters, seconds.
  python replay_series.py <series name> <out json>"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
t0 = time.perf_counter()
import adapt_series as A
name, outp = sys.argv[1], sys.argv[2]
dev, fresh = A.R.split(A.R.load()); r = {x["name"]: x for x in fresh}[name]
got = A.land_series(r); sealed = json.load(open(os.path.join(ROOT, "experiments", "row03l", "rowlogs", f"utsarun_{name}.json")))
out = {"series": name, "n": got["n"], "cps_equal": got["cps_final"] == sealed["cps_final"],
       "letters_equal": got["letters_byte_exact"] == sealed["letters_byte_exact"], "sealed_letters": sealed["letters_byte_exact"],
       "replay_letters": got["letters_byte_exact"], "seconds": round(time.perf_counter() - t0, 1)}
json.dump(out, open(outp, "w", newline="\n"), indent=1); print(json.dumps(out))
