# TODO.md — EAs and the VPS

Pending work on the main builds and the VPS. Paper tasks live in
`research-paper/TODO.md`.

## Deploy
- [ ] Deploy the VPS build with **New York time on alerts** (§83, 2026-12-09).
  It also carries the **Telegram settings file fallback** (§79), rolled back
  on the VPS on 2026-12-08 and still not live.
  - Back up the VPS `.mq5`/`.ex5` (`.bak-YYYYMMDD-nytime`), `scp` the repo
    file, compile with `MetaEditor64.exe /compile`, re-attach the EA
    (README "The VPS host").
  - Create `MQL5/Files/telegram.txt` on the VPS if the chart inputs are
    empty (README, Telegram section, step 5). Never commit it.
  - Check: the journal logs `Telegram: ON (…)`, and the time on the first
    "EA started" message matches a New York clock (EST/EDT).
