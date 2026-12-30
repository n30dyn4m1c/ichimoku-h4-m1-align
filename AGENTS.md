# Project Instructions

MQL5 Expert Advisors (MetaTrader 5) for multi-timeframe Ichimoku trading, plus
Python research and ops tools. One build trades real money on the user's VPS.
A cloud session has no MetaEditor, no MT5 Strategy Tester and no test suite;
"Checks that can run here" below lists all that can be run.

## Hard rules

- **Never modify `ichimoku-h4-m1-vps-ea.mq5` unless the user explicitly says
  the VPS file should change** — even when a change is meant for "all EAs".
  It is the production build. Everything merged to `master` is what
  `utilities/deploy.sh` / `auto-deploy.sh` pull onto the VPS.
- Treat anything on the VPS as production: touch it only when asked, back up
  before replacing a file (dated `.bak-YYYYMMDD-<reason>` suffix), and never
  restart or stop `mt5.service` without the user asking.
- The repo is public: never put the Telegram token, chat id, the
  healthchecks.io URL or any other credential in an input default, a committed
  `.set` file or the docs.
- Review recommendation R1 (the supersede-invariant guard) was deliberately
  **not** implemented in the main builds — do not add it without being asked.
- Never change a main build's magic number unless the user decides it: a
  position open under the old number is orphaned on the live account.
- Files in `archives/` are frozen snapshots — never edit them.
- `PROMOTION.md` is a pending proposal (§74) the user has not approved;
  nothing in it has been done.

## The two main builds

- `ichimoku-h4-m1-vps-ea.mq5` — the live VPS build, magic `20260858`.
  **Since 2026-12-11 04:48 UTC the VPS runs
  `experiments/experimental-keylevel-stall-fix-vps-ea.mq5` (§88 plus the
  stall fix) with the live magic `20260858`** instead of its own (user
  instruction, notes §89–91). The repo file is still §88, stall included:
  do not redeploy it unasked. The §98 close alerts (2026-12-23: stop losses
  reported, dollar result on every close) are in that experiment file only,
  **not yet on the VPS** and not in the main builds.
- `ichimoku-h4-m1-mt5pc-ea.mq5` — its desktop twin, magic `20260860`.
  Editable, but kept in step with the VPS build (next section).

Both are the **M1-strict cloud-bias** bottom-up stack: on M1 the cloud twist
(Span A vs Span B) must agree at BOTH the current bar and the far end of the
future cloud; M5 and above only look at the future cloud. What has changed in
them, newest first (each pre-change pair is in `archives/` under that date):

- **2026-12-10 — §87 hardened build promoted to both main builds** (user
  instruction): promoted from `experiments/experimental-hardened-vps-ea.mq5`
  into both `ichimoku-h4-m1-vps-ea.mq5` (magic `20260858`) and
  `ichimoku-h4-m1-mt5pc-ea.mq5` (magic `20260860`). Brings every 2026-12-10
  execution/plumbing/§75 fix (close filling mode, order-first notifications +
  Telegram 2 s timeout / 3-failure backoff / BOM strip, `ValidPx()` guards,
  per-symbol M1 bar gate, XM session trade guard, R2 push+Telegram/Alert,
  retryable M1-since-entry R4 peak, short missing-SL & breached-disaster-SL
  fix, persistent §75 KL state, unified SL+TP modify, deduplicated handles,
  heartbeat file) plus §85 D1 trend on all tiers, §86 HTF loss filters (H4
  cloud gap + H4 stretch cap), aggressive `$100` multi-account `turbo-pyr`
  defaults, and strong `$1k–$15k` withdrawal milestone alerts (optional §74
  brakes / ratchet / profit floors remain off by default). Review R1 remains
  **off**. Compiled clean in local Wine MetaEditor64 (0 errors, 0 warnings);
  backtested in MT5 M1-OHLC (2025–2026); **live on the
  VPS since 2026-12-10 06:23 UTC** (VPS compile 0 errors, 0 warnings).
  Notes §87–88. Archive pair `-archived20261210`.
