"""New seed letters name the final genesis letter (owner 3 Dec 16:05). seed_kernel.py stays byte for byte as sealed
(pinned in SEAL_SEED1_B4.sha256); its make_letter reads the module name GENESIS at call time, so this module sets it from
spec/seed_network/GENESIS_SUPERSEDES.json after checking that hash against GENESIS_LETTER.txt. Import this instead of
seed_kernel to make new letters; letters made before keep the draft's hash and stay unchanged."""
import hashlib, json, os

import seed_kernel as k

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SUPERSEDES = json.load(open(os.path.join(ROOT, "spec", "seed_network", "GENESIS_SUPERSEDES.json"), encoding="utf-8"))
_text = open(os.path.join(ROOT, SUPERSEDES["genesis_file"]), "rb").read()
assert "sha256:" + hashlib.sha256(_text).hexdigest() == SUPERSEDES["genesis"], "GENESIS_LETTER.txt differs from its named hash"
k.GENESIS = SUPERSEDES["genesis"]
make_letter, verify, letter_id, rehash, Node, GENESIS = k.make_letter, k.verify, k.letter_id, k.rehash, k.Node, k.GENESIS
