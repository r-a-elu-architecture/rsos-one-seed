"""CYAN5 SQuAD row: the question is the sentence with one particle selected out (SELECT); cyan inverts SELECT on the
host's own state. The BOOK is the reader's own representation (distilbert-base-cased-distilled-squad, its encoder's
token states; nothing installed, nothing trained).
WHITE (once per article, charged to its questions): one encoder pass per sentence; for every held particle w of the
  sentence (CYAN3's held phrases: names, numbers, dates, quoted spans) the state of the sentence with w selected out =
  the mean of the sentence's token states outside w's tokens; and the sentence's whole state (all its tokens).
SELECTION: one encoder pass of the question; its state with the question word selected out. The particle lands at
  the held (sentence minus w) state nearest the question's (cosine); w is the answer. Landing needs the two reads of
  the host's own state to agree: the sentence of the nearest (sentence minus w) is also the sentence whose whole state
  is nearest the question's whole state. Otherwise DEFICIT: the reader on that sentence's paragraph (counted).
Blue, turquoise, boundaries, parity and meters: CYAN3's run_c3, unchanged (the reader on the BM25 paragraph; RAG with
  provider caching on the sealed sample).
  dev: article 1, 20 questions (RAG on all 20); run: articles 4 and 5, the 120 questions of SEAL_CYAN4_RAG_SAMPLE.json"""
import json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cyan1"))
from rows import c3_squad as S

WHQ = ("what", "which", "who", "whom", "whose", "when", "where", "how", "many", "much", "long", "far", "old", "large", "year", "?")

def enc(texts):
    """The reader's own token states (its encoder, last layer), with offsets; batched."""
    R = S.reader(); tok, m, torch = R["tok"], R["m"], R["torch"]; out = []
    for i in range(0, len(texts), 32):
        b = texts[i:i + 32]; e = tok(b, truncation=True, max_length=160, padding=True, return_offsets_mapping=True, return_tensors="pt")
        off = e.pop("offset_mapping").tolist()
        with torch.no_grad(): H = m.distilbert(input_ids=e["input_ids"], attention_mask=e["attention_mask"]).last_hidden_state.numpy()
        for j in range(len(b)):
            keep = [k for k, (a, z) in enumerate(off[j]) if z > a]; out.append((H[j][keep], [tuple(off[j][k]) for k in keep]))
    return out

def unit(v): return v / (np.linalg.norm(v) + 1e-9)

def white_of(art):
    w = S.white_of(art, held=False); E = enc([x[2] for x in w["sents"]]); minus, owner, part, whole = [], [], [], []
    for k, ((H, off), x) in enumerate(zip(E, w["sents"])):
        whole.append(unit(H.mean(0)))
        for ph, typ, pos in x[5]:
            a, z = pos - x[3], pos - x[3] + len(ph); out_ = [i for i, (p, q) in enumerate(off) if q <= a or p >= z]
            if out_ and len(out_) < len(off): minus.append(unit(H[out_].mean(0))); owner.append(k); part.append(ph)
    w["minus"] = np.array(minus) if minus else np.zeros((0, 768)); w["owner"] = owner; w["part"] = part; w["whole"] = np.array(whole)
    return w

class SelectHost(S.Host):
    def tasks(s, mode):
        t = super().tasks(mode)
        if mode != "dev":
            ids = set(sorted(json.load(open(S.SAMPLE))["ids"])[:int(os.environ.get("CYAN5_SQUAD_N", "60"))])   # the smallest cycle
            t = [x for x in t if x[2]["id"] in ids]; s.sealed_n = len(t)
        return t
    def white(s, mode): return {a["title"]: white_of(a) for a in s.arts}, []
    def select(s, t, W):
        w = W[t[0]]; q = t[2]["question"]; (H, off), = enc([q])
        keep = [i for i, (a, z) in enumerate(off) if q[a:z].lower() not in WHQ]
        qm = unit(H[keep].mean(0)) if keep else unit(H.mean(0)); qw = unit(H.mean(0))
        if len(w["minus"]):
            j = int(np.argmax(w["minus"] @ qm)); k = w["owner"][j]; kw = int(np.argmax(w["whole"] @ qw))
            pi, si = w["sents"][k][:2]
            return {"article": t[0], "p": pi, "s": si, "k": k, "landed": k == kw, "particle": w["part"][j], "digest": w["digest"]}, 8 * 6
        k = w["bm25s"].top(q); pi, si = w["sents"][k][:2]
        return {"article": t[0], "p": pi, "s": si, "k": k, "landed": False, "digest": w["digest"]}, 8 * 6
    def act(s, t, sel, W):
        if sel["digest"] != W[sel["article"]]["digest"] or not sel["landed"]: return None
        return {"answer": sel["particle"], "level": "particle (SELECT inverted)"}

def run(mode):
    S.Host = SelectHost; S.SAMPLE = os.path.join(HERE, "..", "cyan4", "SEAL_CYAN4_RAG_SAMPLE.json")
    arts = S.load()
    return S.run_c3("dev", arts[:1], qn=20) if mode == "dev" else S.run_c3("run", arts[3:5])

if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]; t0 = time.perf_counter(); r = run(mode); r["seconds"] = time.perf_counter() - t0
    json.dump(r, open(out, "w", newline="\n"), indent=1, default=str)
    n = r["notes"]; print("squad", mode, "f1/em", {k: [round(x, 3) for x in v] for k, v in n["quality_mean_f1_em"].items()}, "levels", n["levels_opened"], "s", round(r["seconds"], 1))