- **2026-12-09 — New York time on alerts, VPS build only** (user
  instruction): `PCTime()`, which stamps every Telegram message,
  notification and journal line, gives US Eastern time (EST/EDT, from
  `TimeGMT()` via `NewYorkTime()` / `NthSunday()`) instead of the VPS
  machine's clock. Notes §83. Archive:
  `ichimoku-h4-m1-vps-ea-archived20261209.mq5` (no desktop twin).
- **2026-12-08 — Telegram settings file fallback, VPS build only** (user
  instruction): when `InpTelegramToken` / `InpTelegramChatId` is empty,
  `LoadTelegramConfig()` reads it from `MQL5/Files/telegram.txt` on the VPS,
  and `OnInit()` logs `Telegram: ON/OFF`. Notes §79. Compiled on the VPS
  2026-12-08 and rolled back the same day; live since 2026-12-10 with §88.
  Archive: `ichimoku-h4-m1-vps-ea-archived20261208.mq5`.
- **2026-12-02 — Telegram copy of every alert, VPS build only** (the user
  asked that it not go into the desktop build): `InpTelegramToken` /
  `InpTelegramChatId`, `Telegram()` via `WebRequest`, off when empty. Archive:
  `ichimoku-h4-m1-vps-ea-archived20261202.mq5` (no desktop twin).
- **2026-12-01 — §75 HTF key-level TP** (key-level TP, late-candle hold,
  H4+D1 hold, re-entry lock, first-touch reversals), merged on the user's
  instruction from `experiments/experimental-htf-keylevel-tp-vps-ea.mq5`.
  Simulated only; not tester-run. Archive pair `-archived20261201`.
- **2026-09-23 — no M5 trades** (`InpM5Tier = false`, after the §47–48
  backtests); M15–H4 unchanged. Archive pair `-archived20260923`.
- **2026-08-23 — robustness pack** (review R2–R6: unknown-position guard,
  disaster stop, chandelier peak rebuild, per-symbol order filling + capped
  margin use, twin rule), promoted verbatim from
  `experiments/experimental-bottomup-stack-m1-strict-cloud-bias-robustness-vps-ea.mq5`.
  Archive pair `-archived20260823`.
- **2026-08-20 — M1-strict cloud bias** promoted from
  `experiments/experimental-bottomup-stack-m1-strict-cloud-bias-ea-most-profitable.mq5`
  (most profitable cloud-bias iteration, user report 2026-08-20). Replaced the
  bottom-up bias-stack builds (magics `20260850` / `20260852`), archive pair
  `-archived20260820`.

## Keeping the two builds in step

The desktop build is the VPS build plus desktop conveniences. When the
trading logic changes in one, it must change in the other — the only
intended differences are:

1. the magic number (`20260858` VPS / `20260860` desktop),
2. the desktop's `Alert()` popups (entries, exits, supersede-closes,
   key-level TP and hold notices, reversals, failed orders, the "will retry"
   warning),
3. the desktop's equity reminder: its inputs, globals and the
   `InitEquityAlert()` / `CheckEquityAlert()` pair with its once-per-H4-bar
   hook in `OnTick()`,
4. the VPS-only Telegram copy of alerts: the `InpTelegram*` inputs
   (`InpTelegramToken`, `InpTelegramChatId`, `InpTelegramTimeoutMs`,
   `InpTelegramBackoffMin`), `UrlEncode()` / `StripLeadingBOM()` /
   `LoadTelegramConfig()` / `Telegram()`, the `Telegram(...)` calls and the
   "EA started" message in `OnInit()`, its `tgToken` / `tgChat` /
   `tgConsecFails` / `tgBackoffUntil` globals and the `TG_FILE` define.
5. the clock on the message timestamps: the VPS build's `PCTime()` gives
   New York time (`NewYorkTime()` / `NthSunday()`, 2026-12-09); the
   desktop build's gives the PC's local time.

