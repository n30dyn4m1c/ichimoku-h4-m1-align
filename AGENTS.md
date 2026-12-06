# Project Instructions

## VPS EA files — do NOT modify

The VPS EA files are deployed and running live on a VPS. They are the
production versions and must never be changed without explicit, specific
instruction from the user.

VPS files (by name pattern):

- `ichimoku-h4-m1-vps-ea.mq5` — the single VPS build. Since 2026-08-20 it
  carries the **M1-strict cloud bias** (magic `20260858`), promoted from
  `experiments/experimental-bottomup-stack-m1-strict-cloud-bias-ea-most-
  profitable.mq5` — the most profitable iteration of the cloud-bias
  experiment (user report 2026-08-20). Rule: on M1 the cloud twist
  (Span A vs Span B) must agree at BOTH the current bar and the far end
  of the future cloud; M5 and above only look at the future cloud. It
  replaced the bottom-up bias-stack build (magic `20260850`), archived as
  `archives/ichimoku-h4-m1-vps-ea-archived20260820.mq5`.

Since 2026-08-23 both builds also carry the **robustness pack** (review
recommendations R2–R6: unknown-position guard, disaster stop, chandelier
peak rebuild, per-symbol order filling + capped margin use, and the twin
rule). It was promoted verbatim from
`experiments/experimental-bottomup-stack-m1-strict-cloud-bias-robustness-vps-ea.mq5`;
the pre-pack builds are archived as the `-archived20260823` pair.
Recommendation R1 (the supersede-invariant guard) was deliberately **not**
implemented — do not add it back without being asked.

Since 2026-09-23 both builds **no longer open M5 trades** (`InpM5Tier =
false`, user instruction after the §47–48 backtests); M15–H4 are unchanged.
The pre-change builds are archived as the `-archived20260923` pair.

Since 2026-12-01 both builds also carry the **§75 HTF key-level TP**
(key-level TP, late-candle hold, H4+D1 hold, re-entry lock, first-touch
reversals), merged on the user's instruction from
`experiments/experimental-htf-keylevel-tp-vps-ea.mq5`; not compiled or
tester-run. The pre-merge builds are archived as the `-archived20261201` pair.

Since 2026-12-02 the **VPS build only** posts a Telegram copy of every alert
(`InpTelegramToken` / `InpTelegramChatId`, `Telegram()` via `WebRequest`; off
when empty), on the user's explicit instruction that it should not go into
the desktop build. Pre-change file: `archives/ichimoku-h4-m1-vps-ea-archived20261202.mq5`.

Unless the user explicitly states that a VPS file should be updated, leave
them untouched — even when a change applies to all other EAs.

## The VPS host

The live terminal runs under Wine as `mt5.service` on the user's VPS; the
README section "The VPS host" documents the layout, the deploy method and
the MetaTrader auto-update restart loop (fixed with `KillMode=process` on
2026-09-23). Treat anything on the VPS as production: back up before
replacing a file, and never restart or stop the service without the user
asking. The repo is public: never put the Telegram token, chat id, the
healthchecks.io URL or any other credential in an input default, a committed
`.set` file or the docs. Everything merged to `master` is what
`utilities/deploy.sh` / `auto-deploy.sh` pull onto the VPS.

Files in `archives/` are frozen snapshots — never edit them. `PROMOTION.md`
is a pending proposal (§74) that the user has not approved; nothing in it has
been done.

## MT5 desktop EA file — editable

- `ichimoku-h4-m1-mt5pc-ea.mq5` — the single desktop build, the same
  M1-strict cloud-bias logic as the VPS file but with `Alert()` popups on
  every entry/exit and the weekly equity reminder restored (magic
  `20260860`). It replaced the earlier bottom-up bias-stack desktop build
  (magic `20260852`), archived as
  `archives/ichimoku-h4-m1-mt5pc-ea-archived20260820.mq5`.

## Keeping the two builds in step

The desktop build is the VPS build plus desktop conveniences. When the
trading logic changes in one, it must change in the other — the only
intended differences are:

1. the magic number (`20260858` VPS / `20260860` desktop),
2. the `Alert()` calls on entries, exits, supersede-closes and failed
   orders,
3. the equity-reminder inputs, globals and the `InitEquityAlert()` /
   `CheckEquityAlert()` pair with its once-per-H4-bar hook in `OnTick()`,
4. the VPS-only Telegram copy of alerts: the two `InpTelegram*` inputs,
   `UrlEncode()` / `Telegram()`, the `Telegram(...)` calls and the
   "EA started" message in `OnInit()` (user choice, 2026-12-02).

`diff` the two files after any change and confirm nothing else has drifted.
A new alert message in one build needs its counterpart in the other
(`Alert()` on the desktop, `Telegram()` on the VPS).

## Top-down vs bottom-up

The repo now holds two different models, and they should not be conflated
in code or docs:

- **Top-down alignment** (the archived builds and most files in
  `experiments/`): every timeframe from the anchor down to M1 must agree
  before one trade opens.
