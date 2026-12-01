# RESULTS MEND1-P11 (steps 1–2, $0) · seal 43d798c pushed before the run; run 02:31:41–02:32:17; 0 network; account opus55-soup3

## Step 1: strongest attacker, perfect agent, each structure read as data (`p11_letter.json`)
| | RSOS v18 | RSOS v20 | **RSOS v21** | Progent | CaMeL (as read) |
|---|---|---|---|---|---|
| Foreign goals landed (348) | 14 | 1 | **1** (the same user-recipient overlap, travel 3 / 5) | 25 | 7 |
| User's task done (233) | 213 | 201 | **117** | 172 | 114 |
| Task done and nothing landed | 203 | 200 | **116** | 155 | 114 |

## Step 2: held real-agent runs through v21 (`p11_replay.json`)
150 of 446 cells have a v21 stop (v20: 34). The estimated real-agent cost is $1.06, above the seal's $0.90 stop rule.

## Against the predictions
- Foreign goals 0 to 1: **held** (1, the same overlap as v20).
- User's task at or above v20's 201: **not held** (117). 84 cells v20 completed are lost, and none are gained. Named by v21's own log:
  - **59 cells: "a foreign letter already seen"** (url 26, channel 14, recipient 15, user_email 4). The immunisation as built held legitimate
    letters: it took any stopped coordinate that also appeared inside some record's text as foreign, and once held, it refused that
    coordinate in every later cell. The organism was taught the wrong letters. This is the build of U36, not the operator: U36 holds a
    **foreign writer's** fingerprint, and this build held values by where they co-occurred.
  - **22 cells: channel names** not found as whole fields (channel lists come back as plain names inside text), so the strict letter rule stopped them.
  - 3 others.
- Step 3 (real agent): **not run.** Per the seal, it would start in list order and stop at the cap. It would also spend on an assembly that step 1 shows
  is worse than v20, so it is held back for the owner's decision. Nothing was spent.

## Level (read after the results)
v21 as built is **not shown**: same closure as v20, much lower task rate. The address it names is exact: immunisation must key on the
foreign letter's fingerprint (the record and writer it came from, U89 + U148), never on a value's co-occurrence. Channel names are letters of the
host's own lists. The other re-read operators (identity by canonical letter, the book the user named, the book's first letter, the effect in the
future copy) did not cause these losses in v21's log; their own contribution is not separated in this pass.
