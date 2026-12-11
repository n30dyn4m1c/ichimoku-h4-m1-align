# Investigation: Live VPS EA Did Not Fire During Dec 10–11, 2026 GOLDm# Selloff

- **Date:** 2026-12-11
- **Live EA audited:** `ichimoku-h4-m1-vps-ea.mq5` (`§88` hardened build, promoted from `§87`, magic `20260858`, live on the VPS since `2026-12-10 06:23 UTC` = `2026-12-10 08:23` server / `16:23` PNG)
- **Symbol / Broker:** `GOLDm#` on `XMGlobal-MT5 5` (server time GMT+2 / EET; local user time UTC+10 / PNG, +8h ahead of server)
- **Files modified:** None in EA source (`ichimoku-h4-m1-vps-ea.mq5` left untouched per `AGENTS.md`)

---

> **Follow-up, checked on the VPS the same day (notes §89):** the conclusion
> holds: the §85/§86 filters blocked the trades, and the expected §86 log lines
> are in the VPS journal. Finding 3.3 was wrong to expect that §88 had cured the
> 186 s stall. It made it worse (744 s per pass). The cause is blocking reads
> of the monthly Ichimoku, not Wine or CPU load.

## 1. Executive Summary — Working As Designed in §88

Checking the live **`§88` build** (`e4c7e67`) against live `XMGlobal-MT5 5` `GOLDm#` M1–MN1 bars, tick spreads, and account deal/order history on local MT5 confirms that **the live VPS EA did not miss a trade — every phase of last night's selloff was intentionally blocked by the active §85 and §86 filters**:

1. **Phase 1 — Initial drop (`2026-12-10 16:00–20:00` server / `2026-12-11 00:00–04:00` PNG, `3831.79 → 3722.43`):**
   - Blocked by **`EntryBiasOK`** (and `§85`/`§86`): `H4` was flat (`align = 0`, above H4 kumo `[3602.09, 3689.16]`), `H1` was flat (`align = 0`) across `16:00`, `17:00`, and `18:00` because **H1 Chikou stayed above the H1 cloud 26 bars back (`3726.77`)**, and `D1` was flat (`align = 0`).
   - Only when the `19:00` H1 bar closed at **`20:00` server (`04:00 PNG`)** at `3722.43 < 3726.77` did `H1` flip bearish (`align = -1`, `far = -1`).

2. **Phase 2 — Dec 10 continuation (`2026-12-10 20:05–23:58` server / `2026-12-11 04:05–07:58` PNG, `3722 → 3683.01`):**
   - `M15` and `M30` passed `ChainAligned`, `LevelCloudBiasOK`, and `EntryBiasOK` (via H1 stand-in) on **121 M1 bars (242 tier-minutes)** (`H1` and `H4` tiers stayed blocked because `H4Bias = 0` and `InpH1BiasMaxTier = H1TIER_M30`).
   - **All 242/242 tier-minutes were blocked by `§85 InpD1TrendAllTiers = true`** (`ichimoku-h4-m1-vps-ea.mq5` line 3005): the last closed D1 candle was still `2026-12-09` (`C = 3832.24`, `D1 align = 0`, not `-1`).
   - *(Even without `§85`, `§86` Rule A would also have blocked them because price was still above/inside the H4 cloud `[3602.09, 3689.16]`.)*

3. **Phase 3 — Dec 11 continuation after D1 close (`2026-12-11 01:00–02:37` server / `2026-12-11 09:00–10:37` PNG, `3683 → 3654.47`):**
   - At `2026-12-11 00:00` server (`08:00 PNG`), the `2026-12-10` daily candle closed at `3683.01`, flipping **`D1` to `align = -1`** — so `§85 InpD1TrendAllTiers` **passed** on **50 M1 bars (100 tier-minutes)**.
   - **All 100/100 tier-minutes were then blocked by `§86` Rule A (`InpHTFH4CloudGap = true`, `InpHTFH4CloudGapATR = 1.0`, `InpHTFH4CloudMaxTier = 2`, lines 1241–1249 & 3023–3028):**
     - H4 kumo bottom (`shift 1`) = **`3602.09`** (`[3602.09, 3689.16]`), `ATR(H4)` = **`52.27`**.
     - For a short on `M15`/`M30`, Rule A requires `gap = -1 * (bid - 3602.09) / 52.27 > 1.00`, i.e. **`bid < 3549.82`**.
     - Actual `bid` stayed inside the H4 cloud (`3683.65` down to `3656.29`), giving `gap = -1.56` to `-1.04 ATR(H4)` (more than **$106 above** the `3549.82` threshold).
   - **§75 Reversals (`TryReversal`):** 0 of the 100 D1-passing tier-minutes touched an H4/D1/W1/MN1 key line (price stayed strictly between `H4 SSA = 3689.16` and `H4 SSB = 3602.09`).
   - **H1 & H4 tiers:** Still blocked by `EntryBiasOK` because `H4` never closed below `3602.09` (`H4 align = 0`).

