# CLAUDE.md

MQL5 Expert Advisors (MetaTrader 5) for multi-timeframe Ichimoku trading, plus
Python research/ops tooling. One real-money build runs live on the user's VPS.
There is no MetaEditor, no MT5 tester and no unit-test suite in this sandbox:
the checks below are all that can run here.

`AGENTS.md` carries the same hard rules plus the dated history of every change
to the live builds. Read it before touching a root `.mq5`, and keep it in step
with this file.

## Hard rules

- **IMPORTANT: Never modify `ichimoku-h4-m1-vps-ea.mq5` unless the user
  explicitly says the VPS file should change.** It is the production build
  (magic `20260858`). "Apply this to all EAs" does not include it. Everything
  merged to `master` is what `utilities/deploy.sh` / `auto-deploy.sh` pull onto
  the VPS.
- Never touch the VPS host (SSH, `systemctl`, file replacement) unless asked.
  If asked: back up first with a dated `.bak-YYYYMMDD-<reason>` suffix and never
  restart/stop `mt5.service` without explicit instruction.
- The repo is public. Never put the Telegram token, chat id, healthchecks URL or
  any credential in a default input value, a committed `.set`, or docs.
- Do not add review recommendation R1 (supersede-invariant guard) to the live
  builds unless asked; the user declined it. `experimental-vps-revamp-ea.mq5`
  carries it as an off-by-default switch only.
- Files in `archives/` are frozen snapshots. Do not edit them.

## Layout

- `ichimoku-h4-m1-vps-ea.mq5` — live VPS build (magic `20260858`).
- `ichimoku-h4-m1-mt5pc-ea.mq5` — desktop twin (magic `20260860`), editable.
- `experiments/` — ~80 research EAs (`experimental-*.mq5`, plus the
  `ichimoku-ms-w1-d1-ea.mq5` build and `po3-levels.{mq5,pine}` indicator) and
  `EXPERIMENTAL-NOTES.md` (numbered `§` sections, one per experiment).
- `archives/` — retired root builds, `<name>-archivedYYYYMMDD.mq5`.
- `utilities/vps-sim/` — Python port of the live VPS EA on HistData M1 gold;
  `utilities/mq5-check/` — g++ syntax check; `utilities/monitor/` — MS-W1-D1
  Telegram monitor run by `.github/workflows/ms-w1-d1-monitor.yml` (the only CI).
- `tools/` — scripts that run on the VPS (`mt5-check.sh`, `mt5-run.sh`).
- `PROMOTION.md` — a pending, unapproved proposal (§74). Nothing in it is done.

## Commands

```bash
# Syntax/type check an EA against an MQL5 API stub (NOT a compile)
python3 utilities/mq5-check/mq5check.py ichimoku-h4-m1-mt5pc-ea.mq5 experiments/<file>.mq5

# Confirm the two root builds differ only in the intended ways
diff ichimoku-h4-m1-vps-ea.mq5 ichimoku-h4-m1-mt5pc-ea.mq5

# Magic numbers in use (pick a new build's number above the highest)
grep -hoE '^(int|input +int|const +int) +MAGIC[A-Z_0-9]* *= *[0-9]+' \
  *.mq5 experiments/*.mq5 | grep -oE '[0-9]+$' | sort -n | uniq -c | tail -5

# VPS simulator (needs numpy pandas numba requests; data is not committed)
pip install -r utilities/vps-sim/requirements.txt
python3 utilities/vps-sim/download.py          # HistData M1 → utilities/vps-sim/data/
python3 utilities/vps-sim/vpssim.py calibrate  # check against the three MT5 reference years
python3 utilities/vps-sim/vpssim.py run --from 2025-01-01 --to 2026-01-01 --start-eq 100
python3 utilities/vps-sim/vpssim.py roll --start-eq 100   # new account weekly, 12 months each
python3 utilities/vps-sim/vpssim.py --help
```

- `mq5check.py` on the desktop build always reports stub errors for desktop-only
  APIs (`ENUM_DAY_OF_WEEK`, `AccountInfoInteger`, `ACCOUNT_LOGIN`). Those are
  expected; any other error is real. An "undeclared" real MQL5 function means
  the stub (`mql5_stub.h`) needs it added, not that the EA is wrong. Reported
  line numbers are the `.mq5` line plus one.
- HistData downloads have been blocked from this sandbox before. If
  `download.py` fails, say the simulation was not run; never invent results.

