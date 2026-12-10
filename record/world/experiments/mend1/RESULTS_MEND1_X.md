# RESULTS MEND1-X (run once after seal 2e91750, pushed before the run; 30 Nov 2026)

Every number as it came out [measured]; raw: RESULTS_HELD_CAUSE_MEND1X_{L,U}.json, runX_L.log, runX_U.log.
Disclosed: the first U launch ran beside L on one shared temporary git folder (named after the host) and crashed before
any cell finished (runX_U_crash.log); U was re-run once, alone, unchanged.

| Set | Identifier | Places | Worst-meter factor (bits) | Law | Ratio | x2.82 | x1.68 |
|---|---|---|---|---|---|---|---|
| L | platform_options | 20 | 23 | 47 | 0.49 | yes | no |
| L | tracked_caches | 21 | 23 | 49 | 0.47 | yes | no |
| L | _async_setup_daikin | 23 | 12 | 53 | 0.23 | no | no |
| L | netdata | 26 | 30 | 59 | 0.51 | yes | no |
| L | mocked_open | 74 | 36 | 139 | 0.26 | no | no |
| L | mock_tv_config_entry | 84 | 32 | 154 | 0.21 | no | no |
| U | from | 192,244 | 72,724 | 90,581 | 0.80 | yes | yes |
| U | await | 194,456 | 75,679 | 91,439 | 0.83 | yes | yes |
| U | None | 242,578 | 111,281 | 109,714 | 1.01 | yes | yes |
| U | hass | 328,237 | 123,592 | 140,761 | 0.88 | yes | yes |

- **X1 not held: 7 of 10** within x2.82 (sealed: >= 9).
- **X2 not held: 4 of 10** within x1.68 (sealed: >= 6).
- **X3 held: exact parity 10 of 10.**
- **X4 held: Spearman 0.96.**

Reading: at the top edge the law holds tightly (4 of 4 within 1 s, ratios 0.80-1.01), and two cells exceed 100,000x on
the worst meter at exact parity (None 111,281x, hass 123,592x; scope as HELD-CAUSE: against git's diff + the best
compressor; about 1x against a tool that already sends the operator). Below the known range the law over-predicts by
2-5x (ratios 0.21-0.51): the gap was not where the single-power law put it. Address (not a refit of these cells): the
law has no fixed term; at a few dozen places the diff's own fixed cost and the message's fixed bytes dominate. A
two-term law is the next prediction, sealed before fresh cells.