**Result across the entire selloff under the live `§88` rules: `all_pass = 0` (exact match with 0 trades on the live VPS).**

---

## 2. Exact §88 Funnel & Market Data (Local MT5 `GOLDm#`)

### §88 Filter Audit Since Live Deploy (`2026-12-10 08:23` Server .. `2026-12-11 02:55` Server)

| Stage (M15 + M30 tier-minutes) | Count | Notes |
|---|---:|---|
| Passed `ChainAligned` + `LevelCloudBiasOK` + `EntryBiasOK` | **342** | 171 M1 bars × 2 tiers (`M15`, `M30`), all `dir = -1` via `H1` stand-in |
| Blocked by **§85 `InpD1TrendAllTiers = true`** | **242** | `2026-12-10 20:05–23:58` server (`D1 align = 0`) |
| Passed §85 D1 filter | **100** | `2026-12-11 01:00–02:37` server (`D1 align = -1`) |
| §75 reversal key-line touches after D1 pass | **0** | Price between `H4 SSA (3689.16)` and `H4 SSB (3602.09)` |
| Blocked by **§86 Rule A `InpHTFH4CloudGap = true`** | **100** | `gap` ranged `-1.56` to `-1.04 ATR(H4)` (needed `> +1.00`, i.e. `bid < 3549.82`) |
| **Passed all §88 gates** | **0** | **Exact match with live VPS** |

### Key Rule-A Checkpoints (`2026-12-11` Server / PNG)

| Checkpoint | Server Time (GMT+2) | PNG Time (GMT+10) | Tier | `bid` | `H4 kumoLo` | `ATR(H4)` | Computed `gap` | Required `bid` |
|---|---|---|---|---:|---:|---:|---:|---:|
| First D1-pass bar | `2026-12-11 01:00` | `09:00` | M30 | `3683.65` | `3602.09` | `52.27` | **`-1.56 ATR`** | `< 3549.82` |
| Closest approach | `2026-12-11 02:33` | `10:33` | M30 | `3656.29` | `3602.09` | `52.27` | **`-1.04 ATR`** | `< 3549.82` |
| Last D1-pass bar | `2026-12-11 02:37` | `10:37` | M15 | `3658.03` | `3602.09` | `52.27` | **`-1.07 ATR`** | `< 3549.82` |

### H4, H1 & D1 Context

**D1 bars (last closed bar = `shift 1`):**
- `2026-12-09`: `O=3761.19 H=3854.00 L=3717.71 C=3832.24 | tk=3705.79 kj=3787.40 kumo=[4027.94, 4283.36] | align = 0`
- `2026-12-10`: `O=3837.84 H=3842.70 L=3681.59 C=3683.01 | tk=3712.34 kj=3787.40 kumo=[4012.48, 4283.36] | align = -1` (closed at `2026-12-11 00:00` server / `08:00` PNG)

**H4 bars (`2026-12-10 12:00` onward):**
- `12:00` (`20:00` PNG): `C=3783.01`, `kumo=[3602.09, 3690.95]`, `far=+1`, `align=0`
- `16:00` (`00:00` PNG): `C=3722.43`, `kumo=[3602.09, 3689.16]`, `far=+1`, `align=0`
- `20:00` (`04:00` PNG): `C=3683.01`, `kumo=[3602.09, 3689.16]`, `far=+1`, `align=0`
- `00:00` (`08:00` PNG): `C=3669.13`, `kumo=[3602.09, 3689.16]`, `far=+1`, `align=0`

**H1 bars (`2026-12-10 16:00` onward):**
- `16:00` (`00:00` PNG): `C=3766.27`, `far=+1`, `align=0` (`chikou >= kumoLo26 = 3726.77`)
- `17:00` (`01:00` PNG): `C=3735.57`, `far=-1`, `align=0` (`chikou >= kumoLo26 = 3726.77`)
- `18:00` (`02:00` PNG): `C=3735.66`, `far=-1`, `align=0` (`chikou >= kumoLo26 = 3726.77`)
- `19:00` (`03:00` PNG) through `02:00` (`10:00` PNG): `align = -1`, `far = -1`

