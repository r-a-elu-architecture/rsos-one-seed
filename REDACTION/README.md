# Redacted reading edition

This repository is a **redacted reading edition** of the sealed original release (commit a920013d02fa, 7,893 files,
original root sha256 3b43ca3b69b38a87a1e09ffeb9fd242da2b6e1c1cdedf9c045d8f29257508395). The sealed original is held
privately and unchanged.

- Only prose (.md, .txt, page text in .html) was edited: internal working vocabulary was replaced with plain
  engineering terms. **Every code and data file is byte-identical to the original**, so every re-run gives the same
  numbers (`a1/check_a1.py`, the test suite).
- `REDACTION_MANIFEST.json` lists each edited file with its original and its current sha256.
- `ORIGINAL_SHA256SUMS` lists every file of the original; its own sha256 is the root above.
- `python3 REDACTION/check_redaction.py` proves every file is either the original or a declared redaction of it, and
  that every seal pin to an edited file still resolves (standard library, seconds).
- OpenTimestamps stamps over edited seal files verify against the original hash:
  `ots verify -d <original_sha256 from the manifest> <file>.ots`.
