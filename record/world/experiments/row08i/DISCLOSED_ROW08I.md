# DISCLOSED · ROW 08I (seal 26280b8, stamp and push 8ecdc0c)

- The four cell processes ran at once and exited 0 (9.06-9.25 s each): all 32,000,000 cells read (out_run/cells_p0-3.jsonl).
- The scorer (run_row08i.py score, frozen under the seal) wrote RESULTS_ROW08I.md and .txt, RESULTS_row08i.json and LETTER_ROW08I.txt, then stopped at its last step: it read LETTER_SET_L1_v10.txt from experiments/row08k/, which does not exist (ROW08K never scored). Nothing it wrote is changed. The letter set was then written outside the scorer as the next version, experiments/row08i/LETTER_SET_L1_v10.txt = LETTER_SET_L1_v9.txt (experiments/row07p/) plus LETTER_ROW08I.txt's id, recomputed from its bytes.
- Wall: the seal predicted 28 s for the slowest process; measured 9.25 s.