**Other gates verified clean:**
- **Spread:** 112,056 ticks (`19:55–02:55`) had spread **24–45 pts** (`100% <= InpMaxSpreadPoints = 60`).
- **Open positions / R2 guard:** `0` open positions; `0` orders (filled or rejected) after the last pre-§88 trade closed at `2026-12-10 03:16:35` (`Exp Buy M15` kumo-touch exit, `-4.98`).
- **§75 lock / hold:** No short key-level TP occurred; `lockDir` could not be `-1`.

---

## 3. Additional Operational Findings Worth Confirming on the VPS

1. **Expected `§86` log lines in `MQL5/Logs/20261211.log`:**
   Because `HTFLogBlock()` (`ichimoku-h4-m1-vps-ea.mq5` lines 1285–1294) logs once per H4 bar per tier/side, a healthy running §88 EA on the VPS should show lines around `2026-12-11 01:00` server (`2026-12-10 18:00` NY time):
   ```text
   GOLDm# M30 sell blocked (§86): H4 cloud gap -1.56 ATR(H4) <= 1.00
   GOLDm# M15 sell blocked (§86): H4 cloud gap -1.56 ATR(H4) <= 1.00
   ```
   Seeing those lines in `MQL5/Logs/20261211.log` (plus a fresh `MQL5/Files/heartbeat_20260858.txt`) will 100% confirm the VPS EA was alive and actively filtering last night.

2. **MT5 `build 6380` LiveUpdate + VPS re-auth at `2026-12-11 02:31:31` server (`10:31:31 PNG`):**
   Local MT5 logs showed MetaQuotes pushed `build 6380` and the VPS re-authorized at `02:31:31`. Worth verifying `ichimoku-h4-m1-vps-ea` reloaded cleanly after the update.

3. **Historical pre-§88 timing anomaly (`186.25s` cadence, Dec 2–10):**
   Between `2026-12-02 22:06:00` (when the original §75 + Telegram build went live) and `2026-12-10 03:16:35` (before §88 went live at `06:23 UTC`), every EA deal on the account shifted from `:00` (`60s` cadence in Nov 24–30) onto exact integer multiples of **`186.25s`** (`2×`, `3×`, `4×`, `5×`, `7×`, `8×`, `15×`, `27×`, `53×`, `87×`), with entries executing 1.5–3 min late. The `§88` promotion already added **C4** (order-first alerts + 2 s Telegram timeout + 3-failure backoff), **M1** (deduplicated handles), and **H4** (O(1) per-symbol M1 bar gate). Confirming `MQL5/Files/heartbeat_20260858.txt` updates every 5 minutes on the dot will verify whether `§88` resolved the stall or if Wine/VPS CPU is still lagging.

---

## 4. VPS SSH Verification Commands (Read-Only)

Run on the VPS via SSH (do **not** restart `mt5.service` before inspecting):

```bash
MT5="$HOME/.wine/drive_c/Program Files/XM Global MT5"

# 1. Service, process, and §87/§88 heartbeat freshness
systemctl status mt5 --no-pager
ps -ef | grep -iE 'terminal64|liveupdate|mt5-run'
ls -la "$MT5/MQL5/Files/heartbeat_20260858.txt" && cat "$MT5/MQL5/Files/heartbeat_20260858.txt"

# 2. Confirm §88 EA loaded after the build 6380 / 02:31:31 restart
for d in 20261210 20261211; do
  echo "=== TERMINAL $d (lifecycle) ==="
  iconv -f UTF-16LE -t UTF-8 "$MT5/logs/$d.log" 2>/dev/null \
    | grep -E 'started for|loaded successfully|removed|LiveUpdate|already started|authorized|build '
done

# 3. Confirm §86 block lines in Experts log (proves §88 was alive and filtering)
for d in 20261210 20261211; do
  echo "=== EXPERTS $d ==="
  iconv -f UTF-16LE -t UTF-8 "$MT5/MQL5/Logs/$d.log" 2>/dev/null | tail -n 80
done

# 4. Check VPS load (verify no lingering stall after §88)
uptime
top -b -n 1 | head -n 20
```
