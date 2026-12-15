# SEAL MEND1-FAR: two more points beyond the known range (30 Nov 2026, (UTC+02:00) Helsinki, Kyiv, Riga, Sofia, Tallinn, Vilnius)

Written and pushed before the cells are run. Law unchanged (SEAL_MEND1): factor = 4.01 x places^0.824, s = 0.518,
known maximum 385,183 places. Nothing refitted after MEND1-A, -X or -UP.

Host: one forest of three trees written by others: transformers 539b6c4, django c896b3e, home-assistant/core 736b7a7.
Disclosed: each tree was used alone tonight (MEND1-X, MEND1-UP); this forest and these two cells were never measured.
Counted before the seal (no factor measured): `self` 662,499 places (1.72x beyond the known maximum), `None` 386,148.

Procedure: fanout_lazy_max.py (67e60bb3ed5d889f), one cell each, run one after the other: `self` (minimum 600,000),
`None` (minimum 385,184, maximum 400,000).

| Id | Cell | Predicted worst-meter factor | Holds if |
|---|---|---|---|
| F1 | self | 251074 x | within x1.68 (1 s): 149449-421804 x |
| F2 | None | 160927 x | within x1.68 (1 s): 95790-270357 x |
| F3 | both | exact parity on both arms and at the read | yes |
