# RESULTS MEND1-A (run once after seal bc3e376, pushed before the run; 30 Nov 2026)

Every number as it came out [measured]; raw: RESULTS_HELD_CAUSE_MEND1_H{1,2,3}.json, run_H{1,2,3}.log.

| Host | Identifier | Places | Worst-meter factor (bits) | Law 4.01 x places^0.824 | Ratio | In x2.82 band |
|---|---|---|---|---|---|---|
| RH proof (911eecb) | leanprover | 231 | 159 | 355 | 0.45 | yes |
| | Weil | 262 | 505 | 394 | 1.28 | yes |
| | pulls | 268 | 225 | 402 | 0.56 | yes |
| | Mathlib | 281 | 417 | 418 | 1.00 | yes |
| formal-conjectures (04b019a) | self (drawn 4 times) | 329 | 224-225 | 476 | 0.47 | yes |
| LeanOpenProblems | path | 221 | 350 | 343 | 1.02 | yes |
| | Path | 241 | 300 | 368 | 0.82 | yes |
| | lean | 387 | 584 | 544 | 1.07 | yes |
| | None | 752 | 706 | 940 | 0.75 | yes |

- **P1 holds: 12 of 12 cells in the band** (9 of 9 distinct identifiers).
- **P2 holds: exact parity 12 of 12** (exact landing, strongest baseline and the read at the landing).
- **P3 holds: Spearman 0.255 > 0.**

Disclosed: formal-conjectures has only 8 identifiers with >= 200 places of length >= 4, so the seeded draw picked
`self` four times; those four cells are one identifier. The factors lean below the law on small hosts (median ratio
0.75). Scope as sealed: interpolation inside the law's known range; extrapolation and MEND1-B are later passes.