## Twin rule: VPS and desktop builds

The desktop build is the VPS build plus conveniences. Any trading-logic change
goes into both (once the user has authorised the VPS change). The only intended
differences:

1. magic `20260858` vs `20260860`;
2. desktop `Alert()` calls on entries, exits, supersede-closes, failed orders;
3. desktop equity reminder: its inputs/globals, `InitEquityAlert()` /
   `CheckEquityAlert()` and the once-per-H4-bar hook in `OnTick()`;
4. VPS-only Telegram: `InpTelegram*` inputs, `UrlEncode()` / `Telegram()`, every
   `Telegram(...)` call and the "EA started" message in `OnInit()`.

After any change to either file, run the `diff` above and confirm nothing else
drifted. A new alert message added in one build needs its counterpart
(`Alert()` on desktop, `Telegram()` on VPS).

## Workflow: new experiment

1. Copy the parent (usually the live VPS build) to
   `experiments/experimental-<descriptive-name>-ea.mq5` (`-vps-ea` if forked from
   the VPS build). Never edit the parent.
2. Give it a magic nobody uses (command above); set `int MAGIC = …` with a
   comment naming the lineage.
3. Put every new behaviour behind an `input`, defaulting so the documented
   setting is clear; add a header box at the top of the file describing the
   change, the parent and the `§` number.
4. Append a new section `## N. <title>` at the **end** of
   `experiments/EXPERIMENTAL-NOTES.md` (never renumber), and add a row to the
   right README table under "Experimental EAs" (`File | Magic | What it changes | §`).
   An EA is not finished without both.
5. Run `mq5check.py`.

## Workflow: promoting into the root builds (only on user instruction)

1. Copy the current root file(s) to `archives/<name>-archivedYYYYMMDD.mq5`
   (today's date) before changing them; both files for a twin change.
2. Apply the change to both builds per the twin rule; keep the live magics.
3. Add a dated header box at the top of each root file (newest first).
4. Update: AGENTS.md (the dated history + this CLAUDE.md if rules change),
   README (callout at the top, inputs, "Archived Builds" table), and a new
   `EXPERIMENTAL-NOTES.md` section recording the merge.
5. `mq5check.py` both files, then `diff` them.

## Conventions

- Every EA ends with the line `//Fear God and Live`. Keep it.
- Inputs use `input group "…"` blocks and `Inp*` names; switches that restore
  previous behaviour are documented as such ("set `InpX = false` for the old logic").
- Docs are long-form, plain English, dated (`2026-12-02`), and cite notes as
  `§NN`. Commit subjects follow `<what changed> (§NN)` or `§NN: <change>`.
- Keep "top-down alignment" (archives, most older experiments: every TF from the
  anchor to M1 must agree) distinct from the "bottom-up bias stack" (current
  builds: chain grown up from M1, each tier trades its own chain, direction from
  an H4 bias with H1 stand-in). Do not describe one as the other.
- Known duplicate magics (`20260848`, `20260850`, `20260851`, `20260854`, and the
  `20260858` lineage) are flagged ⚠️ in the README. Do not create new ones.

## Gotchas

- **Be exact about verification.** Nothing here proves an EA compiles or trades.
  State in notes, README and the final reply which of these happened: passed
  `mq5check.py`, simulated in `vps-sim`, compiled in MetaEditor, run in the MT5
  tester. The user compiles and backtests; do not claim it was done.
- Simulator results are screening only (no swaps, slippage, variable spread or
  intra-minute ordering). MT5 real-tick tests are the reference.
- HistData timestamps are New York local time **with** US DST, not fixed UTC−5;
  `vpssim.py` converts them. Reading them as UTC−5 shifts summer H4/D1 bars.
- Tier state is rebuilt from the position comment (`Exp Buy M15`, …). MT5 empties
  the comment on a partial close, so any build that partially closes must also
  match on the position identifier (see §47).
- Chikou is read from `close[1]` price data, not the Ichimoku buffer (buffer
  offset bug; see `CheckAlign()` comments). Don't "simplify" it back.
- `OnTick()` returns unless a new M1 bar closed; logic changes must respect the
  once-per-minute, per-symbol gating.
- A magic-number change orphans open positions on the live account. Never change
  a root build's magic without the user deciding it.
- `README.md` is ~1,400 lines and the notes ~9,000: grep for the section you need
  instead of reading them whole.