`diff` the two files after any change and confirm nothing else has drifted.
A new alert message in one build needs its counterpart in the other
(`Alert()` on the desktop, `Telegram()` on the VPS).

## The VPS host

The live terminal runs under Wine as `mt5.service` on the user's VPS. The
README section "The VPS host" documents the layout, the service launcher
`tools/mt5-run.sh` (the fix for the MetaTrader auto-update restart loops,
which replaced the 2026-09-23 `KillMode=process` drop-in), the health check
`tools/mt5-check.sh`, and the deploy method in use since 2026-12-02: back up,
`scp`, compile on the VPS with `MetaEditor64.exe /compile`, then re-attach the
EA. A compile does not reload a running EA.

## Top-down vs bottom-up

The repo holds two different models; do not conflate them in code or docs:

- **Top-down alignment** (the archived builds and most files in
  `experiments/`): every timeframe from the anchor down to M1 must agree
  before one trade opens.
- **Bottom-up bias stack** (the current main builds): the chain is grown
  upward from M1, each tier trades its own chain, and direction is granted by
  a bias timeframe (H4 primary, H1 stand-in) instead of by top-down agreement.

## Documentation

Three files carry the docs, and they must stay in step with the code:

- `README.md` — the two main builds, their inputs, and an index table of
  every file in `experiments/` and `archives/`.
- `experiments/EXPERIMENTAL-NOTES.md` — one numbered section per
  experiment. The README's `§` column points at these numbers, so a new
  section is added at the end (never renumbered) and the README table is
  updated in the same change.
- `ICHIMOKU-THEORIES.md` — the time/wave/price theory the filters draw on.

A new EA is not finished until it has a row in the README table and a
section in the notes. `README.md` (~1,400 lines) and the notes (~9,000) are
long: grep for the section you need.

## Magic numbers

**Give any new build a number nothing else uses** — check with:

```bash
grep -hoE '^(int|input +int|const +int) +MAGIC[A-Z_0-9]* *= *[0-9]+' \
  *.mq5 experiments/*.mq5 | grep -oE '[0-9]+$' | sort | uniq -c | sort -rn
```

The highest in use is `20260903` (§92, as of 2026-12-11); re-run the command
rather than trusting this line. Known shared numbers, flagged ⚠️ in the
README: `20260848`, `20260850`, `20260851`, `20260854` (sibling experiments),
and `20260858`, which three cloud-bias experiments share with the live VPS
build — never run those alongside it on the same account.

## Checks that can run here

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

- The VPS build passes `mq5check.py`. The desktop build always fails with
  stub errors for desktop-only APIs (`ENUM_DAY_OF_WEEK`, `AccountInfoInteger`,
  `ACCOUNT_LOGIN`); those are expected, anything else is real. An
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
the top of each file, newest first; record it in "The two main builds" above,
the README (callout at the top, inputs, "Archived Builds" table) and a new
notes section; then `mq5check.py` and `diff` both files.

## Conventions and gotchas

- Every EA ends with the line `//Fear God and Live`. Keep it.
- Inputs live in `input group "…"` blocks with `Inp*` names; a switch that
  restores earlier behaviour is documented that way ("set `InpX = false` for
  the previous logic").
- Commit subjects follow `<what changed> (§NN)` or `§NN: <change>`.
- Tier state is rebuilt from the position comment (`Exp Buy M15`, …). MT5
  empties the comment on a partial close, so a build that partially closes
  must also match on the position identifier (see §47).
- Chikou is read from `close[1]` price data, not the Ichimoku buffer (an
  offset bug; see the comments in `CheckAlign()`). Don't change it back.
- `OnTick()` does nothing until a new M1 bar has closed; changes must respect
  that once-a-minute, per-symbol gating.
- HistData timestamps are New York local time with US daylight saving, not a
  fixed UTC−5; `vpssim.py` converts them.

## Decisions

- [docs/DECISIONS.md](docs/DECISIONS.md): what Neo has decided. Read it before starting, and add an entry when Neo makes a decision.
