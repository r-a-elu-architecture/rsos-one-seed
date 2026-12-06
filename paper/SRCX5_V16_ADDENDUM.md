# SRC-X.5 v1.6 addendum: seal anchors on Bitcoin, the launch records, and what a seal anchor proves

**R. A. Elu** (ORCID 0009-0000-1456-2467) · Protocol note, version 1.0 · 5 December 2026 · DOI: [10.5281/zenodo.24861375](https://doi.org/10.5281/zenodo.24861375) ·
Text: CC BY 4.0; code: Apache 2.0

Addendum to *SRC-X.5: an open record of sealed claims, verified at the source* (doi:10.5281/zenodo.24555259). Reference
implementation: [srcx5](https://github.com/r-a-elu-architecture/srcx5) v1.6.0.

## Abstract
Version 1.6 of SRC-X.5 stamps every log head on Bitcoin through OpenTimestamps. It also lets a record carry its seal
file's own timestamp proof (`seal.anchor`), checkable offline and against a public block explorer. We applied v1.6 to
the sealed runs behind the RSOS launch results: 44 records, one per sealed run, for 23 claims. 21 records carry a seal
anchor, and 14 pass offline verification today (13 of them admitted to the public log on 5 Dec 2026; the fourteenth, a scope correction, waits for its parent's record); the other 30 lack only the run's start time, which those runs did not
record. Measuring the anchors against the runs shows what a seal anchor proves and what it does not: the Bitcoin
confirmation came after the run, so the anchor bounds when the seal existed, not that it existed on Bitcoin before the
run. We state that limit and propose a rule that closes it.

## 1. What v1.6 adds
1. **Every head is stamped.**
   - After each admission, the log head is stamped through OpenTimestamps (node: `SRCX5_ANCHOR_DIR`; command line: `admit --anchors`; watcher: `srcx5_anchor.py watch`).
   - A failed stamp never blocks an admission.
   - A stamp reads as confirmed only when its proof holds a Bitcoin block-header attestation.
2. **Seal anchors.** `seal.anchor = {network: bitcoin, method: opentimestamps, proof, block_heights}`.
   - **Admission checks it offline:**
     - the proof parses;
     - `seal.seal_file` is among the fingerprinted files;
     - the proof covers that file's SHA-256;
     - `block_heights` equals the proof's Bitcoin attestations.
   - **Online, `srcx5_anchor.py verify-record`:**
     - compares each attested block's merkle root with a public explorer;
     - requires the earliest attested block to be older than `run.started_at`.

## 2. The launch records
- **Built read-only from the git objects.** Every fingerprint is the file's bytes at its own commit, never a working copy.
- **One record per sealed run** (claims with several runs get several records).
- **The anchor is attached only where the proof matches the seal's bytes.** An OpenTimestamps proof found in the repository must have the seal file's exact SHA-256 as its digest and carry a Bitcoin attestation.
- **Finalised by the reference implementation.** Two builds produce identical record ids.

| | Records |
|---|---|
| Sealed runs (records) | 44, for 23 claims (RSOS-W 12, RSOS-Q 10, RSOS-Q/M-001), 2 scope corrections included |
| With `seal.anchor` | 21 (all from the RSOS-W register; the RSOS-Q seals carry no OpenTimestamps proof) |
| Pass `srcx5 verify` offline | 14: every record behind the agent decision layer's results (A1), and the time-series run (RSOS-W/C-009, its start derived from the run's recorded wall time) |
| Need `run.started_at` | 30: the run recorded no start time, no wall time and no timestamp in its outputs; the field is not estimated |

How the start time was taken is written in each record (`run.started_at_meaning`):
- **Recorded by the run:** a start line or a wave-0 timestamp the run wrote itself.
- **Derived:** the outputs commit time minus the run's own recorded wall time. That is an upper bound: the run started no later than this.

## 3. What a seal anchor proves: measured
Example: the four sealed runs behind the reachability law (RSOS-W/C-005, runs H5, H7, H8, H9).
- **Sealed:** each seal was committed before its run (15:38, 16:40, 16:54 and 17:14 UTC on 30 Nov 2026).
- **Run:** the outputs were committed at 15:48, 16:47, 16:59 and 17:18.
- **Anchored:** all four seals are confirmed in block 978216, timestamp 2026-11-30T17:26:02Z (mempool.space).

So the anchor proves that each seal existed by 17:26 the same day. It does **not** prove the seal was on Bitcoin before
the run: that ordering rests on the commits. `verify-record` reports "the earliest attested block is not before
run.started_at" for these records, which is correct. This is the usual case. A seal submitted to the OpenTimestamps
calendars is aggregated and lands in a Bitcoin block typically minutes to hours later, while a run usually starts within
minutes of its seal.

## 4. Proposal for v1.7 (design; not implemented)
1. **Anchor, then run.** A runner that wants the Bitcoin ordering waits until the seal's proof holds a Bitcoin attestation (typically 1–3 hours) before starting. The record then carries `seal.anchor` with a block older than `run.started_at`, and `verify-record` passes on both checks.
2. **The runner records its own start.** `run.started_at` is written by the runner at start, with `run.started_at_meaning: "recorded"`, and its hash is stamped as a second anchor (`run.anchor`).
3. **Say what is proven.** A record without either keeps its anchor as an existence bound, and the viewer shows "sealed before the run: by commit; on Bitcoin by block N".

## 5. Reproduce
```
python3 experiments/launch/srcx5_records/build_records_04dec.py /path/to/srcx5   # rebuild the 44 records
python3 srcx5.py verify records/launch/*.json                                     # offline, standard library only
python3 srcx5_anchor.py verify-record records/launch/RSOS-W_C-005_run1.json       # online, block explorer
```

## Acknowledgements
Analysis and writing assisted by Claude (Anthropic).
