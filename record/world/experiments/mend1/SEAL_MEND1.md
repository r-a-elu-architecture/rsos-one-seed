# SEAL MEND1-A: the cost law predicts hosts it has never touched (30 Nov 2026, (UTC+02:00) Helsinki, Kyiv, Riga, Sofia, Tallinn, Vilnius)

Written and pushed before any cell on these hosts is run. The seal's time is its GitHub push; OTS on the owner's machine.

## The law (from known hosts only)
Fitted on the 32 sealed HELD-CAUSE cells (seal 0b07bf7, results in experiments/held_change/fresh_A-D.log; CPython
stdlib and site-packages, written by others): worst-meter factor = 4.01 x places^0.824 (log-log fit: a = 1.3899,
b = 0.8242, residual s = 0.518). No cell of the hosts below was run before this seal.

## Hosts (written by others, never used in any RSOS test)
- /home/claude/rh 911eecbf3d94d59345d2fbe809df5cd652c37239
- /home/claude/fc 04b019a1a11dc6009ab6700eb41f5834be40fc3c
- /home/claude/epoch-research/leanopenproblems 6d71225ff2a3793a48d85b46c8c329d6046c473d

## Procedure (unchanged code)
fanout_lazy.py (sha256 prefix da4d933807b640f2, copied unchanged from experiments/held_change): per host 4 cells, minimum 200 places,
seed base = int(first 8 hex digits of this seal's commit, 16). Arms as in HELD-CAUSE: exact landing = RENAME operator + identity;
strongest baseline = git diff -U0, best of lzma extreme, bz2, zlib.

## Predictions
| Id | Prediction | Holds if |
|---|---|---|
| P1 | each cell's worst-meter factor lies within x2.82 (2 s) of 4.01 x places^0.824 | >= 11 of 12 cells (partly: 9-10; else miss) |
| P2 | exact parity on both arms | 12 of 12 |
| P3 | the factor rises with places | Spearman rank correlation > 0 over the 12 cells |

## Scope, stated before the run
The places on these hosts (about 200-2,700) lie inside the law's known range (239-385,183): this is prediction on new
hosts by interpolation of the law. Extrapolation beyond the known range, and MEND1-B (Law 2 and the error-events law on
third-party models through OpenRouter, against the field's strongest), are later passes with their own seals.
Every result is reported exactly as it comes out, misses included.
