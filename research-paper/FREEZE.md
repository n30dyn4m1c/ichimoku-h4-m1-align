# FREEZE.md — The systems the paper studies (R1)

**Recorded:** 2026-12-08, against `master` at `eb68f53` (2026-12-08T17:30:19+10:00).
**Plan reference:** `PAPER-PLAN.md` §1 ("Which system to write about") and run R1 in §3.2.

Two versions of the live VPS EA are frozen. The first paper studies S1 only (scope narrowed to one concept on 2026-12-08); S2 stays frozen for the key-level paper in `FUTURE-PAPERS.md` B. From this date on, the files below are never edited. The live EA may keep changing; the paper does not follow it. Any result in the paper names S1 or S2 and must come from exactly these bytes.

## 1. The frozen systems

| ID | What it is | Frozen source file | Magic | Live dates |
|---|---|---|---|---|
| **S1** (core) | Live logic as of 2026-09-23: M1-strict cloud-bias bottom-up stack, robustness pack (R2–R6), M5 tier off, no key-level TP | `archives/ichimoku-h4-m1-vps-ea-archived20261201.mq5` | 20260858 | VPS 2026-09-23 → 2026-12-02 |
| **S2** (extension) | S1 plus the §75 key-level TP, late-candle hold, H4+D1 hold, re-entry lock and first-touch reversal, plus the Telegram copy of alerts (no trading effect) | `archives/ichimoku-h4-m1-vps-ea-archived20261208.mq5` | 20260858 | VPS 2026-12-02 → (still live on 2026-12-08) |

Why these files:
- S1's file is the VPS build archived just before the §75 merge, so it is the last build without the key-level exit. It is the logic behind the MT5 real-tick results in notes §48 and §50.
- S2's file is the exact source compiled and running on the VPS on 2026-12-08: the 2026-12-08 Telegram file-fallback build was rolled back before any restart (AGENTS.md), so the VPS still runs this one.
- The current root file `ichimoku-h4-m1-vps-ea.mq5` has S2's trading logic plus the Telegram settings-file fallback. Its diff from S2's file touches only Telegram code (checked 2026-12-08 with `diff`). It is **not** a frozen version: if it is deployed, the forward-test log records the date, and the trades still count as S2 only if a fresh `diff` confirms the trading logic is unchanged.
- The input sets differ only by addition: S2 has the 23 inputs of the "HTF Key-Level TP", "Reversal at a key level" and "Telegram" groups that S1 lacks. Every input S1 has, S2 has with the same default (checked with `diff` of the `input` lines).

## 2. Fingerprints

SHA-256 of the file bytes as committed (UTF-8, LF line endings), and the git blob id. MetaEditor or a Windows checkout can change line endings, so compare the git blob id (`git hash-object <file>`) inside a git checkout, or SHA-256 of an LF-normalised copy elsewhere.

| File | Lines | SHA-256 | git blob |
|---|---|---|---|
| S1 `archives/ichimoku-h4-m1-vps-ea-archived20261201.mq5` | 1281 | `dd3df97ff92e7386143348a1b72ba11deb4ecfce498d12e31ec18b2610d899cb` | `f4391fbeb751cfe33e25bb5084e687d922839567` |
| S2 `archives/ichimoku-h4-m1-vps-ea-archived20261208.mq5` | 2077 | `d99be500fae17fc7ce19ecf4d27218d3bb0b8e8b2eb47acd391d1c4c44986165` | `fd49a4778f6cc86b1087dc9c158ccedbdccb96f6` |
| S1 desktop twin `archives/ichimoku-h4-m1-mt5pc-ea-archived20261201.mq5` (reference only) | 1356 | `40198129166bba3ef329b92f63e168a2660ca8614231b0e217df0029a484bc4d` | `0bd14a57043bae6449bbff3f84c28d60ebb2db4e` |
| Not frozen, for comparison: root `ichimoku-h4-m1-vps-ea.mq5` | 2139 | `4ddd11515726eb2e8ab23ac40f89766a1a39b485b2ca414d2b2d981aab101cb5` | `9132341ad7c5fad19dd21038f9c7423e1aaf88ef` |

The simulator used for every **[SIM]** number from this date is frozen at the same commit:

| File | Lines | SHA-256 | git blob |
|---|---|---|---|
| `utilities/vps-sim/vpssim.py` | 1113 | `44f246adb945dc9251175193b56ba9f83e5dd753de4a80ea6288b9972aa5c213` | `2387e3e3a451a71eaef0da360b1418b0ea013bb2` |
| `utilities/vps-sim/keylevel_study.py` | 229 | `d0ebaf0766c4bc38c820712e73d24c8d79a0a0b4eaa9ed0be8cf170426271245` | `6d75625a8dc1b4cecef497e74ac92c4b3fd18559` |
| `utilities/vps-sim/validate.py` | 286 | `3c8529c65ee5abc6258543ee74010f12e7b530ec3e128f0c98b6893e8e87cefd` | `13464d4c9df3e37da8a4f5ad67db7509f666f8f0` |
| `utilities/vps-sim/download.py` | 97 | `10a216620c3cbe3ec6d49636e2c582aae740cc5f1aef8601523124c8f5cf2fb3` | `704fc01c637a6879e6f3a88ce8f23e0222334d0d` |
| `utilities/vps-sim/requirements.txt` | 4 | `9e80f477c7544096e1e1f7383ad3543565cdfaf41b8825fb34efca79d5191fbf` | `25553ae86c10eb8a84115a6deb9a9f0b063a8a68` |

