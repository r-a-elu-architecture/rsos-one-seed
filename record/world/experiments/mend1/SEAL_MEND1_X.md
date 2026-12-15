# SEAL MEND1-X: the cost law predicts outside its known range, on a host never touched (30 Nov 2026, (UTC+02:00) Helsinki, Kyiv, Riga, Sofia, Tallinn, Vilnius)

Written and pushed before any cell on this host is run. The seal's time is its GitHub push; OTS on the owner's machine.

## The law (unchanged from SEAL_MEND1, from the 32 HELD-CAUSE cells only)
worst-meter factor = 4.01 x places^0.824 (a = 1.3899, b = 0.8242, residual s = 0.518). Known range: 239-385,183 places.
MEND1-A (12/12) is not used to refit.

## Host (written by others, never used in any RSOS test)
home-assistant/core, commit 736b7a7ca72b8c63de1077e5f10a26705ddec304 (21,116 files of the script's types).
Read before the seal, without measuring any factor: largest identifier `hass`, 328,238 places, so nothing lies above
the known maximum; 20,949 identifiers have 20-100 places (below the known minimum of 239).

## Procedure
fanout_lazy_max.py (sha256 prefix 67e60bb3ed5d889f) = fanout_lazy.py with one added option, a maximum number of places
(diff in this commit; arms, meters and parity unchanged). Seed base = int(first 8 hex digits of this seal's commit, 16).
- **L (the gap below the known range):** 6 cells, 20-100 places (2.4 to 12 times below the smallest known point).
- **U (the top edge):** 4 cells, at least 150,000 places.

## Predictions
| Id | Prediction | Holds if |
|---|---|---|
| X1 | each cell's worst-meter factor lies within x2.82 (2 s) of 4.01 x places^0.824 | >= 9 of 10 cells |
| X2 | narrower: within x1.68 (1 s) | >= 6 of 10 cells |
| X3 | exact parity on both arms | 10 of 10 |
| X4 | the factor rises with places | Spearman > 0 over the 10 cells |

X1 and X2 on the L cells are the extrapolation: a gap the law has never seen. Every result is reported as it comes out.
