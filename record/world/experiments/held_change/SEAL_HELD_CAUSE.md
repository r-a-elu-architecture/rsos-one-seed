# SEAL HELD-CAUSE (29 Nov 2026, written after the development checks, pushed before the fresh draw)

**Hypothesis tested (spec §1, H):** on hosts written by others, sending the held cause (one operator) instead of the
change's values does the same change at exact parity with ≥ 10,000× less work on the worst meter than the strongest
value-carrying method, where one cause changes ≥ 20,000 places.

**Assembly (the centre):** both ends hold the tree (held structure: the held state and an identifier index, built once,
reported apart); the sender sends `RENAME old new` and the new state's identity H(base id | operator) (exact landing's quark,
K18); the receiver appends it to its held log; values are produced only where a file is read (the landing).
**Strongest baseline, per meter the least work:** git's own C diff (`git diff -U0`, the changed files known by git), stored by the
receiver (lazy) — time; min(lzma extreme, bz2, zlib) of that diff — bits; the diff as text / 4 — tokens; energy =
time × 65 W; money = kWh × 0.20 USD. **Parity:** each cell's fully materialised receiver state equals the sender's byte
for byte (both arms), and one read at the landing is equal on both arms. **Level per tier:** the median over cells of
each cell's worst-meter factor; unprecedented ≥ 10,000×, strong > 1 on every meter, else not shown; every cell exact.

**Hosts (written by others; tree identities sha256):**
- CPython 3.13.18 standard library, `.py` files without tests and idlelib: 8,113 files, `b595f269…86b6932`;
- the site-packages of this machine (159 packages by their maintainers), `.py` files without tests: 7,404 files,
  `a130aca6…1a63c8c`.

**Development checks (seeds 1000+c; on record, `RESULTS_HELD_CAUSE_dev_*.json`):** stdlib ≥ 20,000 occurrences: worst
10,563 / 11,902 / 15,257 / 46,784×; site-packages ≥ 20,000: 19,913 / 21,863 / 32,587×; stdlib ≥ 2,000: 2,024 / 7,775 /
9,662×; stdlib ≥ 200: 352 / 352 / 574×; every cell exact on both arms.

**Fresh draw (never used), and the predictions stamped here:**
| Tier | Host | Seeds | Cells | Predicted level (median worst meter) |
|---|---|---|---|---|
| A | stdlib, ≥ 20,000 occurrences | 610000 + c | 8 | **unprecedented** (≥ 10,000×) |
| B | site-packages, ≥ 20,000 | 620000 + c | 8 | **unprecedented** (≥ 10,000×) |
| C | stdlib, ≥ 2,000 | 630000 + c | 8 | strong (between 1,000× and 10,000×) |
| D | stdlib, ≥ 200 | 640000 + c | 8 | strong (between 100× and 1,000×) |
Boundary predicted: the factor rises with fan-out across tiers D < C < A.

**Stated with the seal (spec §0):** strongest baseline here is the strongest method that carries the change's values (git's diff, the
best compressor). A tool that already sends this one operator (a codemod script, an LSP rename) sends the same few
bytes: against it the factor is about 1; the contribution is the general operator set held on any host. The seal's time is held by its GitHub push (commit time); the OpenTimestamps stamp is made on the owner's machine. Machine: this workspace,
no other load started.

**Hashes:** `fanout_lazy.py` da4d933807b640f27d42d88feb1cdddded8c2dfa5593323dd86782a6d724613b
**Run command:** `python3 -I fanout_lazy.py <tree> 8 <min occurrences> fresh_<tier> <seed base>` for the four tiers.