New simulator work for the paper (baselines, cost grid, statistics: R3–R6) goes in new files. If `vpssim.py` itself must change (for example a swap model, R5), the paper names the new hash next to every number produced with it, and the calibration against MT5 (`vpssim.py calibrate`, notes §69) is re-run and reported for the new version.

## 3. Verification done on 2026-12-08

- Both frozen files pass `utilities/mq5-check/mq5check.py` (g++ against an MQL5 stub; a parse and type check, not a MetaEditor compile).
- S2's file differs from the 2026-12-02 pre-Telegram archive (`-archived20261202`) only in Telegram code (`diff`, every non-Telegram changed line is header text or the `UrlEncode` body).
- Not done here: a MetaEditor compile or MT5 tester run of either file. The S2 source was compiled on the VPS on 2026-12-02 (notes §77). S2 has never run in the MT5 Strategy Tester.

## 4. Git tags (to create after this change merges)

Tags make the freeze easy to cite and to check out. They should point at the merge commit on `master` that contains this file:

```bash
git tag -a paper-freeze-2026-12-08 -m "Paper freeze: S1 = archives/ichimoku-h4-m1-vps-ea-archived20261201.mq5, S2 = archives/ichimoku-h4-m1-vps-ea-archived20261208.mq5; hashes in research-paper/FREEZE.md"
git push origin paper-freeze-2026-12-08
```

A tag is not created in the cloud session that wrote this file: it pushes only to its working branch. The author creates it, or asks a session to.

## 5. Rules for the rest of the study

1. Never edit the two frozen files (they are in `archives/`, which is frozen anyway).
2. Any run that claims to be S1 or S2 records the file's hash, the input set (`.set` file or a list of every non-default input) and, for MT5 runs, the tester settings (model, spread, deposit, leverage, dates).
3. Any change to the live VPS build is logged with its date in the forward-test deviation log (`FORWARD-TEST-PROTOCOL.md` §8), with a `diff` of its trading logic against S2.
4. A variant of S1 or S2 (an ablation, a baseline) is a new file with its own hash, never an edit of the frozen ones.

## 6. Simulator changes after the freeze

| Date | `vpssim.py` sha256 | git blob | Change | Check |
|---|---|---|---|---|
| 2026-12-09 | `059b7140dcfb906258b4dbb785726067de1b513fde483c3da28f536da166fb9d` | `59ed261ab73091c8c3bef4ce949b678183fe1c10` | Notes §80–§82 switches (made before this date), plus the paper switches `td_top`, `no_h1s`, `no_d1` and `cloud_mode` (§84), all off by default | Same 26,604 trades as the frozen file, 2010–2026, fixed lot (`utilities/paper/runs.py --regress`); `RESULTS.md` |
| 2026-12-09 | `e9b863a8c9501608864578213270209e6e51b4d0ed96a575810255798a3e0441` | `f5ccb48992ce6e9737b2924682c8ebe98d3c5a24` | Switch `d1_all` (trend-only scope, RESULTS.md), off by default | Same 26,604 trades as the frozen file, re-run |

## 7. S1T, the gold-trend system (frozen 2026-12-10)

The author scoped the paper to trending gold markets (2026-12-09). S1T is that scope's EA. It is S1 plus `InpD1TrendAllTiers` (default true): every tier needs D1 aligned with the trade. The simulator equivalent is `d1_all`. It is a new file in `experiments/`, so the live VPS build is unchanged. From this date on the file is never edited; a change makes a new file with a new hash.

| ID | File | Lines | SHA-256 | git blob | Magic |
|---|---|---|---|---|---|
| **S1T** | `experiments/experimental-gold-trend-d1-all-tiers-vps-ea.mq5` | 1304 | `bc91e3a96549434a609aa353ad16ebdf9ff094f2b9f0fc8c189aa21d77585b0a` | `2dd17f251dadd4ece860197186d425a6ec765580` | 20260899 |

The changes from the S1 file are the header box, one input, one entry-gate line (`if(InpD1TrendAllTiers && DailyAlign(s) != st) continue;`, after the H4-tier D1 filter) and the magic number (`diff`, checked 2026-12-10). With `InpD1TrendAllTiers = false` the trading logic is S1's. Verified: passes `mq5check.py`. Not compiled in MetaEditor, not run in MT5. The trend scope was chosen after the 2010–2023 holdout had been examined, so the forward test (`FORWARD-TEST-PROTOCOL.md`, arm F1T, primary hypothesis H1T) is its clean test.