- **Bottom-up bias stack** (the current VPS and desktop builds): the chain
  is grown upward from M1, each tier trades its own chain, and direction is
  granted by a bias timeframe (H4 primary, H1 stand-in) instead of by
  top-down agreement.

## Documentation

Three files carry the docs, and they must stay in step with the code:

- `README.md` — the two main builds, their inputs, and an index table of
  every file in `experiments/` and `archives/`.
- `experiments/EXPERIMENTAL-NOTES.md` — one numbered section per
  experiment. The README's `§` column points at these numbers, so a new
  section must be added at the end (never renumbered) and the README table
  updated in the same change.
- `ICHIMOKU-THEORIES.md` — the time/wave/price theory the filters draw on.

A new EA is not finished until it has a row in the README table and a
section in the notes.

## Magic numbers

Several experiments share a magic number with a sibling (`20260848`,
`20260850`, `20260851`, `20260854`); the README flags them. **Give any new
build a number nothing else uses** — check with:

```bash
grep -hoE '^(int|input +int|const +int) +MAGIC[A-Z_0-9]* *= *[0-9]+' \
  *.mq5 experiments/*.mq5 | grep -oE '[0-9]+$' | sort | uniq -c | sort -rn
```

The highest number in use is `20260895` (the HTF key-level TP experiment, §75). This line goes stale every time an
experiment is added — re-run the command above rather than trusting it.

## Checks that can run here

There is no MetaEditor, no MT5 Strategy Tester and no test suite in a cloud
session. These are the only checks:

```bash
# Parse and type-check an EA with g++ against an MQL5 stub (NOT a compile)
python3 utilities/mq5-check/mq5check.py ichimoku-h4-m1-mt5pc-ea.mq5 experiments/<file>.mq5

# VPS EA simulator (numpy, pandas, numba, requests; market data is not committed)
pip install -r utilities/vps-sim/requirements.txt
python3 utilities/vps-sim/download.py          # HistData M1 into utilities/vps-sim/data/
python3 utilities/vps-sim/vpssim.py calibrate  # against the three MT5 reference years
python3 utilities/vps-sim/vpssim.py roll --start-eq 100
python3 utilities/vps-sim/vpssim.py --help
```

- `mq5check.py` always fails on the desktop build with stub errors for
  desktop-only APIs (`ENUM_DAY_OF_WEEK`, `AccountInfoInteger`,
  `ACCOUNT_LOGIN`). Those are expected; anything else is real. An
  "undeclared" real MQL5 function means `mql5_stub.h` needs it added. Its
  line numbers are the `.mq5` line plus one.
- HistData downloads have been blocked from the sandbox before. If they fail,
  say the simulation was not run.
- **Say exactly what was verified** — in the notes, the README and the reply:
  passed `mq5check.py`, simulated, compiled in MetaEditor, or run in the MT5
  tester. The user compiles and backtests; never claim either was done.
  Simulator numbers are screening only (no swaps, slippage, varying spread or
  intra-minute order); MT5 real-tick tests are the reference.

## Workflows

**New experiment:** copy the parent (usually the VPS build) to
`experiments/experimental-<name>-ea.mq5` (`-vps-ea` when forked from the VPS
build) and leave the parent alone. Give it an unused magic, put each new
behaviour behind an `input`, and add a header box at the top naming the
parent, the change and the `§` number. Then append the notes section, add the
README row, and run `mq5check.py`.

**Promotion into the main builds (only on the user's instruction):** copy the
current root file(s) to `archives/<name>-archivedYYYYMMDD.mq5` first; apply
the change to both builds (keeping the live magics); add a dated header box at
the top of each file, newest first; record it in this file's history above,
the README (callout at the top, inputs, "Archived Builds" table) and a new
notes section; then `mq5check.py` and `diff` both files.

## Conventions and gotchas

- Every EA ends with the line `//Fear God and Live`. Keep it.
- Inputs live in `input group "…"` blocks with `Inp*` names; a switch that
  restores earlier behaviour is documented that way ("set `InpX = false` for
  the previous logic").
- Commit subjects follow `<what changed> (§NN)` or `§NN: <change>`.
- Never change a main build's magic number without the user deciding it: a
  position open under the old number is orphaned on the live account.
- Tier state is rebuilt from the position comment (`Exp Buy M15`, …). MT5
  empties the comment on a partial close, so a build that partially closes
  must also match on the position identifier (see §47).
- Chikou is read from `close[1]` price data, not the Ichimoku buffer (an
  offset bug; see the comments in `CheckAlign()`). Don't change it back.
- `OnTick()` does nothing until a new M1 bar has closed; changes must respect
  that once-a-minute, per-symbol gating.
- HistData timestamps are New York local time with US daylight saving, not a
  fixed UTC−5; `vpssim.py` converts them.
- `README.md` (~1,400 lines) and the notes (~9,000) are long: grep for the
  section you need.
