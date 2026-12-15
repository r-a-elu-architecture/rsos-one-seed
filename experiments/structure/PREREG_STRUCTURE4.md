# PREREG STRUCTURE4 (24 Nov 2026 ~11:43, UTC+02:00). Held structure, development quick test, no colour. Pushed before the run.
Owner OK 11:41 ("start") to IDENT_STRUCTURE4.md: LE gains the host branch (unit tendency x host level read from replay 2
before each window, +1 smoothing, capped at 1). Disclosed: LE's prediction gains a branch after LE missed twice today;
its comparison, windows and tolerance are unchanged; the seal tests it on fresh seeds.
Check: LE_relations = every (shade, channel) row with enough events (share >= 0.01 in both replays) within tolerance at
windows 2, 4, 8; shades 4, 10; 60-tick replays; seed 6670. All other checks carried from STRUCTURE3.
TABLE_FILLED = all 16 checks pass. Failure -> reported as it is, step 1, no variations.
