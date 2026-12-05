"""UTSA (UCR Semantic Segmentation archive, Gharghabi et al. 2017; https://www.cs.ucr.edu/~eamonn/FLOSS/datasets_seg.zip)
into the TCPD form that experiments/cyan1/rows/row03_tcpd.load() reads, so r3l_land.py and r3l_launch.py run unchanged
with only the data path changed.
  Kept: the series with >= MIN_N points (the cost law's 10^6 size, SEAL_ROW03_LETTER.md section 6), chosen by length
        alone, before any value is read.
  Each letter is copied as its text token, verbatim (MATLAB %.7e as published), into the JSON array: the float64 that
        json.load() parses from it is the float64 of the published text.
  The authors' labels from the file name (name_window_cp1[_cp2...]) go to annotations.json as one annotator,
        {"utsa": [cp1, ...]}; the window is kept as "window".
  The manifest (sha256 of the zip and of every file written) goes to experiments/row03l/UTSA_MANIFEST.json.
  python -I utsa_build.py <datasets_seg.zip> <out dir>"""
import hashlib, json, os, sys, zipfile
MIN_N = 9880
HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    zp, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    if os.listdir(out): sys.exit(f"{out} is not empty")
    z = zipfile.ZipFile(zp); ann = {}; kept = []; skipped = []
    for i in sorted(z.infolist(), key=lambda i: i.filename):
        if not i.filename.endswith(".txt"): continue
        stem = os.path.basename(i.filename)[:-4]; toks = [l.strip().decode("ascii") for l in z.read(i).splitlines() if l.strip()]
        if len(toks) < MIN_N: skipped.append((stem, len(toks))); continue
        parts = stem.split("_"); window, cps = int(parts[1]), [int(x) for x in parts[2:]]
        body = '{"name": ' + json.dumps(stem) + ', "n_obs": ' + str(len(toks)) + ', "n_dim": 1, "window": ' + str(window) + \
               ', "series": [{"label": "V1", "type": "float", "raw": [' + ", ".join(toks) + "]}]}\n"
        json.loads(body)                                                      # valid JSON, as load() will read it
        open(os.path.join(out, stem + ".json"), "w", newline="\n").write(body); ann[stem] = {"utsa": cps}; kept.append((stem, len(toks)))
    json.dump(ann, open(os.path.join(out, "annotations.json"), "w", newline="\n"), indent=1, sort_keys=True)
    sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    members = {i.filename: hashlib.sha256(z.read(i)).hexdigest() for i in sorted(z.infolist(), key=lambda i: i.filename) if not i.is_dir()}
    man = {"source": "https://www.cs.ucr.edu/~eamonn/FLOSS/datasets_seg.zip", "zip_sha256": sha(zp), "zip_members_sha256": members, "min_n": MIN_N,
           "kept": {s: n for s, n in kept}, "skipped_short": {s: n for s, n in skipped},
           "files": {f: sha(os.path.join(out, f)) for f in sorted(os.listdir(out))}}
    json.dump(man, open(os.path.join(HERE, "UTSA_MANIFEST.json"), "w", newline="\n"), indent=1)
    print("kept", len(kept), "skipped", len(skipped), "files", len(man["files"]))

if __name__ == "__main__":
    main()
