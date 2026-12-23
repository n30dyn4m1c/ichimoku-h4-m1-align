# TODO

## Deploy the §98 close alerts to the VPS

**On hold (user, 2026-12-23): do not deploy until the user asks.** Until then the
VPS sends no alert when a stop loss is hit.

The code is ready in `experiments/experimental-keylevel-stall-fix-vps-ea.mq5`
(notes §98). It passes `mq5check.py` but has not been compiled in MetaEditor or
run in MT5.

- [ ] Back up the live `.mq5` and `.ex5` on the VPS (`.bak-YYYYMMDD-pre-s98`)
- [ ] In the copy for the VPS, change `MAGIC` from `20260902` to the live
      `20260858`. With the wrong number the EA ignores an open trade
- [ ] Compile it on the VPS under a separate name: 0 errors, 0 warnings
- [ ] Wait until the account has no open trades
- [ ] Swap the file in and restart MT5
- [ ] Check that the Telegram start message names "§98 close alerts" and magic
      `20260858`, and that the heartbeat file is fresh
- [ ] At the first stop loss, check that the alert arrives with the right dollar amount
- [ ] Update the VPS status in `AGENTS.md`, `README.md` and notes §98

## Decide: §98 in the other builds

`ichimoku-h4-m1-vps-ea.mq5`, `ichimoku-h4-m1-mt5pc-ea.mq5` and
`experiments/experimental-volatile-gold-vps-ea.mq5` (§92) also send no alert for
stop losses. The two main builds must change together, and the VPS file only on
the user's explicit instruction.
