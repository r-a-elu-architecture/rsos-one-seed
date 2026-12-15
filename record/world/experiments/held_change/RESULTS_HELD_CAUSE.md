# RESULTS HELD-CAUSE (fresh draw after seal 0b07bf7, pushed 00:50:13; run 00:52–01:15, 29 Nov 2026)

Every number as it came out [measured]; raw per cell: `RESULTS_HELD_CAUSE_fresh_{A,B,C,D}.json`. Level per tier = the
median over cells of each cell's worst-meter factor (strongest baseline's work ÷ exact landing's, per meter the least work of strongest baseline).

| Tier | Host (written by others) | One cause changes | Cells exact (exact landing / strongest baseline / read at the landing) | Worst-meter factor: median (min–max) | Predicted | Level |
|---|---|---|---|---|---|---|
| A | CPython 3.13 stdlib, 8,113 files | 20,201–385,183 places | 8/8 · 8/8 · 8/8 | **22,112× (15,275–36,875)** | unprecedented | **unprecedented** |
| B | site-packages, 159 packages, 7,404 files | 20,001–54,870 places | 8/8 · 8/8 · 8/8 | **25,995× (16,216–38,320)** | unprecedented | **unprecedented** |
| C | CPython stdlib | 2,271–9,834 places | 8/8 · 8/8 · 8/8 | 3,633× (915–9,470) | strong, 1,000–10,000× | strong |
| D | CPython stdlib | 239–2,486 places | 8/8 · 8/8 · 8/8 | 444× (247–2,893) | strong, 100–1,000× | strong |

Every prediction sealed before the draw held, the boundary included: the factor rises with fan-out (D < C < A).
On every cell of tiers A and B, all five meters (bits, tokens, time, energy, money) are ≥ 15,275×, at exact parity
(the receiver's materialised state equals the sender's byte for byte, and the read at the landing is equal on both arms).

## What each arm did (as sealed)
- **Exact landing (the centre):** `RENAME old new` + the identity H(base id | operator): 27–40 bytes; the receiver appends it to
  its held log and produces values only where a file is read.
- **Strongest baseline:** git 2.43's own C diff of the changed files (`git diff -U0`), stored by the receiver; bits = the best of
  lzma extreme, bz2, zlib over it; tokens = the diff as text / 4; energy = time × 65 W; money = kWh × 0.20 USD.

## Read with care (stated in the seal)
- Strongest baseline is the strongest method that **carries the change's values**. A tool that already sends this one operator (a
  codemod script, an LSP rename called by an agent) sends the same few bytes: against it the factor is about 1. The
  result measures sending the held cause instead of its values; its scope is changes produced by one operator, and the
  contribution is the general operator set held on any host.
- Values are produced at the landing (lazy); strongest baseline's lazy form (stored diff) is the one timed, its eager patching is
  slower. The held index (5.3–7.2 s per tree, once) and strongest baseline's held repository are each arm's WHITE, reported apart.
- Restart, disclosed: the first launch ran tiers A and C at once on one shared git working tree; both were stopped
  within seconds, before any cell finished, the tree was reset, and the tiers were run one after another (the
  environment only; no file changed). Machine: this workspace, 2 cores, tier B alongside.
- The seal's time is its GitHub push; the OpenTimestamps stamp is made on the owner's machine.
