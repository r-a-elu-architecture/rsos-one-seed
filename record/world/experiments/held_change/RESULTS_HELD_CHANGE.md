# HELD-CHANGE: the operator sent instead of its values (built and run here, 29 Nov 00:10-00:30; development, not sealed)

Owner 00:08: test it here with RSOS and the estates, apply what the project needs. Lesson 88 applied: hold what the
strongest arm's standard form does not carry; here, the **operator that generated the change** (the cause), held and
unfolded by the receiver, against the **values of the change** (a compressed delta). Parity = the receiver's digest of the
new state equals the sender's (exact). Every number [measured] on this machine; cells drawn by seed; no seal.

## 1. The 2025 ledger in RSOS form (293 tiers; REPLAY-L's snapshot and grammar; REPLAY-OP's operators), seen host
| k operators | tiers changed | exact (exact landing / strongest baseline) | bits C/B | tokens C/B (text / 4) | time C/B (strongest baseline's fastest form) |
|---|---|---|---|---|---|
| 1 | 1.2 | 30/30, 30/30 | 13.5 | 10.4 | 0.059 |
| 4 | 7.2 | 30/30, 30/30 | 15.1 | 23.2 | 0.068 |
| 16 | 29.1 | 30/30, 30/30 | 10.8 | 26.8 | 0.078 |
| 64 | 86.6 | 30/30, 30/30 | 5.5 | 20.7 | 0.098 |
Time is the worst meter: the receiver replays the whole grammar (about 2 ms) where strongest baseline patches the changed lines
(0.11-0.19 ms). Not shown on time.

## 2. Hosts written by others: one operator with fan-out (RENAME of an identifier across the tree)
| Host | cells | exact (exact landing / strongest baseline) | occurrences | bits C/B | tokens C/B | time C/B (worst meter) |
|---|---|---|---|---|---|---|
| pallets/itsdangerous (29 files) | 40 | 40 / 40 | 2-81 | 1.9-63 | 3.6-250 | 0.80-16 |
| CPython `email` package (30 files) | 12 | 12 / 12 | 213-1,266 | 121-527 | 638-2,885 | 26-67 |
| CPython stdlib, no tests (8,113 files) | 6 | 6 / 6 | 24,060-183,810 | **13,000-70,669** | **81,404-513,231** | **33-90** |
Strongest baseline per meter, the least work: bits = min(lzma extreme, bz2, zlib) of the zero-context unified diff; tokens = the diff
as text / 4; time = the changed files known (change tracking), diff built and patched. Exact landing: "RENAME old new" + a
64-bit digest; the receiver applies it to its held tree.

## 3. Read honestly
- **The factor scales with fan-out:** one cause, many places. Bits and tokens pass 10,000x on the stdlib (13,000x and
  81,404x at the smallest cell); time, the worst meter, is 33-90x: **strong on every meter at parity** on those cells,
  not unprecedented by the worst-meter rule.
- **The strongest-arm question (spec §0):** against a channel that carries the change's values (a diff, search/replace
  blocks, a model writing out edits) the factor stands. A system that already sends the operator (a codemod script, an
  LSP rename tool called by an agent) sends the same few bytes: against it the factor is about 1. The contribution is
  the general operator set held on any host (the 12 operators and the kernel), not the rename itself.
- Development only: not sealed, not timestamped; the CPython stdlib and itsdangerous are written by others; the
  ledger is seen.
