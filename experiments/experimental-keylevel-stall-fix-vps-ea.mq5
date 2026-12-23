//+------------------------------------------------------------------+
//| 2026-12-23: §98 CLOSE ALERTS (user instruction). A stop loss hit |
//| at the broker sent no alert: DetectBrokerTP() only reported take |
//| profits. Now every close the EA did not make itself (SL, TP,     |
//| stop-out, by hand; reversals too) is reported, and every close   |
//| alert carries the trade's net result in dollars. Trading rules   |
//| unchanged.                                                       |
//+------------------------------------------------------------------+
//+------------------------------------------------------------------+
//| §89 EXPERIMENT: KEY-LEVEL STALL FIX (magic 20260902).            |
//| Parent: ichimoku-h4-m1-vps-ea.mq5 (§88, NOT touched).            |
//| XM serves only 36 MN1 bars of GOLDm#; the MN1 Ichimoku needs 52, |
//| so it never calculates and every CopyBuffer() on it blocks for   |
//| 46.5 s. Four lines x 2-4 reads = one OnTick pass of 6-12 min     |
//| (entries, exits, BE and trail all late).                         |
//| Changes: W1/MN1 handles are skipped while BarsCalculated() <= 0  |
//| (InpSkipUnreadyKL) and a pass slower than InpSlowPassWarnSec is  |
//| logged. Trading rules unchanged: those lines never had a value.  |
//+------------------------------------------------------------------+
//+------------------------------------------------------------------+
//| 2026-12-10: §87 HARDENED VPS BUILD promoted (user instruction),  |
//| from experiments/experimental-hardened-vps-ea.mq5 (notes §87/88).|
//| Brings every 2026-12-10 execution/plumbing/§75 fix (close filling|
//| mode, order-first alerts + Telegram timeout/backoff/BOM strip,   |
//| ValidPx EMPTY_VALUE guards, per-symbol M1 bar gate, XM session   |
//| trade guard, R2 push+Telegram, retryable M1-since-entry R4 peak, |
//| short missing-SL & breached-disaster-SL fix, persistent §75 KL   |
//| state, unified SL+TP modify, deduplicated handles, heartbeat)    |
//| PLUS §85 D1 trend on all tiers, §86 HTF loss filters (H4 cloud   |
//| gap + H4 stretch cap), aggressive $100 multi-account turbo-pyr   |
//| defaults, and strong $1k-$15k withdrawal milestone alerts.       |
//| Review R1 remains OFF. Magic stays 20260858.                     |
//| Pre-promotion build: archives/*-archived20261210.mq5.            |
//+------------------------------------------------------------------+
//+------------------------------------------------------------------+
//| 2026-12-09: NEW YORK TIME on alerts (user instruction, VPS only).|
//| PCTime() gives US Eastern time (EST/EDT from TimeGMT()).         |
//| Pre-change build: archives/*-archived20261209.mq5.               |
//+------------------------------------------------------------------+
//+------------------------------------------------------------------+
//| 2026-12-08: TELEGRAM FILE FALLBACK (user instruction, VPS only). |
//| Reads MQL5/Files/telegram.txt when inputs are empty.             |
//| Pre-change build: archives/*-archived20261208.mq5.               |
//+------------------------------------------------------------------+
//+------------------------------------------------------------------+
//| 2026-12-02: TELEGRAM COPY of every alert (VPS build only).       |
//| Pre-change build: archives/*-archived20261202.mq5.               |
//+------------------------------------------------------------------+
//+------------------------------------------------------------------+
//| 2026-12-01: §75 HTF KEY-LEVEL TP merged (archive *-20261201).    |
//| 2026-09-23: M5 tier off (InpM5Tier = false; archive *-20260923). |
//| 2026-08-23: Robustness pack R2-R6 (archive *-20260823).          |
//| 2026-08-20: M1-strict cloud bias (archive *-20260820).           |
//+------------------------------------------------------------------+
//+------------------------------------------------------------------+
//| Ichimoku Bottom-Up Stack EA — LIVE VPS BUILD (magic 20260858)    |
//| Desktop twin: ichimoku-h4-m1-mt5pc-ea.mq5 (magic 20260860).      |
//|                                                                  |
//| KEY HARDENING & STRATEGY LAYER (promoted from §87):              |
//|  Execution & Plumbing (always-on bug fixes or default-on):       |
//|   * C3  SetTypeFillingBySymbol() before EVERY close as well as   |
//|         every open (prevents 10030 INVALID_FILL after restart).  |
//|   * C4  Broker close/open orders execute BEFORE Telegram()/push; |
//|         InpQuietRetries deduplicates failed-exit alerts; 2 s     |
//|         Telegram timeout + failure backoff circuit breaker.      |
//|   * H1  ValidPx() guards on all Ichimoku reads (blocks EMPTY_    |
//|         VALUE / DBL_MAX false bearish signals & phantom exits).  |
//|   * H2  §75 KLBarEnd/KLBarOpen zero-time guards, persistent KL   |
//|         hold/lock/floor/TP/touch-in GVs (InpPersistKLState),     |
//|         per-direction reversal kijun TP, logged ManageReversals  |
//|         errors, fixed klHold loop break, no lower-TF lock        |
//|         overwrite, and InpRevNoConflict isolation.               |
//|   * H3  InpShortStopFix (slCur == 0.0 no longer blocks short BE/ |
//|         trail) + InpDisasterBreachClose (market close if past    |
//|         unattached disaster stop).                               |
//|   * H4  Per-symbol iTime(PERIOD_M1, 1) bar gating replaces the   |
//|         global lastMinuteKey shortcut (no 60 s rollover skips).  |
//|   * H5  LogUnknownOnce() sends push + Telegram and prunes closed |
//|         tickets; InpPeakSinceEntry uses M1 bars since entry with |
//|         retryable cold-start R4 peak rebuild.                    |
//|   * H6  InpHeartbeatMin writes MQL5/Files/heartbeat_<MAGIC>.txt  |
//|         for external VPS health checks (0 = off).                |
//|   * M1-M7 Deduplicated indicator handles initialized to          |
//|         INVALID_HANDLE; per-bar alignment & KL caching; single   |
//|         unified SL+TP PositionModify across all tier tickets;    |
//|         InpUseFillPrice; ResultRetcode DONE/DONE_PARTIAL check;  |
//|         InpNoSameBarReentry; connectivity/AutoTrading/session    |
//|         check; NormalizeLots precision; pre-supersede sizing     |
//|         feasibility check (R1 remains OFF per project rule);     |
//|         UTF-8 BOM strip in LoadTelegramConfig(); SYMBOL_DIGITS   |
//|         log formatting; shared AlignOn() helper.                 |
//|  Aggressive Multi-Account $100 Defaults (turbo-pyr profile):     |
//|   * C1  InpOnePosition = false (pyramids M15..H4 into D1 trends; |
//|         set true for conservative single-position mode);         |
//|         InpRevEnabled = true with InpRevNoConflict = true.       |
//|   * C2  Full live risk bands (InpRiskScale = 1.0; dial 1.25-1.5  |
//|         for faster scaling), InpProfitFloorEnabled = false and   |
//|         InpTierRatchetHWM = false (never pauses/stalls on dips); |
//|         strong Telegram + Push withdrawal alerts at $1k/$3k/$5k/ |
//|         $7k/$9k/$13k/$15k (InpWithdrawMilestones). Optional §74  |
//|         capital brakes & profit floor remain available via input.|
//|   * C5  InpD1TrendAllTiers = true (§85 D1 trend scope for all    |
//|         tiers; set false for the parent H4-only D1 filter).      |
//|   * §86 InpHTFH4CloudGap = true (M15/M30 > 1 ATR(H4) beyond H4   |
//|         cloud), InpHTFStretchCap = true (H1/H4 <= 4.5 ATR(H4)    |
//|         beyond H4 kijun), plus optional off-by-default D1 tenkan |
//|         and D1 cloud filters — all guarded with ValidPx().       |
//|   * XM  InpSessionTradeGuard = true uses SymbolInfoSessionTrade  |
//|         to skip quote-only open minutes (e.g. Mon 01:00 10018).  |
//|                                                                  |
//| STATUS: compiled clean in MetaEditor64 (0 errors, 0 warnings);   |
//| backtested in MT5 Strategy Tester on XM GOLDm# M1-OHLC (2025-26) |
//| — see EXPERIMENTAL-NOTES.md §87. Real-tick (Model=4) & 2024 runs |
//| still recommended before live capital.                           |
//| Author: Neo Malesa                                               |
//+------------------------------------------------------------------+
#property strict

#include <Trade/Trade.mqh>

//==================================================================
// 1. INPUTS
//==================================================================

//--- Core Parameters ---
input string Symbols  = "GOLDm#";
input int    Tenkan   = 9;
input int    Kijun    = 26;
input int    SenkouB  = 52;
input int    Slippage = 30;

input group  "Risk Management (per level, % of actual equity)"
input double InpFixedLots       = 0.10;   // Fixed lots fallback (used only when InpSkipOnNoSizing = false)
input double InpRiskATRMult     = 2.0;    // Reference stop distance = ATR(level TF) x this (risk sizing floor)
input double InpRiskTier2At     = 7000.0; // Equity where risk drops to tier 2 (half regime)
input double InpRiskTier3At     = 13000.0;// Equity where risk drops to tier 3 (tiny regime)
input double InpRiskPctM5       = 1.0;    // M5   — tier 1 (equity < Tier2At)
input double InpRiskPctM15      = 1.0;    // M15  — tier 1
input double InpRiskPctM30      = 5.0;    // M30  — tier 1
input double InpRiskPctH1       = 10.0;   // H1   — tier 1
input double InpRiskPctH4       = 20.0;   // H4   — tier 1
input double InpRiskPctM5_T2    = 0.5;    // M5   — tier 2 (half regime)
input double InpRiskPctM15_T2   = 0.5;    // M15  — tier 2
input double InpRiskPctM30_T2   = 2.5;    // M30  — tier 2
input double InpRiskPctH1_T2    = 5.0;    // H1   — tier 2
input double InpRiskPctH4_T2    = 10.0;   // H4   — tier 2
input double InpRiskPctM5_T3    = 0.1;    // M5   — tier 3 (equity >= Tier3At)
input double InpRiskPctM15_T3   = 0.1;    // M15  — tier 3
input double InpRiskPctM30_T3   = 0.2;    // M30  — tier 3
input double InpRiskPctH1_T3    = 1.0;    // H1   — tier 3
input double InpRiskPctH4_T3    = 2.0;    // H4   — tier 3
input double InpMarginUsePct    = 80.0;   // Max % of FREE margin one order may commit

enum ENUM_H1_BIAS_MODE { H1BIAS_OFF = 0, H1BIAS_FLAT_H4 = 1, H1BIAS_ALWAYS = 2 };
enum ENUM_H1_BIAS_TIER { H1TIER_M5 = 0, H1TIER_M15 = 1, H1TIER_M30 = 2, H1TIER_H1 = 3 };

input group  "Entry Filters"
input bool   InpCloudBiasEnabled = true;   // Require Span A vs Span B bias: M1 current+future; M5+ future cloud only
input bool   InpH4Bias           = true;   // H4 is the bias (H4 flat = no trades unless H1 stands in)
input bool   InpD1Filter         = true;   // D1 filter for the H4 tier (D1 in cloud = no H4 trades)
input bool   InpD1TrendAllTiers  = true;   // §85: require D1 alignment for EVERY tier (false = live H4-only D1 filter)
input int    InpMaxSpreadPoints  = 60;     // Max spread in points to allow entry (0 = no limit)
input bool   InpM5Tier           = false;  // M5 tier opens trades (dropped 2026-09-23 — notes §48)

input group  "H1 Bias (lets the lower tiers trade when H4 is flat)"
input ENUM_H1_BIAS_MODE InpH1BiasMode    = H1BIAS_FLAT_H4; // 0=off, 1=stand in only while H4 is flat, 2=even against H4
input ENUM_H1_BIAS_TIER InpH1BiasMaxTier = H1TIER_M30;     // Highest tier allowed on H1 bias (0=M5, 1=M15, 2=M30, 3=H1)
input bool   InpH1BiasCloudCheck = true;   // Also require the H1 future cloud (Span A vs Span B) to match

input group  "Profit Protection"
input int    InpATRPeriod         = 14;    // ATR period (each level uses its own TF's ATR)
input double InpBEProfitATR       = 1.0;   // BE arms once profit >= this x ATR (M5/M15/M30 levels)
input double InpBEProfitH1H4      = 0.5;   // BE arms once profit >= this x ATR (H1/H4 levels — tighter)
input int    InpBECoverPoints     = 15;    // Points beyond entry for the BE stop (covers spread)
input double InpSpikeLockATR      = 2.0;   // Chandelier trail arms once profit >= this x ATR (M5/M15/M30)
input double InpTrailActivateATR  = 0.5;   // H1/H4 chandelier trail arms once profit >= this x ATR
input double InpTrailATR          = 1.0;   // Trail distance behind the peak, x ATR (level TF)

input group  "Disaster Stop (hard tail-risk stop)"
input bool   InpDisasterStopEnabled = true;   // Attach a wide hard SL at entry (bounds gap/disconnect loss)
input double InpDisasterATRMult     = 8.0;    // Disaster stop distance = ATR(level TF) x this

input group  "Rejection Exit (strong rejection candle)"
input bool   InpRejectionExit = false;  // Close on a very strong rejection candle against the trade on tier TF
input int    InpRejSwingBars  = 8;      // Recent swing window (bars) the rejection candle must sweep
input double InpRejWickPct    = 0.5;    // Wick must be >= this fraction of total candle range
input double InpRejClosePct   = 0.35;   // Close must sit in the outermost this fraction of the range

enum ENUM_KL_TF { KLTF_M15 = 0, KLTF_M30 = 1, KLTF_H1 = 2, KLTF_H4 = 3, KLTF_D1 = 4, KLTF_W1 = 5, KLTF_MN1 = 6 };
enum ENUM_KL_REENTRY { KLRE_NONE = 0, KLRE_REALIGN = 1, KLRE_BREACH = 2, KLRE_EITHER = 3 };
enum ENUM_REV_TOUCH { REVT_PRICE = 1, REVT_TF_BAR = 2 };

input group  "HTF Key-Level TP (notes §75, hardened §87)"
input bool   InpKLTP            = true;     // TP at nearest tenkan/kijun/Span A/Span B of a TF above the tier
input ENUM_KL_TF InpKLMinTF     = KLTF_H4;  // Lowest TF whose lines count (H4..MN1; tier never uses own TF or below)
input double InpKLFloorATR      = 1.0;      // Target line must be at least this x ATR(tier) beyond entry
input int    InpKLLateMin       = 10;       // Touch in last N minutes of line's TF bar: hold to close (0 = off)
input bool   InpKLConfHold      = true;     // H4 + D1/W1/MN1 line at exit: block trend entries until next H4 bar
input double InpKLConfTolATR    = 0.25;     // Lines within this x ATR(H4) of exit count as confluence
input ENUM_KL_REENTRY InpKLReentry = KLRE_BREACH; // Same-direction re-entry lock: 0 none, 1 realign, 2 breach, 3 either
input bool   InpKLBreachLevelTF = true;     // Close beyond is on the line's own TF (false = tier TF)
input double InpKLBreachBufATR  = 0.0;      // Close beyond buffer x ATR of that TF
input bool   InpKLLockAllTiers  = true;     // Lock covers every tier (false = TP tier and smaller only)
input bool   InpPersistKLState  = true;     // §87: persist KL floor, late-candle hold, H4+D1 hold, lock & tchIn in GVs

input group  "Reversal at a key level (notes §75, hardened §87)"
input bool   InpRevEnabled      = true;     // Fade first touch of H4..MN1 key lines (protected by InpRevNoConflict)
input bool   InpRevNoConflict   = true;     // §87: block reversals while a trend trade is open, trend while reversal open, & opposing reversals
input ENUM_REV_TOUCH InpRevTouchMode = REVT_PRICE; // 1 = M1 bar touches line now, 2 = line's forming TF candle touched it
input double InpRevTolATR       = 0.0;      // Widen touching range by this x ATR(tier)
input double InpRevStopATR      = 1.0;      // Stop this x ATR(tier) beyond the line
input double InpRevMinRR        = 0.0;      // Skip when (distance to kijun) / (distance to stop) < this
input double InpRevLotMult      = 0.5;      // x the trend trade's lots
input int    InpRevMinTier      = 1;        // Lowest tier that may fade (0=M5 1=M15 2=M30 3=H1 4=H4)
input int    InpRevMaxTier      = 3;        // Highest tier that may fade
input bool   InpRevFirstTouch   = true;     // Fade only a line's FIRST touch
input bool   InpRevOncePerLine  = true;     // A faded line is never faded again until it moves to a new level
input double InpRevNewLineATR   = 1.0;      // ... moved this x ATR(its TF) from the faded value

input group  "HTF Loss Filters (notes §86, ValidPx-hardened in §87)"
input bool   InpHTFH4CloudGap     = true;   // Rule A: lower tiers blocked unless bid > this x ATR(H4) beyond H4 cloud
input double InpHTFH4CloudGapATR  = 1.0;    // ... ATR(H4) gap threshold
input int    InpHTFH4CloudMaxTier = 2;      // ... applies up to this tier (0=M5 1=M15 2=M30 3=H1)
input bool   InpHTFStretchCap     = true;   // Rule D: upper tiers blocked when bid > this x ATR(H4) beyond H4 kijun
input double InpHTFStretchATR     = 4.5;    // ... ATR(H4) stretch threshold
input int    InpHTFStretchMinTier = 3;      // ... applies from this tier up (1=M15 2=M30 3=H1 4=H4; set 1 to block M15/M30 too)
input bool   InpHTFD1Tenkan       = false;  // Rule B (off; redundant with InpD1TrendAllTiers): M15/M30 < ATR(D1) beyond D1 tenkan
input double InpHTFD1TenkanATR    = 0.7;
input bool   InpHTFD1Cloud        = false;  // Rule C (off; redundant with InpD1TrendAllTiers): M15/M30 wrong side of D1 cloud
input double InpHTFD1CloudATR     = 1.0;
input int    InpHTFD1MaxTier      = 2;      // Tiers up to this one use Rules B and C

input group  "Hardening A — Defect Fixes (§87; all false = legacy live behavior)"
input bool   InpOnePosition         = false;// C1: true = strict 1 pos/sym (conservative); false = pyramid M15..H4 in D1 trends (turbo-pyr)
input bool   InpPeakSinceEntry      = true; // H5: chandelier peak from M1 bars since entry (not forming tier bar)
input bool   InpDisasterBreachClose = true; // H3: close at market when price is past unattached disaster stop
input bool   InpSkipOnNoSizing      = true; // M6: skip tier when risk % = 0 or sizing data missing (parent: InpFixedLots)
input bool   InpMarginSkip          = true; // C2: skip order when free-margin cap cannot fit broker minimum lot
input bool   InpUseFillPrice        = true; // M4: BE/trail/klFloor reference = actual fill price (trade.ResultPrice)
input bool   InpShortStopFix        = true; // H3: short with slCur == 0.0 can still get BE and chandelier trail
input bool   InpQuietRetries        = true; // C4: send failed-exit/supersede push/Telegram once per trade (not per min)
input bool   InpNoSameBarReentry    = true; // M4: do not re-enter a tier on the same M1 bar it just exited
input bool   InpSessionTradeGuard   = true; // XM: skip quote-only minutes outside SymbolInfoSessionTrade (avoids 10018)

input group  "Milestone Ratchet, Profit-Floor Lock & Withdrawal Alerts (§87)"
input bool   InpTierRatchetHWM      = false;  // #1 Optional: lock $7k/$13k tiers to HWM one-way (false = full aggressive scaling)
input bool   InpProfitFloorEnabled  = false;  // #2 Optional: close all & pause at profit floor (false = never pauses; rely on withdrawal alerts)
input double InpFloorAtTier2        = 5500.0; // Minimum floor once HWM >= Tier2At ($7k) when InpProfitFloorEnabled = true (0 = off)
input double InpFloorTrailTier2Pct  = 0.0;    // Above Tier2At ($7k), optional HWM trail % (0 = fixed Tier2 floor $5.5k; 25% trips mid-run pullbacks)
input double InpFloorAtTier3        = 11000.0;// Minimum floor once HWM >= Tier3At ($13k) when InpProfitFloorEnabled = true (0 = off)
input double InpFloorTrailPct       = 15.0;   // Above Tier3At ($13k), tighten trail to HWM x (1 - this/100) (0 = off)
input string InpWithdrawMilestones  = "1000,3000,5000,7000,9000,13000,15000"; // Strong Telegram/Push withdrawal alerts (empty = off)
input double InpWithdrawSuggestPct  = 30.0;   // Suggested % of equity to bank in milestone alerts (0 = no suggestion)
input bool   InpResetProfitLock     = false;  // Set true once after withdrawing to clear lock, reset HWM & milestones

input group  "Hardening B — Capital Protection (§74/§87; 0 or -1 = off; turbo-pyr default off)"
input bool   InpSizeOnCloudDist     = false;// C2: size on max(ATR x InpRiskATRMult, distance to tier cloud), capped at disaster SL
input double InpRiskScale           = 1.0;  // C2: multiplies every risk band (1.0 = full live bands, 0.5 = conservative half bands)
input double InpMaxOpenRiskPct      = 0.0;  // C2: cap total hard-SL risk across all positions on symbol (% of equity; 0 = off, 30 = conservative)
input double InpDailyLossPct        = 0.0;  // C2: block new entries for server day once equity drops this % from day start (0 = off, 5 = conservative)
input double InpWeeklyLossPct       = 0.0;  // C2: block new entries for server week once equity drops this % from week start (0 = off, 10 = conservative)
input double InpDDRiskAtPct         = 0.0;  // C2: cut risk by InpDDRiskFactor while equity >= this % below HWM (0 = off, 25 = conservative)
input double InpDDRiskFactor        = 0.5;  // C2: risk multiplier while in drawdown cut
input bool   InpDDResetHWM          = false;// Reset stored equity HWM to current equity at startup
input int    InpFriFlatHour         = -1;   // C2: close all positions on Friday at/after this server hour (-1 = off, 22 = conservative)
input bool   InpNotifyGuards        = true; // Send one push + Telegram when daily/weekly loss limit engages

input group  "Ops & Heartbeat (§87)"
input int    InpHeartbeatMin        = 5;    // H6: write MQL5/Files/heartbeat_<MAGIC>.txt every N min (0 = off)
input bool   InpSkipUnreadyKL       = true; // §89: skip W1/MN1 key lines not calculated (false = wait 46.5 s per read, as §88)
input int    InpSlowPassWarnSec     = 10;   // §89: log when one OnTick pass takes longer than N s, at most hourly (0 = off)

input group  "Telegram (VPS only, §77/§79/§83/§87)"
input string InpTelegramToken       = "";   // Bot token (empty = read MQL5/Files/telegram.txt; neither = off)
input string InpTelegramChatId      = "";   // Chat id (empty = read MQL5/Files/telegram.txt)
input int    InpTelegramTimeoutMs   = 2000; // C4: WebRequest timeout in ms (parent: 5000)
input int    InpTelegramBackoffMin  = 5;    // C4: pause Telegram for N min after 3 consecutive send failures (0 = off)

//==================================================================
// 2. CONSTANTS AND GLOBAL STATE
//==================================================================

#define TG_FILE  "telegram.txt"
#define MAX_SYMS 60
#define LEVELS   5      // tradable levels: M5, M15, M30, H1, H4
#define TFS      6      // stack: M1, M5, M15, M30, H1, H4
#define IDX_H1   4      // index of H1 in tfs[]
#define IDX_H4   5      // index of H4 in tfs[]
#define KLN      7      // key-level TFs: M15, M30, H1, H4, D1, W1, MN1
#define KL_H4    3      // index of H4 in klTf[]
#define KL_D1    4      // index of D1 in klTf[]
#define KL_W1    5      // index of W1 in klTf[]
#define KL_MN1   6      // index of MN1 in klTf[]

int MAGIC = 20260902;   // §89 key-level stall fix experiment (live VPS build runs 20260858)

ENUM_TIMEFRAMES tfs[TFS]     = { PERIOD_M1, PERIOD_M5, PERIOD_M15, PERIOD_M30, PERIOD_H1, PERIOD_H4 };
string          tfName[TFS]  = { "M1", "M5", "M15", "M30", "H1", "H4" };
ENUM_TIMEFRAMES klTf[KLN]    = { PERIOD_M15, PERIOD_M30, PERIOD_H1, PERIOD_H4, PERIOD_D1, PERIOD_W1, PERIOD_MN1 };
string          klName[KLN]  = { "M15", "M30", "H1", "H4", "D1", "W1", "MN1" };
string          klLineName[4]= { "tenkan", "kijun", "SSA", "SSB" };

CTrade trade;

// Telegram resolved state + outage backoff (C4)
string   tgToken         = "";
string   tgChat          = "";
int      tgConsecFails   = 0;
datetime tgBackoffUntil  = 0;

// Symbols and deduplicated indicator handles (M1)
// klIch[0..3] reuse ich[2..5], klIch[4] reuses ichD1, klAtr[0..3] reuse atr[1..4].
// Only extra handles are stored in klIchExtra (W1, MN1) and klAtrExtra (D1, W1, MN1).
string   syms[MAX_SYMS];
int      symsCount = 0;
int      ich[MAX_SYMS][TFS];
int      ichD1[MAX_SYMS];
int      atr[MAX_SYMS][LEVELS];
int      klIchW1[MAX_SYMS];
int      klIchMN1[MAX_SYMS];
int      klAtrD1[MAX_SYMS];
int      klAtrW1[MAX_SYMS];
int      klAtrMN1[MAX_SYMS];

// Per-symbol M1 bar gating (H4: no global lastMinuteKey)
datetime lastM1bar[MAX_SYMS];
datetime lastHeartbeatTime = 0;

// Per-tier trend position state
int      state[MAX_SYMS][LEVELS];        // 0 = flat, 1 = long, -1 = short
double   entryPrice[MAX_SYMS][LEVELS];
double   peakHigh[MAX_SYMS][LEVELS];
double   peakLow[MAX_SYMS][LEVELS];
bool     peakRebuilt[MAX_SYMS][LEVELS];  // H5: retries R4 rebuild if CopyRates failed in OnInit
datetime peakFrom[MAX_SYMS][LEVELS];     // H5: next M1 bar time to fold into peak
bool     beMoved[MAX_SYMS][LEVELS];
bool     exitNotified[MAX_SYMS][LEVELS]; // C4: quiet retries for exit/supersede

// R2 unknown-position guard (H5: pruned when closed, alerts via push + Telegram)
bool     symBlockedUnknown[MAX_SYMS];
ulong    unknownLoggedTickets[64];
int      unknownLoggedCount = 0;

// §98: open positions whose close has not been alerted yet
#define MAX_TRACKED 64
long     trkPid[MAX_TRACKED];
string   trkName[MAX_TRACKED];           // e.g. "GOLDm# Long M15"
int      trkGone[MAX_TRACKED];           // passes since it disappeared without a closing deal in history
int      trkCount = 0;
long     closedPids[MAX_TRACKED];        // positions the EA closed last, for ClosedResultText()
int      closedCount = 0;

// §75 key-level state (persisted when InpPersistKLState = true)
double   klFloor[MAX_SYMS][LEVELS];
double   tpLine[MAX_SYMS][LEVELS];
int      tpLi[MAX_SYMS][LEVELS];
long     posId[MAX_SYMS][LEVELS];
datetime pendBar[MAX_SYMS][LEVELS];
int      pendLi[MAX_SYMS][LEVELS];
double   pendLine[MAX_SYMS][LEVELS];
datetime holdUntil[MAX_SYMS];
int      lockDir[MAX_SYMS];
int      lockTier[MAX_SYMS];
double   lockLine[MAX_SYMS];
int      lockLi[MAX_SYMS];
datetime lockBar[MAX_SYMS];
int      revState[MAX_SYMS][LEVELS];
int      tchN[MAX_SYMS][KLN][4];
double   tchV[MAX_SYMS][KLN][4];
bool     tchIn[MAX_SYMS][KLN][4];
bool     revUsed[MAX_SYMS][KLN][4];
double   revUsedV[MAX_SYMS][KLN][4];
int      revFiredI[MAX_SYMS][LEVELS];
int      revFiredQ[MAX_SYMS][LEVELS];
datetime tchBar[MAX_SYMS][KLN][4];
bool     tchBarHit[MAX_SYMS][KLN][4];
// M2: incremental forming-candle high/low for REVT_TF_BAR (avoids 30k-bar MN1 copy)
datetime klFormBar[MAX_SYMS][KLN];
double   klFormHi[MAX_SYMS][KLN];
double   klFormLo[MAX_SYMS][KLN];

// M2: per-bar indicator caches (refreshed once per symbol per closed M1 bar)
int      barAlign[TFS];                  // cached CheckAlign(s, t), -2 = not yet computed
int      barD1Align;                     // cached DailyAlign(s), -2 = not yet computed
double   barKLLine[KLN][4];              // cached KLLine(s, i, q), 0.0 = invalid
bool     barKLValid[KLN][4];

// Account guards & milestone ratchet/floor/withdrawals (C2, §87)
#define MAX_MILESTONES 16
double   dayStartEq       = 0.0;
int      dayKey           = -1;
double   weekStartEq      = 0.0;
int      weekKey          = -1;
double   equityHWM        = 0.0;
bool     profitFloorLocked= false;
int      tierAnnounced    = 0;           // 0 = tier 1, 2 = tier 2 reached, 3 = tier 3 reached
double   milestones[MAX_MILESTONES];
int      milestonesCount  = 0;
double   lastMilestoneHit = 0.0;         // highest USD withdrawal milestone already alerted
datetime lastBalDealTime  = 0;           // tracks DEAL_TYPE_BALANCE withdrawals so they don't false-trip floor
string   guardPushed      = "";

// Deduplicated journal logging (prevents per-minute log spam on skips/disconnects)
datetime lastEnvLogBar[MAX_SYMS];
string   lastEnvLogMsg[MAX_SYMS];
datetime lastSkipLogBar[MAX_SYMS][LEVELS];
string   lastSkipLogMsg[MAX_SYMS][LEVELS];
datetime htfLogBar[MAX_SYMS][LEVELS][2]; // §86: H4 bar of last HTF filter block logged, per tier and side

//==================================================================
// 3. UTILITIES, VALIDATION & TIME
//==================================================================

// H1: reject zero, negative, EMPTY_VALUE (DBL_MAX), and NaN/Inf
bool ValidPx(const double v)
{
   return v > 0.0 && v != EMPTY_VALUE && MathIsValidNumber(v);
}

bool OrderFilledOK(const uint rc)
{
   return rc == TRADE_RETCODE_DONE || rc == TRADE_RETCODE_DONE_PARTIAL;
}

int SymDigits(const string sym)
{
   int d = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
   return (d >= 0 && d <= 8) ? d : 2;
}

int VolumeDigits(const double step)
{
   if(step <= 0.0) return 2;
   double v = step;
   for(int d = 0; d <= 8; d++)
   {
      if(MathAbs(v - MathRound(v)) < 1e-6) return d;
      v *= 10.0;
   }
   return 2;
}

// M6: floor to step and normalize decimal precision (avoids 10014 INVALID_VOLUME)
double FloorToStep(const double lots, const double step)
{
   if(step <= 0.0) return lots;
   double floored = MathFloor(lots / step + 1e-9) * step;
   return NormalizeDouble(floored, VolumeDigits(step));
}

bool InTester()
{
   return MQLInfoInteger(MQL_TESTER) != 0 || MQLInfoInteger(MQL_OPTIMIZATION) != 0;
}

string GVPrefix()
{
   return "H" + IntegerToString(MAGIC) + "_";
}

// Unix time of the n-th Sunday (n >= 1) of a month, at 00:00.
datetime NthSunday(const int year, const int mon, const int n)
{
   MqlDateTime d;
   ZeroMemory(d);
   d.year = year; d.mon = mon; d.day = 1;
   datetime first = StructToTime(d);
   TimeToStruct(first, d);
   int day = 1 + (7 - d.day_of_week) % 7 + 7 * (n - 1);
   return first + (datetime)((day - 1) * 86400);
}

// US Eastern (New York) time from GMT: EST = GMT-5, EDT = GMT-4.
datetime NewYorkTime()
{
   datetime gmt = TimeGMT();
   MqlDateTime g;
   TimeToStruct(gmt, g);
   datetime dstOn  = NthSunday(g.year, 3, 2)  + 7 * 3600;
   datetime dstOff = NthSunday(g.year, 11, 1) + 6 * 3600;
   bool dst = gmt >= dstOn && gmt < dstOff;
   return gmt - (dst ? 4 : 5) * 3600;
}

string PCTime()
{
   MqlDateTime dt;
   TimeToStruct(NewYorkTime(), dt);
   int h = dt.hour;
   string ampm = (h >= 12) ? "PM" : "AM";
   if(h == 0) h = 12;
   else if(h > 12) h -= 12;
   return IntegerToString(h) + ":" + StringFormat("%02d", dt.min) + " " + ampm;
}

string FormatISO(const datetime t)
{
   MqlDateTime dt;
   TimeToStruct(t, dt);
   return StringFormat("%04d-%02d-%02dT%02d:%02d:%02d", dt.year, dt.mon, dt.day, dt.hour, dt.min, dt.sec);
}

string LevelComment(int lvl, int dir)
{
   return (dir == 1 ? "Exp Buy " : "Exp Sell ") + tfName[lvl + 1];
}

string RevComment(int lvl, int dir)
{
   return (dir == 1 ? "Exp RevBuy " : "Exp RevSell ") + tfName[lvl + 1];
}

int LevelFromComment(const string comm)
{
   for(int l = 0; l < LEVELS; l++)
      if(comm == LevelComment(l, 1) || comm == LevelComment(l, -1)) return l;
   return -1;
}

int RevFromComment(const string comm)
{
   for(int l = 0; l < LEVELS; l++)
      if(comm == RevComment(l, 1) || comm == RevComment(l, -1)) return l;
   return -1;
}

void LogSkipOnce(int s, int lvl, string reason)
{
   datetime barT = iTime(syms[s], tfs[lvl + 1], 0);
   if(barT == lastSkipLogBar[s][lvl] && reason == lastSkipLogMsg[s][lvl]) return;
   lastSkipLogBar[s][lvl] = barT;
   lastSkipLogMsg[s][lvl] = reason;
   Print(PCTime() + " | " + syms[s] + " " + tfName[lvl + 1] + " entry skipped: " + reason);
}

void LogEnvOnce(int s, string reason)
{
   datetime barT = iTime(syms[s], PERIOD_M15, 0);
   if(barT == lastEnvLogBar[s] && reason == lastEnvLogMsg[s]) return;
   lastEnvLogBar[s] = barT;
   lastEnvLogMsg[s] = reason;
   Print(PCTime() + " | " + syms[s] + " trading paused: " + reason);
}

//==================================================================
// 4. TELEGRAM & HEARTBEAT (C4, H6, M7)
//==================================================================

string UrlEncode(const string text)
{
   uchar b[];
   int n = StringToCharArray(text, b, 0, WHOLE_ARRAY, CP_UTF8) - 1;
   string out = "";
   for(int i = 0; i < n; i++)
   {
      uchar c = b[i];
      if((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') ||
         c == '-' || c == '_' || c == '.' || c == '~')
         out += CharToString(c);
      else
         out += StringFormat("%%%02X", (int)c);
   }
   return out;
}

// M7: strip UTF-8 BOM (EF BB BF) if present on first line of telegram.txt
string StripLeadingBOM(string s)
{
   if(StringLen(s) >= 3 &&
      StringGetCharacter(s, 0) == 0xEF &&
      StringGetCharacter(s, 1) == 0xBB &&
      StringGetCharacter(s, 2) == 0xBF)
      return StringSubstr(s, 3);
   if(StringLen(s) >= 1 && StringGetCharacter(s, 0) == 0xFEFF)
      return StringSubstr(s, 1);
   return s;
}

void LoadTelegramConfig()
{
   tgToken = InpTelegramToken;
   tgChat  = InpTelegramChatId;
   StringTrimLeft(tgToken); StringTrimRight(tgToken);
   StringTrimLeft(tgChat);  StringTrimRight(tgChat);
   tgConsecFails  = 0;
   tgBackoffUntil = 0;
   if(MQLInfoInteger(MQL_TESTER) || MQLInfoInteger(MQL_OPTIMIZATION)) return;
   string srcToken = (tgToken != "") ? "input" : "";
   string srcChat  = (tgChat  != "") ? "input" : "";

   if(tgToken == "" || tgChat == "")
   {
      ResetLastError();
      int h = FileOpen(TG_FILE, FILE_READ | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);
      if(h != INVALID_HANDLE)
      {
         bool firstLine = true;
         while(!FileIsEnding(h))
         {
            string line = FileReadString(h);
            if(firstLine) { line = StripLeadingBOM(line); firstLine = false; }
            StringTrimLeft(line); StringTrimRight(line);
            if(line == "" || StringGetCharacter(line, 0) == '#') continue;
            int eq = StringFind(line, "=");
            if(eq <= 0) continue;
            string key = StringSubstr(line, 0, eq);
            string val = StringSubstr(line, eq + 1);
            StringTrimLeft(key); StringTrimRight(key); StringToLower(key);
            StringTrimLeft(val); StringTrimRight(val);
            if(val == "") continue;
            if(key == "token" && tgToken == "")                       { tgToken = val; srcToken = TG_FILE; }
            if((key == "chat_id" || key == "chatid") && tgChat == "") { tgChat  = val; srcChat  = TG_FILE; }
         }
         FileClose(h);
      }
      else
         Print("Telegram config file ", TG_FILE, " not opened (error ", GetLastError(), ")");
   }

   if(tgToken != "" && tgChat != "")
      Print("Telegram: ON (token from ", srcToken, ", chat id from ", srcChat, ")");
   else
      Print("Telegram: OFF - ", (tgToken == "" ? "no token" : "token set"), ", ",
            (tgChat == "" ? "no chat id" : "chat id set"),
            ". Set InpTelegramToken/InpTelegramChatId or MQL5/Files/", TG_FILE,
            " (token=... and chat_id=... lines)");
}

// C4: bounded timeout + failure backoff circuit breaker; never called BEFORE broker orders.
void Telegram(const string msg)
{
   if(tgToken == "" || tgChat == "") return;
   if(MQLInfoInteger(MQL_TESTER) || MQLInfoInteger(MQL_OPTIMIZATION)) return;
   datetime now = TimeGMT();
   if(InpTelegramBackoffMin > 0 && now < tgBackoffUntil) return;

   int timeout = (InpTelegramTimeoutMs > 0) ? InpTelegramTimeoutMs : 2000;
   string url  = "https://api.telegram.org/bot" + tgToken + "/sendMessage";
   string body = "chat_id=" + UrlEncode(tgChat) + "&text=" + UrlEncode(msg);
   char data[];
   char result[];
   StringToCharArray(body, data, 0, StringLen(body));
   string headers = "Content-Type: application/x-www-form-urlencoded\r\n";
   string resHeaders;
   ResetLastError();
   int code = WebRequest("POST", url, headers, timeout, data, result, resHeaders);
   if(code == 200)
   {
      tgConsecFails = 0;
      return;
   }
   tgConsecFails++;
   Print("Telegram send failed (#", tgConsecFails, "): HTTP ", code, ", error ", GetLastError(),
         (code == -1 ? " (allow https://api.telegram.org under Tools > Options > Expert Advisors)" : ""),
         " ", CharArrayToString(result));
   if(InpTelegramBackoffMin > 0 && tgConsecFails >= 3)
   {
      tgBackoffUntil = now + InpTelegramBackoffMin * 60;
      Print("Telegram paused for ", InpTelegramBackoffMin, " min after ", tgConsecFails, " consecutive failures");
   }
}

void NotifyAll(const string msg)
{
   Print(msg);
   SendNotification(msg);
   Telegram(msg);
}

// H6: write a compact liveness file for external VPS health checks (mt5-check.sh)
void WriteHeartbeat(bool force)
{
   if(InpHeartbeatMin <= 0) return;
   if(MQLInfoInteger(MQL_TESTER) || MQLInfoInteger(MQL_OPTIMIZATION)) return;
   datetime now = TimeGMT();
   if(!force && lastHeartbeatTime != 0 && now - lastHeartbeatTime < InpHeartbeatMin * 60) return;
   lastHeartbeatTime = now;

   int openCnt = 0;
   bool anyUnknown = false;
   for(int s = 0; s < symsCount; s++)
   {
      if(symBlockedUnknown[s]) anyUnknown = true;
      for(int l = 0; l < LEVELS; l++)
      {
         if(state[s][l] != 0) openCnt++;
         if(revState[s][l] != 0) openCnt++;
      }
   }

   string fname = "heartbeat_" + IntegerToString(MAGIC) + ".txt";
   int h = FileOpen(fname, FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_SHARE_READ);
   if(h == INVALID_HANDLE) return;
   string body = "utc=" + FormatISO(now) + "\n" +
                 "ny=" + PCTime() + "\n" +
                 "epoch=" + IntegerToString((long)now) + "\n" +
                 "magic=" + IntegerToString(MAGIC) + "\n" +
                 "connected=" + IntegerToString((int)TerminalInfoInteger(TERMINAL_CONNECTED)) + "\n" +
                 "trade_allowed=" + IntegerToString((int)(MQLInfoInteger(MQL_TRADE_ALLOWED) &&
                                                          TerminalInfoInteger(TERMINAL_TRADE_ALLOWED) &&
                                                          AccountInfoInteger(ACCOUNT_TRADE_ALLOWED))) + "\n" +
                 "equity=" + DoubleToString(AccountInfoDouble(ACCOUNT_EQUITY), 2) + "\n" +
                 "open_positions=" + IntegerToString(openCnt) + "\n" +
                 "unknown_blocked=" + IntegerToString(anyUnknown ? 1 : 0) + "\n";
   FileWriteString(h, body);
   FileClose(h);
}

//==================================================================
// 5. INDICATOR HANDLE ACCESSORS & INITIALIZATION (M1)
//==================================================================

// §89: CopyBuffer() in a live EA blocks ~46 s per call on an indicator that cannot calculate
// (too little history); BarsCalculated() answers at once. H4/D1 handles are not filtered.
int ReadyHandle(int h)
{
   if(!InpSkipUnreadyKL || h == INVALID_HANDLE) return h;
   return (BarsCalculated(h) > 0) ? h : INVALID_HANDLE;
}

int KLIchHandle(int s, int i)
{
   switch(i)
   {
      case 0: return ich[s][2];       // M15
      case 1: return ich[s][3];       // M30
      case 2: return ich[s][4];       // H1
      case 3: return ich[s][5];       // H4
      case 4: return ichD1[s];        // D1
      case 5: return ReadyHandle(klIchW1[s]);      // W1
      case 6: return ReadyHandle(klIchMN1[s]);     // MN1
   }
   return INVALID_HANDLE;
}

int KLAtrHandle(int s, int i)
{
   switch(i)
   {
      case 0: return atr[s][1];       // M15
      case 1: return atr[s][2];       // M30
      case 2: return atr[s][3];       // H1
      case 3: return atr[s][4];       // H4
      case 4: return klAtrD1[s];      // D1
      case 5: return ReadyHandle(klAtrW1[s]);      // W1
      case 6: return ReadyHandle(klAtrMN1[s]);     // MN1
   }
   return INVALID_HANDLE;
}

int ParseSymbols(string list)
{
   string parts[];
   int n = StringSplit(list, ',', parts);
   int cnt = 0;
   for(int i = 0; i < n && cnt < MAX_SYMS; i++)
   {
      string sym = parts[i];
      StringTrimLeft(sym);
      StringTrimRight(sym);
      if(StringLen(sym) == 0) continue;
      bool dup = false;
      for(int j = 0; j < cnt; j++)
         if(syms[j] == sym) { dup = true; break; }
      if(dup) continue;
      if(SymbolSelect(sym, true)) syms[cnt++] = sym;
   }
   return cnt;
}

//==================================================================
// 6. PERSISTENCE FOR §75 KEY-LEVEL STATE (H2, M3)
//==================================================================

string KLGVName(int s, int i, int q, string f)
{
   return "KL" + IntegerToString(MAGIC) + "_" + syms[s] + "_" + klName[i] + "_" + klLineName[q] + "_" + f;
}

string KLTierGV(int s, int l, string f)
{
   return GVPrefix() + syms[s] + "_L" + IntegerToString(l) + "_" + f;
}

string KLSymGV(int s, string f)
{
   return GVPrefix() + syms[s] + "_" + f;
}

void KLSaveLine(int s, int i, int q)
{
   if(InTester()) return;
   GlobalVariableSet(KLGVName(s, i, q, "N"),  (double)tchN[s][i][q]);
   GlobalVariableSet(KLGVName(s, i, q, "V"),  tchV[s][i][q]);
   GlobalVariableSet(KLGVName(s, i, q, "U"),  revUsed[s][i][q] ? 1.0 : 0.0);
   GlobalVariableSet(KLGVName(s, i, q, "UV"), revUsedV[s][i][q]);
   GlobalVariableSet(KLGVName(s, i, q, "IN"), tchIn[s][i][q] ? 1.0 : 0.0);   // M3: survive restart mid-touch
}

void KLLoadLine(int s, int i, int q)
{
   if(InTester()) return;
   if(!GlobalVariableCheck(KLGVName(s, i, q, "N"))) return;
   tchN[s][i][q]     = (int)GlobalVariableGet(KLGVName(s, i, q, "N"));
   tchV[s][i][q]     = GlobalVariableGet(KLGVName(s, i, q, "V"));
   revUsed[s][i][q]  = GlobalVariableGet(KLGVName(s, i, q, "U")) > 0.5;
   revUsedV[s][i][q] = GlobalVariableGet(KLGVName(s, i, q, "UV"));
   tchIn[s][i][q]    = GlobalVariableCheck(KLGVName(s, i, q, "IN")) &&
                       (GlobalVariableGet(KLGVName(s, i, q, "IN")) > 0.5);
}

void SaveTierKLState(int s, int l)
{
   if(!InpPersistKLState || InTester()) return;
   GlobalVariableSet(KLTierGV(s, l, "PID"),  (double)posId[s][l]);
   GlobalVariableSet(KLTierGV(s, l, "FLR"),  klFloor[s][l]);
   GlobalVariableSet(KLTierGV(s, l, "TPL"),  tpLine[s][l]);
   GlobalVariableSet(KLTierGV(s, l, "TPI"),  (double)tpLi[s][l]);
   GlobalVariableSet(KLTierGV(s, l, "PB"),   (double)pendBar[s][l]);
   GlobalVariableSet(KLTierGV(s, l, "PLI"),  (double)pendLi[s][l]);
   GlobalVariableSet(KLTierGV(s, l, "PLN"),  pendLine[s][l]);
}

void LoadTierKLState(int s, int l, long currentPid)
{
   if(!InpPersistKLState || InTester()) return;
   if(!GlobalVariableCheck(KLTierGV(s, l, "PID"))) return;
   long savedPid = (long)MathRound(GlobalVariableGet(KLTierGV(s, l, "PID")));
   if(savedPid != currentPid || currentPid == 0) return;
   klFloor[s][l]  = GlobalVariableGet(KLTierGV(s, l, "FLR"));
   tpLine[s][l]   = GlobalVariableGet(KLTierGV(s, l, "TPL"));
   tpLi[s][l]     = (int)MathRound(GlobalVariableGet(KLTierGV(s, l, "TPI")));
   pendBar[s][l]  = (datetime)MathRound(GlobalVariableGet(KLTierGV(s, l, "PB")));
   pendLi[s][l]   = (int)MathRound(GlobalVariableGet(KLTierGV(s, l, "PLI")));
   pendLine[s][l] = GlobalVariableGet(KLTierGV(s, l, "PLN"));
}

void ClearTierKLStateGV(int s, int l)
{
   if(!InpPersistKLState || InTester()) return;
   GlobalVariableDel(KLTierGV(s, l, "PID"));
   GlobalVariableDel(KLTierGV(s, l, "FLR"));
   GlobalVariableDel(KLTierGV(s, l, "TPL"));
   GlobalVariableDel(KLTierGV(s, l, "TPI"));
   GlobalVariableDel(KLTierGV(s, l, "PB"));
   GlobalVariableDel(KLTierGV(s, l, "PLI"));
   GlobalVariableDel(KLTierGV(s, l, "PLN"));
}

void SaveSymKLState(int s)
{
   if(!InpPersistKLState || InTester()) return;
   GlobalVariableSet(KLSymGV(s, "HLD"),  (double)holdUntil[s]);
   GlobalVariableSet(KLSymGV(s, "LDIR"), (double)lockDir[s]);
   GlobalVariableSet(KLSymGV(s, "LTR"),  (double)lockTier[s]);
   GlobalVariableSet(KLSymGV(s, "LLN"),  lockLine[s]);
   GlobalVariableSet(KLSymGV(s, "LLI"),  (double)lockLi[s]);
   GlobalVariableSet(KLSymGV(s, "LBR"),  (double)lockBar[s]);
}

void LoadSymKLState(int s)
{
   if(!InpPersistKLState || InTester()) return;
   if(GlobalVariableCheck(KLSymGV(s, "HLD")))
      holdUntil[s] = (datetime)MathRound(GlobalVariableGet(KLSymGV(s, "HLD")));
   if(GlobalVariableCheck(KLSymGV(s, "LDIR")))
   {
      lockDir[s]  = (int)MathRound(GlobalVariableGet(KLSymGV(s, "LDIR")));
      lockTier[s] = (int)MathRound(GlobalVariableGet(KLSymGV(s, "LTR")));
      lockLine[s] = GlobalVariableGet(KLSymGV(s, "LLN"));
      lockLi[s]   = (int)MathRound(GlobalVariableGet(KLSymGV(s, "LLI")));
      lockBar[s]  = (datetime)MathRound(GlobalVariableGet(KLSymGV(s, "LBR")));
   }
}

void ResetKLMemory(int s, int l, bool clearGV)
{
   klFloor[s][l] = 0.0; tpLine[s][l] = 0.0; tpLi[s][l] = -1; posId[s][l] = 0;
   pendBar[s][l] = 0;   pendLi[s][l] = 0;   pendLine[s][l] = 0.0;
   if(clearGV) ClearTierKLStateGV(s, l);
}

//==================================================================
// 7. POSITION STATE SYNC & PEAK REBUILD (R2, R4, H5)
//==================================================================

// H5: prune closed tickets from unknownLoggedTickets[] so the 64-slot table never saturates
void PruneUnknownLoggedTickets()
{
   int keep = 0;
   for(int i = 0; i < unknownLoggedCount; i++)
   {
      if(PositionSelectByTicket(unknownLoggedTickets[i]))
         unknownLoggedTickets[keep++] = unknownLoggedTickets[i];
   }
   unknownLoggedCount = keep;
}

// H5: alert via Print + SendNotification + Telegram (parent only called Print)
void LogUnknownOnce(ulong ticket, string sym, string comm)
{
   for(int i = 0; i < unknownLoggedCount; i++)
      if(unknownLoggedTickets[i] == ticket) return;
   if(unknownLoggedCount < 64) unknownLoggedTickets[unknownLoggedCount++] = ticket;
   string msg = PCTime() + " | !! " + sym + " position #" + IntegerToString((long)ticket) +
                " carries magic " + IntegerToString(MAGIC) + " but comment \"" + comm +
                "\" names no level — unmanaged; new entries on " + sym + " BLOCKED until closed.";
   NotifyAll(msg);
}

// H5: fold M1 bars from peakFrom[s][l] through the latest closed M1 bar into peakHigh/peakLow
bool FoldM1PeaksSinceEntry(int s, int l, datetime openTime)
{
   datetime startT = (peakFrom[s][l] > 0) ? peakFrom[s][l] : (openTime - (openTime % 60));
   datetime nowT   = TimeCurrent();
   if(startT > nowT) return true;

   MqlRates m1[];
   int nb = CopyRates(syms[s], PERIOD_M1, startT, nowT, m1);
   if(nb <= 0) return false;

   for(int b = 0; b < nb; b++)
   {
      if(m1[b].high > peakHigh[s][l]) peakHigh[s][l] = m1[b].high;
      if(m1[b].low  < peakLow[s][l])  peakLow[s][l]  = m1[b].low;
   }
   // Next scan starts at the last copied bar (re-scans forming bar safely without gaps)
   peakFrom[s][l] = m1[nb - 1].time;
   return true;
}

// Rebuild per-level state from live positions. Retries R4 peak rebuild if history wasn't ready in OnInit.
void SyncStateFromPositions()
{
   bool hasPos[MAX_SYMS][LEVELS];
   for(int s = 0; s < symsCount; s++)
   {
      symBlockedUnknown[s] = false;
      for(int l = 0; l < LEVELS; l++)
      {
         state[s][l]    = 0;
         hasPos[s][l]   = false;
         revState[s][l] = 0;
      }
   }

   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(!PositionSelectByTicket(ticket)) continue;

      string sym   = PositionGetString(POSITION_SYMBOL);
      int    magic = (int)PositionGetInteger(POSITION_MAGIC);
      int    type  = (int)PositionGetInteger(POSITION_TYPE);
      string comm  = PositionGetString(POSITION_COMMENT);
      if(magic != MAGIC) continue;

      int dir = (type == POSITION_TYPE_BUY) ? 1 : -1;

      for(int s = 0; s < symsCount; s++)
      {
         if(syms[s] != sym) continue;

         int lvlMatch = LevelFromComment(comm);
         if(lvlMatch < 0)
         {
            int revMatch = RevFromComment(comm);
            if(revMatch >= 0)
            {
               revState[s][revMatch] = dir;
               break;
            }
            symBlockedUnknown[s] = true;
            LogUnknownOnce(ticket, sym, comm);
            break;
         }

         state[s][lvlMatch]  = dir;
         hasPos[s][lvlMatch] = true;
         long pid            = PositionGetInteger(POSITION_IDENTIFIER);
         posId[s][lvlMatch]  = pid;
         datetime openTime   = (datetime)PositionGetInteger(POSITION_TIME);

         if(entryPrice[s][lvlMatch] == 0.0)
         {
            entryPrice[s][lvlMatch] = PositionGetDouble(POSITION_PRICE_OPEN);
            peakHigh[s][lvlMatch]   = entryPrice[s][lvlMatch];
            peakLow[s][lvlMatch]    = entryPrice[s][lvlMatch];
            peakRebuilt[s][lvlMatch]= false;
            peakFrom[s][lvlMatch]   = openTime - (openTime % 60);
            LoadTierKLState(s, lvlMatch, pid);
         }

         // H5: retry R4 peak rebuild on subsequent ticks if cold-start CopyRates failed in OnInit
         if(!peakRebuilt[s][lvlMatch])
         {
            if(InpPeakSinceEntry)
            {
               if(FoldM1PeaksSinceEntry(s, lvlMatch, openTime))
                  peakRebuilt[s][lvlMatch] = true;
            }
            else
            {
               MqlRates hist[];
               int nb = CopyRates(sym, tfs[lvlMatch + 1], openTime, TimeCurrent(), hist);
               if(nb > 0)
               {
                  for(int b = 0; b < nb; b++)
                  {
                     if(hist[b].high > peakHigh[s][lvlMatch]) peakHigh[s][lvlMatch] = hist[b].high;
                     if(hist[b].low  < peakLow[s][lvlMatch])  peakLow[s][lvlMatch]  = hist[b].low;
                  }
                  peakRebuilt[s][lvlMatch] = true;
               }
            }
         }

         // §75 fallback if klFloor was not restored from GV
         if(klFloor[s][lvlMatch] == 0.0)
         {
            double fa[1];
            if(CopyBuffer(atr[s][lvlMatch], 0, 1, 1, fa) > 0 && ValidPx(fa[0]))
            {
               klFloor[s][lvlMatch] = entryPrice[s][lvlMatch] + dir * InpKLFloorATR * fa[0];
               SaveTierKLState(s, lvlMatch);
            }
         }
         break;
      }
   }

   for(int s = 0; s < symsCount; s++)
   {
      for(int l = 0; l < LEVELS; l++)
      {
         if(!hasPos[s][l])
         {
            bool hadMemory = (entryPrice[s][l] != 0.0 || posId[s][l] != 0);
            entryPrice[s][l]   = 0.0;
            peakHigh[s][l]     = 0.0;
            peakLow[s][l]      = 0.0;
            peakRebuilt[s][l]  = false;
            peakFrom[s][l]     = 0;
            beMoved[s][l]      = false;
            exitNotified[s][l] = false;
            ResetKLMemory(s, l, hadMemory);
         }
      }
   }
   PruneUnknownLoggedTickets();
}

//==================================================================
// 7b. CLOSE ALERTS WITH THE DOLLAR RESULT (§98)
//==================================================================

string MoneyText(const double v)
{
   return (v < 0.0 ? "-$" : "+$") + DoubleToString(MathAbs(v), 2);
}

// Net result of a closed position: profit + swap + commission + fee of all its deals.
// False while the history does not yet hold deals that close its full volume.
// Leaves the position's deals selected in the history.
bool PositionResult(const long pid, double &net, ulong &lastOut)
{
   net = 0.0; lastOut = 0;
   if(pid == 0 || !HistorySelectByPosition(pid)) return false;
   double volIn = 0.0, volOut = 0.0;
   for(int i = 0; i < HistoryDealsTotal(); i++)
   {
      ulong d = HistoryDealGetTicket(i);
      if(d == 0) continue;
      net += HistoryDealGetDouble(d, DEAL_PROFIT) + HistoryDealGetDouble(d, DEAL_SWAP) +
             HistoryDealGetDouble(d, DEAL_COMMISSION) + HistoryDealGetDouble(d, DEAL_FEE);
      long entry = HistoryDealGetInteger(d, DEAL_ENTRY);
      if(entry == DEAL_ENTRY_IN) volIn += HistoryDealGetDouble(d, DEAL_VOLUME);
      if(entry == DEAL_ENTRY_OUT || entry == DEAL_ENTRY_OUT_BY)
      {
         volOut += HistoryDealGetDouble(d, DEAL_VOLUME);
         lastOut = d;
      }
   }
   return lastOut != 0 && volOut >= volIn - 1e-8;
}

int TrackedIndex(const long pid)
{
   for(int i = 0; i < trkCount; i++)
      if(trkPid[i] == pid) return i;
   return -1;
}

// Call once a position's close has been alerted, so it is not reported again
void Untrack(const long pid)
{
   int i = TrackedIndex(pid);
   if(i < 0) return;
   trkCount--;
   trkPid[i]  = trkPid[trkCount];
   trkName[i] = trkName[trkCount];
   trkGone[i] = trkGone[trkCount];
}

// " | P/L +$12.34" for the positions in closedPids[], which the EA has just closed. The
// closing deal can reach the history slightly after the close returns, so wait for it, 0.5 s
// at most in total. If it is later still, the position stays tracked and
// ReportOtherCloses() sends the amount on a later pass.
string ClosedResultText()
{
   double total = 0.0;
   bool   known = (closedCount > 0);
   int    waits = InTester() ? 0 : 10;
   for(int i = 0; i < closedCount; i++)
   {
      double net; ulong d;
      bool ok = PositionResult(closedPids[i], net, d);
      while(!ok && waits > 0)
      {
         Sleep(50);
         waits--;
         ok = PositionResult(closedPids[i], net, d);
      }
      if(!ok) { known = false; continue; }
      total += net;
      Untrack(closedPids[i]);
   }
   return known ? " | P/L " + MoneyText(total) : " | P/L to follow";
}

string ClosedResultText(const long pid)
{
   closedPids[0] = pid;
   closedCount   = 1;
   return ClosedResultText();
}

void TrackOpenPositions()
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(!PositionSelectByTicket(ticket)) continue;
      if((int)PositionGetInteger(POSITION_MAGIC) != MAGIC) continue;
      long pid = PositionGetInteger(POSITION_IDENTIFIER);
      if(TrackedIndex(pid) >= 0 || trkCount >= MAX_TRACKED) continue;

      string comm = PositionGetString(POSITION_COMMENT);
      int    lvl  = LevelFromComment(comm);
      int    rev  = RevFromComment(comm);
      string side = ((int)PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY) ? "Long" : "Short";
      trkPid[trkCount]  = pid;
      trkName[trkCount] = PositionGetString(POSITION_SYMBOL) + " " + side + " " +
                          (lvl >= 0 ? tfName[lvl + 1] :
                           rev >= 0 ? "reversal " + tfName[rev + 1] : "#" + IntegerToString((long)ticket));
      trkGone[trkCount] = 0;
      trkCount++;
   }
}

bool PositionOpen(const long pid)
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(PositionSelectByTicket(ticket) && PositionGetInteger(POSITION_IDENTIFIER) == pid) return true;
   }
   return false;
}

string CloseReasonText(const long reason)
{
   if(reason == DEAL_REASON_SL) return "stop loss hit";
   if(reason == DEAL_REASON_TP) return "take profit hit";
   if(reason == DEAL_REASON_SO) return "margin stop-out";
   if(reason == DEAL_REASON_CLIENT || reason == DEAL_REASON_MOBILE || reason == DEAL_REASON_WEB)
      return "closed by hand";
   if(reason == DEAL_REASON_EXPERT) return "closed by an EA";
   return "closed by the broker";
}

// Alert every tracked position that has closed without an alert so far. Runs at the end of
// a pass, so a slow Telegram call cannot delay an order.
void ReportOtherCloses()
{
   for(int i = trkCount - 1; i >= 0; i--)
   {
      long pid = trkPid[i];
      if(PositionOpen(pid)) continue;
      double net; ulong d;
      string msg = PCTime() + " | Close " + trkName[i];
      if(PositionResult(pid, net, d))
      {
         string sym = HistoryDealGetString(d, DEAL_SYMBOL);
         msg += " (" + CloseReasonText(HistoryDealGetInteger(d, DEAL_REASON)) + " @ " +
                DoubleToString(HistoryDealGetDouble(d, DEAL_PRICE), SymDigits(sym)) + ") | P/L " + MoneyText(net);
      }
      else if(++trkGone[i] < 5) continue;   // look again on the next passes
      else msg += " (closing deal not found in history)";
      Untrack(pid);
      NotifyAll(msg);
   }
}

//==================================================================
// 8. ALIGNMENT, BIAS & SIGNAL CACHING (H1, M2, L1)
//==================================================================

// Shared alignment helper for both stack TFs and D1 (replaces duplicated CheckAlign + DailyAlign)
int AlignOn(const string sym, ENUM_TIMEFRAMES tf, int handle)
{
   if(handle == INVALID_HANDLE) return 0;
   int sh      = 1;
   int chShift = sh + Kijun;

   MqlRates rt[];
   if(CopyRates(sym, tf, 0, chShift + 1, rt) <= chShift) return 0;
   ArraySetAsSeries(rt, true);

   double tenkan[1], kijun[1], senA[1], senB[1];
   if(CopyBuffer(handle, 0, sh, 1, tenkan) <= 0 || !ValidPx(tenkan[0])) return 0;
   if(CopyBuffer(handle, 1, sh, 1, kijun)  <= 0 || !ValidPx(kijun[0]))  return 0;
   if(CopyBuffer(handle, 2, sh, 1, senA)   <= 0 || !ValidPx(senA[0]))   return 0;
   if(CopyBuffer(handle, 3, sh, 1, senB)   <= 0 || !ValidPx(senB[0]))   return 0;

   double closeP = rt[sh].close;
   double cHi    = MathMax(senA[0], senB[0]);
   double cLo    = MathMin(senA[0], senB[0]);

   bool above = closeP > tenkan[0] && closeP > kijun[0] && closeP > cHi;
   bool below = closeP < tenkan[0] && closeP < kijun[0] && closeP < cLo;
   if(!above && !below) return 0;

   double tenkan_ch[1], kijun_ch[1], senA_ch[1], senB_ch[1];
   if(CopyBuffer(handle, 0, chShift, 1, tenkan_ch) <= 0 || !ValidPx(tenkan_ch[0])) return 0;
   if(CopyBuffer(handle, 1, chShift, 1, kijun_ch)  <= 0 || !ValidPx(kijun_ch[0]))  return 0;
   if(CopyBuffer(handle, 2, chShift, 1, senA_ch)   <= 0 || !ValidPx(senA_ch[0]))   return 0;
   if(CopyBuffer(handle, 3, chShift, 1, senB_ch)   <= 0 || !ValidPx(senB_ch[0]))   return 0;

   double chik = closeP;
   double cHiC = MathMax(senA_ch[0], senB_ch[0]);
   double cLoC = MathMin(senA_ch[0], senB_ch[0]);

   if(above && chik > rt[chShift].high &&
      chik > tenkan_ch[0] && chik > kijun_ch[0] && chik > cHiC) return  1;

   if(below && chik < rt[chShift].low &&
      chik < tenkan_ch[0] && chik < kijun_ch[0] && chik < cLoC) return -1;

   return 0;
}

void ResetBarCache(int s)
{
   for(int t = 0; t < TFS; t++) barAlign[t] = -2;
   barD1Align = -2;
   bool needKL = InpKLTP || InpRevEnabled;
   int startI  = (int)InpKLMinTF;
   for(int i = 0; i < KLN; i++)
   {
      int h = (needKL && i >= startI) ? KLIchHandle(s, i) : INVALID_HANDLE;
      for(int q = 0; q < 4; q++)
      {
         barKLValid[i][q] = false;
         barKLLine[i][q]  = 0.0;
         if(h == INVALID_HANDLE) continue;
         double b[1];
         if(CopyBuffer(h, q, 1, 1, b) > 0 && ValidPx(b[0]))
         {
            barKLLine[i][q]  = b[0];
            barKLValid[i][q] = true;
         }
      }
   }
}

int CheckAlignCached(int s, int tfIdx)
{
   if(barAlign[tfIdx] == -2)
      barAlign[tfIdx] = AlignOn(syms[s], tfs[tfIdx], ich[s][tfIdx]);
   return barAlign[tfIdx];
}

int DailyAlignCached(int s)
{
   if(barD1Align == -2)
      barD1Align = AlignOn(syms[s], PERIOD_D1, ichD1[s]);
   return barD1Align;
}

int ChainAligned(int s, int topIdx)
{
   int dir = CheckAlignCached(s, 0);
   if(dir == 0) return 0;
   for(int t = 1; t <= topIdx; t++)
      if(CheckAlignCached(s, t) != dir) return 0;
   return dir;
}

// H1: ValidPx guards on cloud bias checks
bool CloudBiasOK(int s, int tfIdx, int dir)
{
   double aNow[1], bNow[1], aFar[1], bFar[1];
   if(CopyBuffer(ich[s][tfIdx], 2, 1,         1, aNow) <= 0 || !ValidPx(aNow[0])) return false;
   if(CopyBuffer(ich[s][tfIdx], 3, 1,         1, bNow) <= 0 || !ValidPx(bNow[0])) return false;
   if(CopyBuffer(ich[s][tfIdx], 2, 1 - Kijun, 1, aFar) <= 0 || !ValidPx(aFar[0])) return false;
   if(CopyBuffer(ich[s][tfIdx], 3, 1 - Kijun, 1, bFar) <= 0 || !ValidPx(bFar[0])) return false;

   if(dir == 1) return aNow[0] > bNow[0] && aFar[0] > bFar[0];
   return aNow[0] < bNow[0] && aFar[0] < bFar[0];
}

bool CloudBiasFarOK(int s, int tfIdx, int dir)
{
   double aFar[1], bFar[1];
   if(CopyBuffer(ich[s][tfIdx], 2, 1 - Kijun, 1, aFar) <= 0 || !ValidPx(aFar[0])) return false;
   if(CopyBuffer(ich[s][tfIdx], 3, 1 - Kijun, 1, bFar) <= 0 || !ValidPx(bFar[0])) return false;

   if(dir == 1) return aFar[0] > bFar[0];
   return aFar[0] < bFar[0];
}

bool LevelCloudBiasOK(int s, int lvl, int dir)
{
   if(!CloudBiasFarOK(s, lvl + 1, dir)) return false;
   if(lvl == 0) return CloudBiasOK(s, 0, dir);
   return CloudBiasFarOK(s, lvl, dir);
}

bool H1BiasOK(int s, int dir)
{
   if(CheckAlignCached(s, IDX_H1) != dir) return false;
   if(InpH1BiasCloudCheck && !CloudBiasFarOK(s, IDX_H1, dir)) return false;
   return true;
}

bool H1BiasTier(int lvl)
{
   if(InpH1BiasMode == H1BIAS_OFF) return false;
   if(lvl >= LEVELS - 1)           return false;
   return lvl <= (int)InpH1BiasMaxTier;
}

bool EntryBiasOK(int s, int lvl, int dir, string &via)
{
   via = "--";
   if(!InpH4Bias)
   {
      if(!H1BiasTier(lvl)) return true;
      if(!H1BiasOK(s, dir)) return false;
      via = "H1";
      return true;
   }

   int h4 = CheckAlignCached(s, IDX_H4);
   if(h4 == dir) { via = "H4"; return true; }

   if(!H1BiasTier(lvl)) return false;
   if(h4 != 0 && InpH1BiasMode != H1BIAS_ALWAYS) return false;
   if(!H1BiasOK(s, dir)) return false;

   via = (h4 == 0) ? "H1" : "H1x";
   return true;
}

// H1: ValidPx guard prevents EMPTY_VALUE (DBL_MAX) phantom long exits
bool InCloudTouch(int s, int tfIdx, int dir)
{
   double senA[1], senB[1];
   if(CopyBuffer(ich[s][tfIdx], 2, 1, 1, senA) <= 0 || !ValidPx(senA[0])) return false;
   if(CopyBuffer(ich[s][tfIdx], 3, 1, 1, senB) <= 0 || !ValidPx(senB[0])) return false;

   if(dir == 1)
   {
      double bid = SymbolInfoDouble(syms[s], SYMBOL_BID);
      return ValidPx(bid) && bid <= MathMax(senA[0], senB[0]);
   }
   if(dir == -1)
   {
      double ask = SymbolInfoDouble(syms[s], SYMBOL_ASK);
      return ValidPx(ask) && ask >= MathMin(senA[0], senB[0]);
   }
   return false;
}

int RejectionCandle(int s, int tfIdx)
{
   int need = 2 + InpRejSwingBars;
   MqlRates r[];
   if(CopyRates(syms[s], tfs[tfIdx], 0, need, r) < need) return 0;
   ArraySetAsSeries(r, true);

   double o1 = r[1].open, c1 = r[1].close, h1 = r[1].high, l1 = r[1].low;
   double swingHi = r[2].high, swingLo = r[2].low;
   for(int i = 3; i < need; i++)
   {
      if(r[i].high > swingHi) swingHi = r[i].high;
      if(r[i].low  < swingLo) swingLo = r[i].low;
   }

   double range = h1 - l1;
   if(range <= 0.0) return 0;

   if(c1 < o1 && h1 > swingHi)
   {
      if((h1 - o1) >= InpRejWickPct * range && (c1 - l1) <= InpRejClosePct * range)
         return -1;
   }
   if(c1 > o1 && l1 < swingLo)
   {
      if((o1 - l1) >= InpRejWickPct * range && (h1 - c1) <= InpRejClosePct * range)
         return 1;
   }
   return 0;
}

// §86 HTF loss filters (ValidPx-hardened so unwarmed/EMPTY_VALUE buffers never fabricate blocks).
string HTFLossBlock(int s, int lvl, int dir)
{
   double bid = SymbolInfoDouble(syms[s], SYMBOL_BID);
   if(!ValidPx(bid)) return "";

   bool cloudGap = InpHTFH4CloudGap && lvl <= InpHTFH4CloudMaxTier;
   bool stretch  = InpHTFStretchCap && lvl >= InpHTFStretchMinTier;
   if(cloudGap || stretch)
   {
      double a4[1], kj[1], sa[1], sb[1];
      int hAtr4 = KLAtrHandle(s, KL_H4);
      if(hAtr4 != INVALID_HANDLE && CopyBuffer(hAtr4, 0, 1, 1, a4) > 0 && ValidPx(a4[0]))
      {
         if(cloudGap &&
            CopyBuffer(ich[s][IDX_H4], 2, 1, 1, sa) > 0 && ValidPx(sa[0]) &&
            CopyBuffer(ich[s][IDX_H4], 3, 1, 1, sb) > 0 && ValidPx(sb[0]))
         {
            double edge = (dir == 1) ? MathMax(sa[0], sb[0]) : MathMin(sa[0], sb[0]);
            double gap  = dir * (bid - edge) / a4[0];
            if(gap <= InpHTFH4CloudGapATR)
               return StringFormat("H4 cloud gap %.2f ATR(H4) <= %.2f", gap, InpHTFH4CloudGapATR);
         }
         if(stretch && CopyBuffer(ich[s][IDX_H4], 1, 1, 1, kj) > 0 && ValidPx(kj[0]))
         {
            double st = dir * (bid - kj[0]) / a4[0];
            if(st > InpHTFStretchATR)
               return StringFormat("stretched %.2f ATR(H4) beyond H4 kijun > %.2f", st, InpHTFStretchATR);
         }
      }
   }

   if((InpHTFD1Tenkan || InpHTFD1Cloud) && lvl <= InpHTFD1MaxTier)
   {
      double ad[1], tk[1], sa[1], sb[1];
      int hAtrD = KLAtrHandle(s, KL_D1);
      if(hAtrD != INVALID_HANDLE && CopyBuffer(hAtrD, 0, 1, 1, ad) > 0 && ValidPx(ad[0]))
      {
         if(InpHTFD1Tenkan && CopyBuffer(ichD1[s], 0, 1, 1, tk) > 0 && ValidPx(tk[0]))
         {
            double d = dir * (bid - tk[0]) / ad[0];
            if(d < InpHTFD1TenkanATR)
               return StringFormat("D1 tenkan gap %.2f ATR(D1) < %.2f", d, InpHTFD1TenkanATR);
         }
         if(InpHTFD1Cloud &&
            CopyBuffer(ichD1[s], 2, 1, 1, sa) > 0 && ValidPx(sa[0]) &&
            CopyBuffer(ichD1[s], 3, 1, 1, sb) > 0 && ValidPx(sb[0]))
         {
            double edge = (dir == 1) ? MathMax(sa[0], sb[0]) : MathMin(sa[0], sb[0]);
            double d = dir * (bid - edge) / ad[0];
            if(d < -InpHTFD1CloudATR)
               return StringFormat("%.2f ATR(D1) on wrong side of D1 cloud", -d);
         }
      }
   }
   return "";
}

void HTFLogBlock(int s, int lvl, int dir, string why)
{
   datetime b = iTime(syms[s], PERIOD_H4, 0);
   if(b <= 0) return;
   int side = (dir == 1) ? 0 : 1;
   if(htfLogBar[s][lvl][side] == b) return;
   htfLogBar[s][lvl][side] = b;
   Print(PCTime() + " | " + syms[s] + " " + tfName[lvl + 1] + (dir == 1 ? " buy" : " sell") +
         " blocked (§86): " + why);
}

//==================================================================
// 9. RISK SIZING & ACCOUNT GUARDS (C2, M4, M6)
//==================================================================

double MoneyPerLot(const string sym, const double dist)
{
   if(dist <= 0.0) return 0.0;
   double tickValue = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE);
   double tickSize  = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE);
   if(tickValue <= 0.0 || tickSize <= 0.0) return 0.0;
   return (dist / tickSize) * tickValue;
}

double BandRiskPct(int lvl)
{
   double eq    = AccountInfoDouble(ACCOUNT_EQUITY);
   // #1 One-way HWM tier ratchet: once equityHWM crosses Tier2At/Tier3At, risk never snaps back up on drawdown
   double refEq = (InpTierRatchetHWM && equityHWM > eq) ? equityHWM : eq;
   bool t3 = (refEq >= InpRiskTier3At);
   bool t2 = (refEq >= InpRiskTier2At);
   switch(lvl)
   {
      case 0: return t3 ? InpRiskPctM5_T3  : t2 ? InpRiskPctM5_T2  : InpRiskPctM5;
      case 1: return t3 ? InpRiskPctM15_T3 : t2 ? InpRiskPctM15_T2 : InpRiskPctM15;
      case 2: return t3 ? InpRiskPctM30_T3 : t2 ? InpRiskPctM30_T2 : InpRiskPctM30;
      case 3: return t3 ? InpRiskPctH1_T3  : t2 ? InpRiskPctH1_T2  : InpRiskPctH1;
      case 4: return t3 ? InpRiskPctH4_T3  : t2 ? InpRiskPctH4_T2  : InpRiskPctH4;
   }
   return 0.0;
}

// #2 Active milestone profit floor:
//   - HWM >= Tier2At ($7k): max(InpFloorAtTier2, HWM x (1 - InpFloorTrailTier2Pct/100))
//   - HWM >= Tier3At ($13k): tightens to max(above, InpFloorAtTier3, HWM x (1 - InpFloorTrailPct/100))
double ActiveProfitFloor()
{
   if(!InpProfitFloorEnabled || equityHWM <= 0.0) return 0.0;
   double fl = 0.0;
   if(equityHWM >= InpRiskTier2At)
   {
      if(InpFloorAtTier2 > 0.0)       fl = MathMax(fl, InpFloorAtTier2);
      if(InpFloorTrailTier2Pct > 0.0) fl = MathMax(fl, equityHWM * (1.0 - InpFloorTrailTier2Pct / 100.0));
   }
   if(equityHWM >= InpRiskTier3At)
   {
      if(InpFloorAtTier3 > 0.0)  fl = MathMax(fl, InpFloorAtTier3);
      if(InpFloorTrailPct > 0.0) fl = MathMax(fl, equityHWM * (1.0 - InpFloorTrailPct / 100.0));
   }
   return fl;
}

int ParseMilestones(string list)
{
   string parts[];
   int n = StringSplit(list, ',', parts);
   int cnt = 0;
   for(int i = 0; i < n && cnt < MAX_MILESTONES; i++)
   {
      string p = parts[i];
      StringTrimLeft(p); StringTrimRight(p);
      double v = StringToDouble(p);
      if(v > 0.0) milestones[cnt++] = v;
   }
   // Simple ascending sort so alerts fire in order
   for(int i = 0; i < cnt; i++)
      for(int j = i + 1; j < cnt; j++)
         if(milestones[j] < milestones[i]) { double tmp = milestones[i]; milestones[i] = milestones[j]; milestones[j] = tmp; }
   return cnt;
}

// Detect manual broker withdrawals (DEAL_TYPE_BALANCE < 0) in live trading and adjust equityHWM
// down by the withdrawn cash so your own withdrawal never false-triggers the profit-floor lock.
void SyncWithdrawalsToHWM(double eqNow)
{
   if(InTester() || equityHWM <= 0.0) return;
   datetime now = TimeCurrent();
   if(lastBalDealTime == 0) { lastBalDealTime = now; return; }
   if(!HistorySelect(lastBalDealTime, now + 60)) return;

   double withdrawn = 0.0;
   datetime newest  = lastBalDealTime;
   for(int i = 0; i < HistoryDealsTotal(); i++)
   {
      ulong d = HistoryDealGetTicket(i);
      if(d == 0) continue;
      datetime dt = (datetime)HistoryDealGetInteger(d, DEAL_TIME);
      if(dt <= lastBalDealTime) continue;
      if((int)HistoryDealGetInteger(d, DEAL_TYPE) == DEAL_TYPE_BALANCE)
      {
         double amt = HistoryDealGetDouble(d, DEAL_PROFIT);
         if(amt < 0.0) withdrawn += (-amt);
         if(dt > newest) newest = dt;
      }
   }
   if(newest > lastBalDealTime)
   {
      lastBalDealTime = newest;
      GlobalVariableSet(GVPrefix() + "BAL_T", (double)lastBalDealTime);
   }
   if(withdrawn > 0.0)
   {
      equityHWM = MathMax(eqNow, equityHWM - withdrawn);
      GlobalVariableSet(GVPrefix() + "HWM", equityHWM);
      double fl = ActiveProfitFloor();
      NotifyAll(PCTime() + " | Withdrawal of $" + DoubleToString(withdrawn, 2) +
                " detected — HWM adjusted to $" + DoubleToString(equityHWM, 2) +
                (fl > 0.0 ? " (floor $" + DoubleToString(fl, 0) + ")" : " (no floor active)"));
   }
}

void CheckWithdrawalMilestones(double eqNow)
{
   if(milestonesCount <= 0) return;
   double crossed = 0.0;
   for(int i = 0; i < milestonesCount; i++)
      if(eqNow >= milestones[i] && milestones[i] > lastMilestoneHit)
         crossed = milestones[i];
   if(crossed <= 0.0) return;

   lastMilestoneHit = crossed;
   if(!InTester()) GlobalVariableSet(GVPrefix() + "MSTONE", lastMilestoneHit);
   double fl = ActiveProfitFloor();
   string suggest = (InpWithdrawSuggestPct > 0.0)
                    ? " Bank ~$" + DoubleToString(eqNow * InpWithdrawSuggestPct / 100.0, 0) +
                      " (" + DoubleToString(InpWithdrawSuggestPct, 0) + "%) and keep trading on house money!"
                    : " Bank profits now and keep trading on house money!";
   string flNote  = (fl > 0.0) ? " | floor $" + DoubleToString(fl, 0) : "";
   NotifyAll(PCTime() + " | STRONG RECOMMENDATION — WITHDRAW NOW: Milestone $" + DoubleToString(crossed, 0) +
             " reached (equity $" + DoubleToString(eqNow, 2) + ")." + suggest + flNote);
}

double DrawdownFactor()
{
   if(InpDDRiskAtPct <= 0.0 || equityHWM <= 0.0) return 1.0;
   double eq = AccountInfoDouble(ACCOUNT_EQUITY);
   return (eq <= equityHWM * (1.0 - InpDDRiskAtPct / 100.0)) ? InpDDRiskFactor : 1.0;
}

double LevelRiskPct(int lvl)
{
   return BandRiskPct(lvl) * InpRiskScale * DrawdownFactor();
}

// C2: size on max(ATR x InpRiskATRMult, distance to tier cloud edge), capped at disaster SL
double SizingDist(int s, int lvl, int dir)
{
   double a[1];
   if(CopyBuffer(atr[s][lvl], 0, 1, 1, a) <= 0 || !ValidPx(a[0])) return 0.0;
   double base = a[0] * InpRiskATRMult;
   if(!InpSizeOnCloudDist) return base;

   double dist = base;
   double senA[1], senB[1];
   if(CopyBuffer(ich[s][lvl + 1], 2, 1, 1, senA) > 0 && ValidPx(senA[0]) &&
      CopyBuffer(ich[s][lvl + 1], 3, 1, 1, senB) > 0 && ValidPx(senB[0]))
   {
      double toCloud = (dir == 1)
         ? SymbolInfoDouble(syms[s], SYMBOL_ASK) - MathMax(senA[0], senB[0])
         : MathMin(senA[0], senB[0]) - SymbolInfoDouble(syms[s], SYMBOL_BID);
      if(toCloud > dist) dist = toCloud;
   }
   if(InpDisasterStopEnabled)
      dist = MathMax(base, MathMin(dist, a[0] * InpDisasterATRMult));
   return dist;
}

// Sum of hard-stop risk across open positions of this EA on symbol that remain open beside a new order.
// For trend entries (forReversal = false), tiers strictly below 'lvl' are excluded because supersede closes them.
double OpenRiskMoney(int s, int lvl, bool forReversal)
{
   string sym = syms[s];
   double total = 0.0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(!PositionSelectByTicket(ticket)) continue;
      if(PositionGetString(POSITION_SYMBOL) != sym) continue;
      if((int)PositionGetInteger(POSITION_MAGIC) != MAGIC) continue;

      string comm = PositionGetString(POSITION_COMMENT);
      int l = LevelFromComment(comm);
      if(!forReversal && l >= 0 && l < lvl) continue;   // smaller tiers will be superseded

      double sl  = PositionGetDouble(POSITION_SL);
      double cur = PositionGetDouble(POSITION_PRICE_CURRENT);
      double vol = PositionGetDouble(POSITION_VOLUME);
      int    dir = ((int)PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY) ? 1 : -1;

      double dist = 0.0;
      if(sl > 0.0)
         dist = MathMax(0.0, (cur - sl) * dir);
      else if(l >= 0)
      {
         double a[1];
         if(CopyBuffer(atr[s][l], 0, 1, 1, a) > 0 && ValidPx(a[0]))
            dist = a[0] * InpDisasterATRMult;
      }
      total += MoneyPerLot(sym, dist) * vol;
   }
   return total;
}

// Returns 0.0 when the tier should be skipped (reason in 'why').
double RiskLots(int s, int lvl, int dir, string &why)
{
   why = "";
   string sym      = syms[s];
   double fallback = InpSkipOnNoSizing ? 0.0 : InpFixedLots;

   double riskPct = LevelRiskPct(lvl);
   if(riskPct <= 0.0) { why = "risk % is 0"; return fallback; }

   double stopDist = SizingDist(s, lvl, dir);
   if(stopDist <= 0.0) { why = "ATR unreadable"; return fallback; }

   double moneyPerLot = MoneyPerLot(sym, stopDist);
   if(moneyPerLot <= 0.0) { why = "tick value unreadable"; return fallback; }

   double equity    = AccountInfoDouble(ACCOUNT_EQUITY);
   if(equity <= 0.0) { why = "equity <= 0"; return 0.0; }
   double riskMoney = equity * (riskPct / 100.0);
   double lots      = riskMoney / moneyPerLot;

   double lotStep = SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP);
   double lotMin  = SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN);
   double lotMax  = SymbolInfoDouble(sym, SYMBOL_VOLUME_MAX);
   lots = FloorToStep(lots, lotStep);
   lots = MathMax(lotMin, MathMin(lotMax, lots));

   // C2: cap total open hard-SL risk on the symbol
   if(InpMaxOpenRiskPct > 0.0)
   {
      double a[1];
      if(CopyBuffer(atr[s][lvl], 0, 1, 1, a) <= 0 || !ValidPx(a[0])) { why = "ATR unreadable for cap"; return 0.0; }
      double hardDist     = InpDisasterStopEnabled ? a[0] * InpDisasterATRMult : stopDist;
      double perLotAtStop = MoneyPerLot(sym, hardDist);
      double room         = equity * (InpMaxOpenRiskPct / 100.0) - OpenRiskMoney(s, lvl, false);
      double maxLots      = (perLotAtStop > 0.0 && room > 0.0) ? FloorToStep(room / perLotAtStop, lotStep) : 0.0;
      if(maxLots < lotMin)
      {
         why = "open-risk cap " + DoubleToString(InpMaxOpenRiskPct, 0) + "% leaves no room for min lot";
         return 0.0;
      }
      if(lots > maxLots) lots = maxLots;
   }

   lots = FloorToStep(lots, lotStep);
   if(lots < lotMin) { why = "computed lots below broker min"; return fallback; }
   return lots;
}

// C2: returns false when InpMarginSkip is on and even lotMin exceeds free-margin budget
bool CapLotsToMargin(const string sym, bool isBuy, double &lots)
{
   if(lots <= 0.0) return false;
   double price = isBuy ? SymbolInfoDouble(sym, SYMBOL_ASK) : SymbolInfoDouble(sym, SYMBOL_BID);
   if(!ValidPx(price)) return false;
   double marginOne = 0.0;
   if(!OrderCalcMargin(isBuy ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, sym, lots, price, marginOne))
      return !InpMarginSkip;
   if(marginOne <= 0.0) return true;

   double freeMargin = AccountInfoDouble(ACCOUNT_MARGIN_FREE);
   double budget     = freeMargin * (InpMarginUsePct / 100.0);
   double lotStep    = SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP);
   double lotMin     = SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN);
   double maxLots    = (budget > 0.0) ? FloorToStep(budget * lots / marginOne, lotStep) : 0.0;
   if(maxLots < lotMin)
   {
      if(InpMarginSkip) return false;
      lots = lotMin;
      return true;
   }
   if(lots > maxLots) lots = maxLots;
   lots = FloorToStep(lots, lotStep);
   return lots >= lotMin;
}

double PeriodStartEquity(string gv, double equityNow)
{
   if(InTester()) return equityNow;
   if(GlobalVariableCheck(gv)) return GlobalVariableGet(gv);
   GlobalVariableSet(gv, equityNow);
   GlobalVariablesFlush();
   return equityNow;
}

void RefreshAccountGuards()
{
   double eq    = AccountInfoDouble(ACCOUNT_EQUITY);
   int    today = (int)(TimeCurrent() / 86400);
   int    week  = (today + 3) / 7;   // Monday-start server week

   if(InpDailyLossPct > 0.0 && today != dayKey)
   {
      dayStartEq = PeriodStartEquity(GVPrefix() + "DAY_" + IntegerToString(today), eq);
      dayKey     = today;
   }
   if(InpWeeklyLossPct > 0.0 && week != weekKey)
   {
      weekStartEq = PeriodStartEquity(GVPrefix() + "WEEK_" + IntegerToString(week), eq);
      weekKey     = week;
   }
   if(InpDDRiskAtPct > 0.0 || InpTierRatchetHWM || InpProfitFloorEnabled)
   {
      string gv = GVPrefix() + "HWM";
      if(equityHWM <= 0.0)
      {
         bool resetHWM = InpDDResetHWM || InpResetProfitLock;
         equityHWM = (!InTester() && GlobalVariableCheck(gv) && !resetHWM) ? GlobalVariableGet(gv) : eq;
         if(!InTester()) GlobalVariableSet(gv, equityHWM);
      }
      // Adjust HWM cleanly for manual broker withdrawals before testing the floor
      SyncWithdrawalsToHWM(eq);
      if(eq > equityHWM)
      {
         equityHWM = eq;
         if(!InTester()) GlobalVariableSet(gv, equityHWM);
      }
      // Announce one-way tier ratchets once per milestone
      if(InpTierRatchetHWM)
      {
         if(equityHWM >= InpRiskTier3At && tierAnnounced < 3)
         {
            tierAnnounced = 3;
            double fl = ActiveProfitFloor();
            string msg = PCTime() + " | Milestone $" + DoubleToString(InpRiskTier3At, 0) +
                         " reached (HWM $" + DoubleToString(equityHWM, 2) + ") — risk locked to Tier 3" +
                         (fl > 0.0 ? ", profit floor $" + DoubleToString(fl, 0) + " armed" : "");
            NotifyAll(msg);
         }
         else if(equityHWM >= InpRiskTier2At && tierAnnounced < 2)
         {
            tierAnnounced = 2;
            double fl = ActiveProfitFloor();
            string msg = PCTime() + " | Milestone $" + DoubleToString(InpRiskTier2At, 0) +
                         " reached (HWM $" + DoubleToString(equityHWM, 2) + ") — risk locked to Tier 2" +
                         (fl > 0.0 ? ", profit floor $" + DoubleToString(fl, 0) + " armed" : "");
            NotifyAll(msg);
         }
      }
   }

   // Informational withdrawal milestone alerts (never pause trading)
   CheckWithdrawalMilestones(eq);

   // #2 Trigger milestone profit-floor lock once equity pulls back to/below active floor
   if(InpProfitFloorEnabled && !profitFloorLocked)
   {
      double fl = ActiveProfitFloor();
      if(fl > 0.0 && eq <= fl)
      {
         profitFloorLocked = true;
         if(!InTester())
         {
            GlobalVariableSet(GVPrefix() + "PFLOCK", 1.0);
            GlobalVariablesFlush();
         }
         string msg = PCTime() + " | PROFIT FLOOR HIT (equity $" + DoubleToString(eq, 2) +
                      " <= floor $" + DoubleToString(fl, 2) + ", HWM $" + DoubleToString(equityHWM, 2) +
                      ") — closing all trades & pausing entries. Withdraw profits and set InpResetProfitLock=true to resume.";
         NotifyAll(msg);
      }
   }
}

void ServerClock(int &minuteOfDay, int &dayOfWeek)
{
   MqlDateTime dt;
   TimeToStruct(TimeCurrent(), dt);
   minuteOfDay = dt.hour * 60 + dt.min;
   dayOfWeek   = dt.day_of_week;
}

bool FridayFlatNow()
{
   if(InpFriFlatHour < 0) return false;
   int mod, dow;
   ServerClock(mod, dow);
   return dow == 5 && mod >= InpFriFlatHour * 60;
}

void NotifyGuardOnce(string key, string text)
{
   if(!InpNotifyGuards || key == guardPushed) return;
   guardPushed = key;
   NotifyAll(PCTime() + " | " + text);
}

bool SpreadOK(const string sym)
{
   if(InpMaxSpreadPoints <= 0) return true;
   return SymbolInfoInteger(sym, SYMBOL_SPREAD) <= InpMaxSpreadPoints;
}

// XM: check broker trade session schedule so quote-only open minutes (e.g. Mon 01:00) don't send 10018 orders
bool TradeSessionOpen(const string sym)
{
   if(!InpSessionTradeGuard) return true;
   MqlDateTime dt;
   TimeToStruct(TimeCurrent(), dt);
   int nowSec = dt.hour * 3600 + dt.min * 60 + dt.sec;
   ENUM_DAY_OF_WEEK dow = (ENUM_DAY_OF_WEEK)dt.day_of_week;
   datetime from = 0, to = 0;
   bool anySession = false;
   for(uint idx = 0; idx < 8; idx++)
   {
      if(!SymbolInfoSessionTrade(sym, dow, idx, from, to)) break;
      anySession = true;
      int fromSec = (int)(from % 86400);
      int toSec   = (int)(to   % 86400);
      if(toSec == 0 && to > from) toSec = 86400;
      if(nowSec >= fromSec && nowSec < toSec) return true;
   }
   return !anySession;
}

// M4: verify trade session schedule (always), plus live connectivity, AutoTrading, and full trading mode
bool TradeEnvironmentOK(int s, string &why)
{
   why = "";
   if(!TradeSessionOpen(syms[s]))
   {
      why = "outside broker trade session";
      return false;
   }
   if(InTester()) return true;
   if(!TerminalInfoInteger(TERMINAL_CONNECTED))
   {
      why = "terminal disconnected";
      return false;
   }
   if(!MQLInfoInteger(MQL_TRADE_ALLOWED) || !TerminalInfoInteger(TERMINAL_TRADE_ALLOWED) ||
      !AccountInfoInteger(ACCOUNT_TRADE_ALLOWED))
   {
      why = "AutoTrading disabled";
      return false;
   }
   if((int)SymbolInfoInteger(syms[s], SYMBOL_TRADE_MODE) != SYMBOL_TRADE_MODE_FULL)
   {
      why = "symbol trade mode not full (market closed/restricted)";
      return false;
   }
   return true;
}

string EntryBlockReason(int s)
{
   if(profitFloorLocked)    return "profit floor locked — withdraw profits and reset";
   if(symBlockedUnknown[s]) return "unknown magic position open";
   if(!SpreadOK(syms[s]))   return "spread above InpMaxSpreadPoints";
   if(FridayFlatNow())      return "Friday flat hour reached";

   double eq = AccountInfoDouble(ACCOUNT_EQUITY);
   if(InpDailyLossPct > 0.0 && dayStartEq > 0.0 && eq <= dayStartEq * (1.0 - InpDailyLossPct / 100.0))
   {
      NotifyGuardOnce("D" + IntegerToString(dayKey),
                      "Daily loss limit " + DoubleToString(InpDailyLossPct, 1) +
                      "% reached — no new entries until next server day");
      return "daily loss limit reached";
   }
   if(InpWeeklyLossPct > 0.0 && weekStartEq > 0.0 && eq <= weekStartEq * (1.0 - InpWeeklyLossPct / 100.0))
   {
      NotifyGuardOnce("W" + IntegerToString(weekKey),
                      "Weekly loss limit " + DoubleToString(InpWeeklyLossPct, 1) +
                      "% reached — no new entries until next week");
      return "weekly loss limit reached";
   }
   return "";
}

//==================================================================
// 10. ORDER EXECUTION (C3, C4, M4)
//==================================================================

bool OpenLevel(int s, int lvl, int dir, double lots, string via)
{
   string sym     = syms[s];
   string comment = LevelComment(lvl, dir);
   double price   = (dir == 1) ? SymbolInfoDouble(sym, SYMBOL_ASK) : SymbolInfoDouble(sym, SYMBOL_BID);
   if(!ValidPx(price)) return false;

   trade.SetTypeFillingBySymbol(sym);

   double sl = 0.0;
   if(InpDisasterStopEnabled)
   {
      double a[1];
      if(CopyBuffer(atr[s][lvl], 0, 1, 1, a) > 0 && ValidPx(a[0]))
      {
         double point   = SymbolInfoDouble(sym, SYMBOL_POINT);
         double minDist = SymbolInfoInteger(sym, SYMBOL_TRADE_STOPS_LEVEL) * point;
         int    digits  = SymDigits(sym);
         double dist    = MathMax(a[0] * InpDisasterATRMult, minDist + point);
         sl             = NormalizeDouble((dir == 1) ? price - dist : price + dist, digits);

         double bidNow  = SymbolInfoDouble(sym, SYMBOL_BID);
         double askNow  = SymbolInfoDouble(sym, SYMBOL_ASK);
         bool   slValid = (dir == 1) ? (sl > 0.0 && sl < bidNow - minDist)
                                     : (sl > 0.0 && sl > askNow + minDist);
         if(!slValid) sl = 0.0;
      }
   }

   bool sent = (dir == 1) ? trade.Buy(lots, sym, price, sl, 0.0, comment)
                          : trade.Sell(lots, sym, price, sl, 0.0, comment);
   bool ok   = sent && OrderFilledOK(trade.ResultRetcode());
   if(ok)
   {
      double fillPx = (InpUseFillPrice && ValidPx(trade.ResultPrice())) ? trade.ResultPrice() : price;
      state[s][lvl]       = dir;
      entryPrice[s][lvl]  = fillPx;
      peakHigh[s][lvl]    = fillPx;
      peakLow[s][lvl]     = fillPx;
      peakRebuilt[s][lvl] = true;
      peakFrom[s][lvl]    = TimeCurrent() - (TimeCurrent() % 60);
      beMoved[s][lvl]     = false;
      exitNotified[s][lvl]= false;
      ResetKLMemory(s, lvl, true);

      // Grab position identifier immediately if visible so GV persistence binds cleanly
      for(int i = PositionsTotal() - 1; i >= 0; i--)
      {
         ulong tk = PositionGetTicket(i);
         if(!PositionSelectByTicket(tk)) continue;
         if(PositionGetString(POSITION_SYMBOL) == sym &&
            (int)PositionGetInteger(POSITION_MAGIC) == MAGIC &&
            PositionGetString(POSITION_COMMENT) == comment)
         {
            posId[s][lvl] = PositionGetInteger(POSITION_IDENTIFIER);
            break;
         }
      }

      double fa[1];
      if(CopyBuffer(atr[s][lvl], 0, 1, 1, fa) > 0 && ValidPx(fa[0]))
         klFloor[s][lvl] = fillPx + dir * InpKLFloorATR * fa[0];
      SaveTierKLState(s, lvl);

      string action = (dir == 1) ? "Buy" : "Sell";
      string msg = PCTime() + " | " + action + " " + sym + " " + tfName[lvl + 1] +
                   " @ " + DoubleToString(lots, VolumeDigits(SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP))) +
                   " (fill " + DoubleToString(fillPx, SymDigits(sym)) + ", bias " + via + ")";
      NotifyAll(msg);
   }
   return ok;
}

// C3: always set symbol filling mode BEFORE closing; verify zero remaining positions
bool CloseLevelPositions(int s, int lvl)
{
   string sym = syms[s];
   trade.SetTypeFillingBySymbol(sym);
   closedCount = 0;

   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(!PositionSelectByTicket(ticket)) continue;
      if(PositionGetString(POSITION_SYMBOL) == sym &&
         (int)PositionGetInteger(POSITION_MAGIC) == MAGIC &&
         LevelFromComment(PositionGetString(POSITION_COMMENT)) == lvl)
      {
         if(closedCount < MAX_TRACKED) closedPids[closedCount++] = PositionGetInteger(POSITION_IDENTIFIER);
         if(!trade.PositionClose(ticket) || !OrderFilledOK(trade.ResultRetcode()))
            Print(PCTime() + " | " + sym + " " + tfName[lvl + 1] + " close failed, retcode " +
                  IntegerToString(trade.ResultRetcode()));
      }
   }

   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(!PositionSelectByTicket(ticket)) continue;
      if(PositionGetString(POSITION_SYMBOL) == sym &&
         (int)PositionGetInteger(POSITION_MAGIC) == MAGIC &&
         LevelFromComment(PositionGetString(POSITION_COMMENT)) == lvl)
         return false;
   }
   return true;
}

// C4: broker close executes FIRST, notifications AFTER; InpQuietRetries avoids retry alert storms
bool ExitLevel(int s, int l, string reason)
{
   string side = (state[s][l] == 1) ? "Long" : "Short";
   bool closed = CloseLevelPositions(s, l);

   if(closed)
   {
      state[s][l]        = 0;
      exitNotified[s][l] = false;
      ResetKLMemory(s, l, true);
      string msg = PCTime() + " | Close " + syms[s] + " " + side + " " +
                   tfName[l + 1] + " (" + reason + ")" + ClosedResultText();
      NotifyAll(msg);
      return true;
   }

   string retry = PCTime() + " | " + syms[s] + " " + side + " " + tfName[l + 1] +
                  " exit (" + reason + ") failed — positions still open, will retry";
   Print(retry);
   if(!InpQuietRetries || !exitNotified[s][l])
   {
      exitNotified[s][l] = true;
      SendNotification(retry);
      Telegram(retry);
   }
   return false;
}

//==================================================================
// 11. §75 HTF KEY LEVELS (H2, M2, M3)
//==================================================================

int KLFirst(int lvl)
{
   return (lvl > (int)InpKLMinTF) ? lvl : (int)InpKLMinTF;
}

bool KLLine(int s, int i, int q, double &v)
{
   if(i < 0 || i >= KLN || q < 0 || q >= 4) return false;
   if(barKLValid[i][q]) { v = barKLLine[i][q]; return true; }
   int h = KLIchHandle(s, i);
   if(h == INVALID_HANDLE) return false;
   double b[1];
   if(CopyBuffer(h, q, 1, 1, b) <= 0 || !ValidPx(b[0])) return false;
   barKLLine[i][q]  = b[0];
   barKLValid[i][q] = true;
   v = b[0];
   return true;
}

bool KLNext(int s, int lvl, int dir, double floorPx, double &L, int &li)
{
   li = -1; L = 0.0;
   for(int i = KLFirst(lvl); i < KLN; i++)
      for(int q = 0; q < 4; q++)
      {
         double v;
         if(!KLLine(s, i, q, v)) continue;
         if(dir == 1) { if(v >= floorPx && (li < 0 || v < L)) { L = v; li = i; } }
         else         { if(v <= floorPx && (li < 0 || v > L)) { L = v; li = i; } }
      }
   return li >= 0;
}

// M2: incremental forming-bar high/low tracking avoids copying 30k M1 bars on MN1 in REVT_TF_BAR mode
bool KLTouchRange(int s, int i, double &lo, double &hi, datetime &bar)
{
   MqlRates m1[];
   if(CopyRates(syms[s], PERIOD_M1, 1, 1, m1) != 1) return false;
   lo = m1[0].low; hi = m1[0].high; bar = m1[0].time;
   if(InpRevTouchMode != REVT_TF_BAR) return true;

   int sh = iBarShift(syms[s], klTf[i], m1[0].time);
   if(sh < 0) return false;
   bar = iTime(syms[s], klTf[i], sh);
   if(bar <= 0) return false;
   if(sh > 0)
   {
      hi = iHigh(syms[s], klTf[i], sh);
      lo = iLow(syms[s], klTf[i], sh);
      return ValidPx(hi) && ValidPx(lo);
   }
   // Forming candle: maintain incremental range across closed M1 bars since candle open
   if(klFormBar[s][i] != bar)
   {
      klFormBar[s][i] = bar;
      klFormHi[s][i]  = m1[0].high;
      klFormLo[s][i]  = m1[0].low;
      // Seed once if EA started mid-candle (bounded to at most 1440 bars for safety)
      if(m1[0].time > bar)
      {
         MqlRates seed[];
         datetime fromT = (m1[0].time - bar > 1440 * 60) ? (m1[0].time - 1440 * 60) : bar;
         int n = CopyRates(syms[s], PERIOD_M1, fromT, m1[0].time, seed);
         for(int b = 0; b < n; b++)
         {
            if(seed[b].high > klFormHi[s][i]) klFormHi[s][i] = seed[b].high;
            if(seed[b].low  < klFormLo[s][i]) klFormLo[s][i] = seed[b].low;
         }
      }
   }
   else
   {
      if(m1[0].high > klFormHi[s][i]) klFormHi[s][i] = m1[0].high;
      if(m1[0].low  < klFormLo[s][i]) klFormLo[s][i] = m1[0].low;
   }
   hi = klFormHi[s][i];
   lo = klFormLo[s][i];
   return ValidPx(hi) && ValidPx(lo);
}

bool KLTouched(int s, int lvl, double px, double tol, double &L, int &li, int &lq)
{
   li = -1; lq = -1; L = 0.0;
   double best = 0.0;
   for(int i = KLFirst(lvl); i < KLN; i++)
   {
      double lo, hi; datetime bar;
      if(!KLTouchRange(s, i, lo, hi, bar)) continue;
      for(int q = 0; q < 4; q++)
      {
         double v;
         if(!KLLine(s, i, q, v)) continue;
         if(InpRevFirstTouch && tchN[s][i][q] > 1) continue;
         if(InpRevOncePerLine && revUsed[s][i][q]) continue;
         if(v < lo - tol || v > hi + tol) continue;
         if(li < 0 || MathAbs(v - px) < best) { best = MathAbs(v - px); L = v; li = i; lq = q; }
      }
   }
   return li >= 0;
}

void KLMarkFired(int s)
{
   int digits = SymDigits(syms[s]);
   for(int l = 0; l < LEVELS; l++)
   {
      int i = revFiredI[s][l], q = revFiredQ[s][l];
      revFiredI[s][l] = -1; revFiredQ[s][l] = -1;
      if(i < 0 || q < 0 || !InpRevOncePerLine) continue;
      double v;
      if(!KLLine(s, i, q, v)) continue;
      if(!revUsed[s][i][q])
         Print(PCTime() + " | " + syms[s] + " " + klName[i] + " " + klLineName[q] + " " +
               DoubleToString(v, digits) + " faded once: no more reversals until it moves to a new level");
      revUsed[s][i][q] = true; revUsedV[s][i][q] = v;
      if(tchN[s][i][q] == 0) { tchN[s][i][q] = 1; tchV[s][i][q] = v; }
      KLSaveLine(s, i, q);
   }
}

// M3: iterate only active key-level TFs starting from InpKLMinTF
void KLUpdateTouches(int s)
{
   int startI = (int)InpKLMinTF;
   for(int i = startI; i < KLN; i++)
   {
      int hAtr = KLAtrHandle(s, i);
      double ai[1];
      if(hAtr == INVALID_HANDLE || CopyBuffer(hAtr, 0, 1, 1, ai) <= 0 || !ValidPx(ai[0])) continue;
      for(int q = 0; q < 4; q++)
      {
         double v;
         if(!revUsed[s][i][q] || !KLLine(s, i, q, v)) continue;
         if(MathAbs(v - revUsedV[s][i][q]) > InpRevNewLineATR * ai[0])
         {
            revUsed[s][i][q] = false; tchN[s][i][q] = 0; tchIn[s][i][q] = false;
            KLSaveLine(s, i, q);
         }
      }
   }
   if(!InpRevFirstTouch) return;

   if(InpRevTouchMode == REVT_TF_BAR)
   {
      for(int i = startI; i < KLN; i++)
      {
         double lo, hi, ai[1]; datetime bar;
         int hAtr = KLAtrHandle(s, i);
         if(!KLTouchRange(s, i, lo, hi, bar)) continue;
         if(hAtr == INVALID_HANDLE || CopyBuffer(hAtr, 0, 1, 1, ai) <= 0 || !ValidPx(ai[0])) continue;
         for(int q = 0; q < 4; q++)
         {
            double v;
            if(!KLLine(s, i, q, v)) continue;
            double rd = (InpRevOncePerLine ? InpRevNewLineATR : 0.5) * ai[0];
            if(tchN[s][i][q] > 0 && !revUsed[s][i][q] && MathAbs(v - tchV[s][i][q]) > rd)
            {
               tchN[s][i][q] = 0; tchIn[s][i][q] = false;
               KLSaveLine(s, i, q);
            }
            if(bar != tchBar[s][i][q])
            {
               if(tchBar[s][i][q] != 0 && !tchBarHit[s][i][q] && tchIn[s][i][q])
               {
                  tchIn[s][i][q] = false;
                  KLSaveLine(s, i, q);
               }
               tchBar[s][i][q] = bar; tchBarHit[s][i][q] = false;
            }
            if(lo <= v && hi >= v)
            {
               tchBarHit[s][i][q] = true;
               if(!tchIn[s][i][q])
               {
                  tchN[s][i][q]++; tchIn[s][i][q] = true;
                  if(tchN[s][i][q] == 1) tchV[s][i][q] = v;
                  KLSaveLine(s, i, q);
               }
            }
         }
      }
      return;
   }

   double a4[1];
   if(CopyBuffer(KLAtrHandle(s, KL_H4), 0, 1, 1, a4) <= 0 || !ValidPx(a4[0])) return;
   MqlRates m1[];
   if(CopyRates(syms[s], PERIOD_M1, 1, 1, m1) != 1) return;
   double bid = SymbolInfoDouble(syms[s], SYMBOL_BID);
   if(!ValidPx(bid)) return;

   for(int i = startI; i < KLN; i++)
   {
      int hAtr = KLAtrHandle(s, i);
      double ai[1];
      if(hAtr == INVALID_HANDLE || CopyBuffer(hAtr, 0, 1, 1, ai) <= 0 || !ValidPx(ai[0])) continue;
      double rd = InpRevOncePerLine ? InpRevNewLineATR * ai[0] : 0.5 * a4[0];
      for(int q = 0; q < 4; q++)
      {
         double v;
         if(!KLLine(s, i, q, v)) continue;
         if(tchN[s][i][q] > 0 && !revUsed[s][i][q] && MathAbs(v - tchV[s][i][q]) > rd)
         {
            tchN[s][i][q] = 0; tchIn[s][i][q] = false;
            KLSaveLine(s, i, q);
         }
         bool nearL = m1[0].low <= v && m1[0].high >= v;
         if(nearL && !tchIn[s][i][q])
         {
            tchN[s][i][q]++; tchIn[s][i][q] = true;
            if(tchN[s][i][q] == 1) tchV[s][i][q] = v;
            KLSaveLine(s, i, q);
         }
         else if(tchIn[s][i][q] && MathAbs(bid - v) > 0.5 * a4[0])
         {
            tchIn[s][i][q] = false;
            KLSaveLine(s, i, q);
         }
      }
   }
}

bool KLConfluence(int s, double px)
{
   double a[1];
   if(CopyBuffer(KLAtrHandle(s, KL_H4), 0, 1, 1, a) <= 0 || !ValidPx(a[0])) return false;
   double tol = InpKLConfTolATR * a[0];
   bool h4 = false, d1 = false;
   for(int q = 0; q < 4; q++)
   {
      double v;
      if(KLLine(s, KL_H4, q, v) && MathAbs(v - px) <= tol) h4 = true;
      for(int i = KL_H4 + 1; i < KLN; i++)
         if(KLLine(s, i, q, v) && MathAbs(v - px) <= tol) d1 = true;
   }
   return h4 && d1;
}

// H2: returns 0 when bar history is unavailable
datetime KLBarOpen(int s, int i, datetime t)
{
   int sh = iBarShift(syms[s], klTf[i], t);
   if(sh < 0) return 0;
   datetime bt = iTime(syms[s], klTf[i], sh);
   return (bt > 0) ? bt : 0;
}

// H2: guard t0 <= 0 so missing W1/MN1 history never yields a 1970 timestamp that falsely triggers 'late'
datetime KLBarEnd(int s, int i)
{
   datetime t0 = iTime(syms[s], klTf[i], 0);
   if(t0 <= 0) return 0;
   if(klTf[i] != PERIOD_MN1) return t0 + PeriodSeconds(klTf[i]);
   MqlDateTime dt;
   TimeToStruct(t0, dt);
   dt.mon++;
   if(dt.mon > 12) { dt.mon = 1; dt.year++; }
   return StructToTime(dt);
}

// H2: validate KLBarOpen before activating hold, avoid overwriting stronger HTF lock, persist in GVs
void KLAfterExit(int s, int lvl, int dir, double px, double L, int li, datetime t)
{
   int digits = SymDigits(syms[s]);
   if(InpKLConfHold && KLConfluence(s, px))
   {
      datetime h4Open = KLBarOpen(s, KL_H4, t);
      if(h4Open > 0)
      {
         holdUntil[s] = h4Open + PeriodSeconds(PERIOD_H4);
         SaveSymKLState(s);
         string msg = PCTime() + " | " + syms[s] + " H4+D1 key level at " + DoubleToString(px, digits) +
                      ": no new trend entries until the next H4 bar";
         NotifyAll(msg);
      }
   }
   if(InpKLReentry != KLRE_NONE)
   {
      int newLi = (InpKLBreachLevelTF && li >= 0) ? li : (int)MathMax(0, lvl - 1);
      // Do not overwrite an active same-direction lock from a strictly higher TF
      if(lockDir[s] == dir && lockLi[s] > newLi) return;
      datetime lb = KLBarOpen(s, newLi, t);
      if(lb <= 0) return;
      lockDir[s]  = dir;
      lockTier[s] = lvl;
      lockLine[s] = L;
      lockLi[s]   = newLi;
      lockBar[s]  = lb;
      SaveSymKLState(s);
      Print(PCTime() + " | " + syms[s] + " re-entry " + (dir == 1 ? "long" : "short") + " locked at " +
            DoubleToString(L, digits) + " until a " + klName[lockLi[s]] + " close beyond it" +
            (InpKLReentry == KLRE_EITHER ? " or a " + tfName[lvl + 1] + " realign" :
             InpKLReentry == KLRE_REALIGN ? " (realign mode)" : ""));
   }
}

void KLReleaseLock(int s)
{
   if(lockDir[s] == 0) return;
   bool rel = false;
   if(InpKLReentry == KLRE_REALIGN || InpKLReentry == KLRE_EITHER)
      if(ChainAligned(s, lockTier[s] + 1) != lockDir[s]) rel = true;
   if(!rel && (InpKLReentry == KLRE_BREACH || InpKLReentry == KLRE_EITHER))
   {
      int i = lockLi[s];
      if(i < 0 || i >= KLN) { lockDir[s] = 0; SaveSymKLState(s); return; }
      int hAtr = KLAtrHandle(s, i);
      double a[1];
      datetime bt1 = iTime(syms[s], klTf[i], 1);
      if(bt1 >= lockBar[s] && hAtr != INVALID_HANDLE && CopyBuffer(hAtr, 0, 1, 1, a) > 0 && ValidPx(a[0]) &&
         (iClose(syms[s], klTf[i], 1) - lockLine[s]) * lockDir[s] > InpKLBreachBufATR * a[0])
         rel = true;
   }
   if(rel)
   {
      Print(PCTime() + " | " + syms[s] + " re-entry lock released");
      lockDir[s] = 0;
      SaveSymKLState(s);
   }
}

// Key-level state after a broker take-profit; other broker closes are alerted by ReportOtherCloses()
void DetectBrokerTP(int s, int l, int dir, long pid, double line, int li)
{
   if(pid == 0 || !HistorySelectByPosition(pid)) return;
   for(int i = HistoryDealsTotal() - 1; i >= 0; i--)
   {
      ulong d = HistoryDealGetTicket(i);
      if(HistoryDealGetInteger(d, DEAL_ENTRY) != DEAL_ENTRY_OUT) continue;
      if(HistoryDealGetInteger(d, DEAL_REASON) == DEAL_REASON_TP)
      {
         double   px = HistoryDealGetDouble(d, DEAL_PRICE);
         datetime t  = (datetime)HistoryDealGetInteger(d, DEAL_TIME);
         if(TrackedIndex(pid) >= 0)   // §98: not alerted yet
         {
            string msg = PCTime() + " | Close " + syms[s] + " " + (dir == 1 ? "Long " : "Short ") + tfName[l + 1] +
                         " (key-level TP " + (li >= 0 ? klName[li] : "?") + " @ " +
                         DoubleToString(px, SymDigits(syms[s])) + ")" + ClosedResultText(pid);
            NotifyAll(msg);
         }
         KLAfterExit(s, l, dir, px, line > 0.0 ? line : px, li, t);
      }
      return;
   }
}

//==================================================================
// 12. UNIFIED PROFIT PROTECTION + KEY-LEVEL TP (H2, H3, H5, M5)
//==================================================================

// Computes desired key-level TP and handles market/late-candle exits; sets wantTP (or -1.0 = no change).
// Returns true if the level was closed (caller stops managing it).
bool EvaluateKeyLevel(int s, int l, datetime opened, double &wantTP)
{
   wantTP = -1.0;
   if(!InpKLTP) return false;

   int    dir    = state[s][l];
   string sym    = syms[s];
   double bid    = SymbolInfoDouble(sym, SYMBOL_BID);
   double ask    = SymbolInfoDouble(sym, SYMBOL_ASK);
   if(!ValidPx(bid) || !ValidPx(ask)) return false;
   double px     = (dir == 1) ? bid : ask;
   double point  = SymbolInfoDouble(sym, SYMBOL_POINT);
   double minDist= SymbolInfoInteger(sym, SYMBOL_TRADE_STOPS_LEVEL) * point;
   int    digits = SymDigits(sym);

   if(pendBar[s][l] != 0)
   {
      int li = pendLi[s][l];
      if(li < 0 || li >= KLN) { pendBar[s][l] = 0; SaveTierKLState(s, l); return false; }
      datetime curBar = iTime(sym, klTf[li], 0);
      if(curBar > 0 && curBar != pendBar[s][l])
      {
         double L = pendLine[s][l];
         if(ExitLevel(s, l, "key level " + klName[li] + ", held to its candle close"))
         {
            KLAfterExit(s, l, dir, px, L, li, TimeCurrent());
            return true;
         }
         return false;
      }
      wantTP = 0.0;
      return false;
   }

   double L; int li;
   if(klFloor[s][l] == 0.0 || !KLNext(s, l, dir, klFloor[s][l], L, li))
   {
      wantTP = 0.0;
      return false;
   }

   // H2: barEnd == 0 means HTF time unavailable -> never falsely assume late or strip broker TP
   datetime barEnd = KLBarEnd(s, li);
   bool late       = (InpKLLateMin > 0 && barEnd > 0 && barEnd - TimeCurrent() <= InpKLLateMin * 60);
   bool touched    = (px - L) * dir >= 0.0;
   if(late && !touched)
   {
      MqlRates m1[];
      if(CopyRates(sym, PERIOD_M1, 1, 1, m1) == 1 && m1[0].time >= opened)
         touched = (dir == 1) ? (m1[0].high >= L) : (m1[0].low + (ask - bid) <= L);
   }

   if(touched && late)
   {
      datetime curBar = iTime(sym, klTf[li], 0);
      if(curBar > 0)
      {
         pendBar[s][l] = curBar; pendLi[s][l] = li; pendLine[s][l] = L;
         SaveTierKLState(s, l);
         string msg = PCTime() + " | " + sym + " " + tfName[l + 1] + " touched the " + klName[li] +
                      " key level in its last " + IntegerToString(InpKLLateMin) + " min: holding to candle close";
         NotifyAll(msg);
         wantTP = 0.0;
         return false;
      }
      // If curBar == 0, fall through to normal market exit rather than spamming hold messages
   }

   if(touched)
   {
      if(ExitLevel(s, l, "HTF key level " + klName[li]))
      {
         KLAfterExit(s, l, dir, px, L, li, TimeCurrent());
         return true;
      }
      return false;
   }

   if(tpLine[s][l] != L || tpLi[s][l] != li)
   {
      tpLine[s][l] = L; tpLi[s][l] = li;
      SaveTierKLState(s, l);
   }

   double tpCandidate = late ? 0.0 : NormalizeDouble(L, digits);
   if(tpCandidate != 0.0 && !((dir == 1) ? tpCandidate > bid + minDist : tpCandidate < ask - minDist))
      tpCandidate = 0.0;
   wantTP = tpCandidate;
   return false;
}

// M5: unified SL (disaster / BE / chandelier) + key-level TP modification across ALL tickets of (s, l)
void ManageLevelProtectionAndTP(int s, int l, bool &exitedOut)
{
   exitedOut = false;
   int dir = state[s][l];
   if(dir == 0) return;

   string sym = syms[s];
   bool isLong = (dir == 1);

   double a[1];
   bool hasAtr = (CopyBuffer(atr[s][l], 0, 1, 1, a) > 0 && ValidPx(a[0]));
   double atrVal = hasAtr ? a[0] : 0.0;

   // Update peak (H5: M1 bars since entry when InpPeakSinceEntry is on)
   if(InpPeakSinceEntry)
   {
      FoldM1PeaksSinceEntry(s, l, peakFrom[s][l]);
   }
   else
   {
      MqlRates tfx[];
      if(CopyRates(sym, tfs[l + 1], 0, 1, tfx) > 0)
      {
         ArraySetAsSeries(tfx, true);
         if(isLong) { if(tfx[0].high > peakHigh[s][l]) peakHigh[s][l] = tfx[0].high; }
         else       { if(tfx[0].low  < peakLow[s][l])  peakLow[s][l]  = tfx[0].low;  }
      }
   }

   // Find earliest open time of this tier's position(s) for key-level touch check
   datetime opened = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong tk = PositionGetTicket(i);
      if(!PositionSelectByTicket(tk)) continue;
      if(PositionGetString(POSITION_SYMBOL) == sym &&
         (int)PositionGetInteger(POSITION_MAGIC) == MAGIC &&
         LevelFromComment(PositionGetString(POSITION_COMMENT)) == l)
      {
         opened = (datetime)PositionGetInteger(POSITION_TIME);
         break;
      }
   }
   if(opened == 0) return;

   double wantTP = -1.0;
   if(EvaluateKeyLevel(s, l, opened, wantTP))
   {
      exitedOut = true;
      return;
   }

   double point   = SymbolInfoDouble(sym, SYMBOL_POINT);
   double minDist = SymbolInfoInteger(sym, SYMBOL_TRADE_STOPS_LEVEL) * point;
   int    digits  = SymDigits(sym);
   double bid     = SymbolInfoDouble(sym, SYMBOL_BID);
   double ask     = SymbolInfoDouble(sym, SYMBOL_ASK);
   if(!ValidPx(bid) || !ValidPx(ask)) return;

   // Iterate EVERY matching ticket for (s, l) and apply at most ONE PositionModify per ticket
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(!PositionSelectByTicket(ticket)) continue;
      if(PositionGetString(POSITION_SYMBOL) != sym) continue;
      if((int)PositionGetInteger(POSITION_MAGIC) != MAGIC) continue;
      if(LevelFromComment(PositionGetString(POSITION_COMMENT)) != l) continue;

      double slCur  = PositionGetDouble(POSITION_SL);
      double tpCur  = PositionGetDouble(POSITION_TP);
      double slNext = slCur;
      bool   beTrig = false;

      if(hasAtr)
      {
         // R3 + H3: self-heal missing disaster stop, or close at market if already breached
         if(InpDisasterStopEnabled && slNext == 0.0)
         {
            double dSl = NormalizeDouble(isLong ? entryPrice[s][l] - InpDisasterATRMult * atrVal
                                                : entryPrice[s][l] + InpDisasterATRMult * atrVal,
                                         digits);
            bool breached = isLong ? (bid <= dSl) : (ask >= dSl);
            if(InpDisasterBreachClose && breached)
            {
               if(ExitLevel(s, l, "disaster level breached with no SL"))
                  exitedOut = true;
               return;
            }
            bool okD = isLong ? (dSl > 0.0 && dSl < bid - minDist)
                              : (dSl > 0.0 && dSl > ask + minDist);
            if(okD) slNext = dSl;
         }

         // Break-even (H3: handles slCur == 0.0 for shorts when InpShortStopFix = true)
         double beATR = (l >= 3) ? InpBEProfitH1H4 : InpBEProfitATR;
         if(!beMoved[s][l])
         {
            bool armedBE = isLong ? (bid >= entryPrice[s][l] + beATR * atrVal)
                                  : (ask <= entryPrice[s][l] - beATR * atrVal);
            if(armedBE)
            {
               double slBE = NormalizeDouble(isLong ? entryPrice[s][l] + InpBECoverPoints * point
                                                    : entryPrice[s][l] - InpBECoverPoints * point,
                                             digits);
               bool tighter = isLong ? (slBE > slNext + point && slBE < bid - minDist)
                                     : (((InpShortStopFix && slNext == 0.0) || slBE < slNext - point) &&
                                        slBE > ask + minDist);
               if(tighter) { slNext = slBE; beTrig = true; }
            }
         }

         // Chandelier trail (H3: handles slCur == 0.0 for shorts)
         double armATR = (l >= 3) ? InpTrailActivateATR : InpSpikeLockATR;
         bool armedTr  = isLong ? (bid >= entryPrice[s][l] + armATR * atrVal)
                                : (ask <= entryPrice[s][l] - armATR * atrVal);
         if(armedTr)
         {
            double slTr = NormalizeDouble(isLong ? peakHigh[s][l] - InpTrailATR * atrVal
                                                 : peakLow[s][l]  + InpTrailATR * atrVal,
                                          digits);
            bool tighter = isLong
               ? (slTr > slNext + point && slTr < bid - minDist && slTr - slNext >= 0.3 * atrVal)
               : (slTr > ask + minDist &&
                  ((InpShortStopFix && slNext == 0.0) ||
                   (slTr < slNext - point && slNext - slTr >= 0.3 * atrVal)));
            if(tighter) slNext = slTr;
         }
      }

      double tpNext = (wantTP >= 0.0) ? wantTP : tpCur;
      bool slChanged = MathAbs(slNext - slCur) >= point;
      bool tpChanged = MathAbs(tpNext - tpCur) >= point;

      if(slChanged || tpChanged)
      {
         if(trade.PositionModify(ticket, slNext, tpNext))
         {
            if(beTrig) beMoved[s][l] = true;
         }
         else
         {
            Print(PCTime() + " | " + sym + " " + tfName[l + 1] + " SL/TP modify failed (ticket #" +
                  IntegerToString((long)ticket) + "), retcode " + IntegerToString(trade.ResultRetcode()));
         }
      }
   }
}

//==================================================================
// 13. §75 REVERSAL MANAGEMENT (C1, C3, C4, H2)
//==================================================================

bool HasAnyTrendPosition(int s)
{
   for(int l = 0; l < LEVELS; l++)
      if(state[s][l] != 0) return true;
   return false;
}

bool HasAnyRevPosition(int s)
{
   for(int l = 0; l < LEVELS; l++)
      if(revState[s][l] != 0) return true;
   return false;
}

bool HasOpposingRevPosition(int s, int revDir)
{
   for(int l = 0; l < LEVELS; l++)
      if(revState[s][l] != 0 && revState[s][l] != revDir) return true;
   return false;
}

// H2 + C3 + C4: per-direction lowest-tier kijun TP, filling mode set before close, failures logged
void ManageReversals(int s)
{
   string sym     = syms[s];
   double bid     = SymbolInfoDouble(sym, SYMBOL_BID);
   double ask     = SymbolInfoDouble(sym, SYMBOL_ASK);
   if(!ValidPx(bid) || !ValidPx(ask)) return;
   double point   = SymbolInfoDouble(sym, SYMBOL_POINT);
   double minDist = SymbolInfoInteger(sym, SYMBOL_TRADE_STOPS_LEVEL) * point;
   int    digits  = SymDigits(sym);

   // Process buys (dir = 1) and sells (dir = -1) with their own lowest active reversal tier's kijun
   int dirs[2] = { 1, -1 };
   for(int d = 0; d < 2; d++)
   {
      int targetDir = dirs[d];
      int lo = -1;
      for(int l = 0; l < LEVELS; l++)
         if(revState[s][l] == targetDir) { lo = l; break; }
      if(lo < 0) continue;

      double kj[1];
      if(CopyBuffer(ich[s][lo + 1], 1, 1, 1, kj) <= 0 || !ValidPx(kj[0])) continue;

      for(int i = PositionsTotal() - 1; i >= 0; i--)
      {
         ulong ticket = PositionGetTicket(i);
         if(!PositionSelectByTicket(ticket)) continue;
         if(PositionGetString(POSITION_SYMBOL) != sym) continue;
         if((int)PositionGetInteger(POSITION_MAGIC) != MAGIC) continue;
         int rl = RevFromComment(PositionGetString(POSITION_COMMENT));
         if(rl < 0) continue;
         int posDir = ((int)PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY) ? 1 : -1;
         if(posDir != targetDir) continue;

         long   pid = PositionGetInteger(POSITION_IDENTIFIER);
         double px  = (posDir == 1) ? bid : ask;
         if((px - kj[0]) * posDir >= 0.0)
         {
            trade.SetTypeFillingBySymbol(sym);
            if(trade.PositionClose(ticket) && OrderFilledOK(trade.ResultRetcode()))
            {
               revState[s][rl] = 0;
               string msg = PCTime() + " | Close " + sym + " reversal " + tfName[rl + 1] +
                            " (at the " + tfName[lo + 1] + " kijun)" + ClosedResultText(pid);
               NotifyAll(msg);
            }
            else
            {
               Print(PCTime() + " | " + sym + " reversal " + tfName[rl + 1] +
                     " close failed (ticket #" + IntegerToString((long)ticket) +
                     "), retcode " + IntegerToString(trade.ResultRetcode()));
            }
            continue;
         }

         double tp = NormalizeDouble(kj[0], digits);
         bool ok   = (posDir == 1) ? (tp > bid + minDist) : (tp < ask - minDist);
         if(ok && MathAbs(tp - PositionGetDouble(POSITION_TP)) >= point)
         {
            if(!trade.PositionModify(ticket, PositionGetDouble(POSITION_SL), tp))
               Print(PCTime() + " | " + sym + " reversal " + tfName[rl + 1] +
                     " TP modify failed, retcode " + IntegerToString(trade.ResultRetcode()));
         }
      }
   }
}

void CloseAllReversals(int s, string reason)
{
   string sym = syms[s];
   trade.SetTypeFillingBySymbol(sym);
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(!PositionSelectByTicket(ticket)) continue;
      if(PositionGetString(POSITION_SYMBOL) != sym) continue;
      if((int)PositionGetInteger(POSITION_MAGIC) != MAGIC) continue;
      int l = RevFromComment(PositionGetString(POSITION_COMMENT));
      if(l < 0) continue;
      long pid = PositionGetInteger(POSITION_IDENTIFIER);

      if(trade.PositionClose(ticket) && OrderFilledOK(trade.ResultRetcode()))
      {
         revState[s][l] = 0;
         NotifyAll(PCTime() + " | Close " + sym + " reversal " + tfName[l + 1] + " (" + reason + ")" +
                   ClosedResultText(pid));
      }
      else
         Print(PCTime() + " | " + sym + " reversal " + tfName[l + 1] + " close (" + reason +
               ") failed, retcode " + IntegerToString(trade.ResultRetcode()));
   }
}

bool TryReversal(int s, int lvl, int dir)
{
   int r = -dir;
   // C1: isolate reversals from conflicting trend / opposite reversal positions
   if(InpRevNoConflict && (HasAnyTrendPosition(s) || HasOpposingRevPosition(s, r)))
      return false;

   string sym = syms[s];
   double a[1];
   if(CopyBuffer(atr[s][lvl], 0, 1, 1, a) <= 0 || !ValidPx(a[0])) return false;
   double ra  = a[0];
   double bid = SymbolInfoDouble(sym, SYMBOL_BID), ask = SymbolInfoDouble(sym, SYMBOL_ASK);
   if(!ValidPx(bid) || !ValidPx(ask)) return false;

   double L; int li, lq;
   if(!KLTouched(s, lvl, (dir == 1) ? ask : bid, InpRevTolATR * ra, L, li, lq)) return false;

   double kj[1];
   if(CopyBuffer(ich[s][lvl + 1], 1, 1, 1, kj) <= 0 || !ValidPx(kj[0])) return false;

   double rp   = (r == 1) ? ask : bid;
   double rs   = (r == 1) ? MathMin(L, bid) - InpRevStopATR * ra : MathMax(L, ask) + InpRevStopATR * ra;
   double sd   = (rp - rs) * r;
   double gain = (kj[0] - rp) * r;
   if(sd <= 0.0 || gain <= 0.0 || gain < InpRevMinRR * sd) return false;

   double point   = SymbolInfoDouble(sym, SYMBOL_POINT);
   double minDist = SymbolInfoInteger(sym, SYMBOL_TRADE_STOPS_LEVEL) * point;
   int    digits  = SymDigits(sym);
   rs = NormalizeDouble(rs, digits);
   double tp = NormalizeDouble(kj[0], digits);
   if(!((r == 1) ? (rs > 0.0 && rs < bid - minDist) : (rs > ask + minDist))) return false;
   if(!((r == 1) ? (tp > bid + minDist) : (tp < ask - minDist))) tp = 0.0;

   string why = "";
   double baseLots = RiskLots(s, lvl, dir, why);
   if(baseLots <= 0.0) { LogSkipOnce(s, lvl, "reversal: " + why); return false; }

   double lotStep = SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP);
   double lotMin  = SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN);
   double lots    = FloorToStep(baseLots * InpRevLotMult, lotStep);
   lots           = MathMax(lotMin, lots);

   // Enforce open-risk cap against the reversal's own stop distance
   if(InpMaxOpenRiskPct > 0.0)
   {
      double equity    = AccountInfoDouble(ACCOUNT_EQUITY);
      double perLot    = MoneyPerLot(sym, sd);
      double room      = equity * (InpMaxOpenRiskPct / 100.0) - OpenRiskMoney(s, lvl, true);
      double maxLots   = (perLot > 0.0 && room > 0.0) ? FloorToStep(room / perLot, lotStep) : 0.0;
      if(maxLots < lotMin) { LogSkipOnce(s, lvl, "reversal blocked by open-risk cap"); return false; }
      if(lots > maxLots) lots = maxLots;
   }

   if(!CapLotsToMargin(sym, (r == 1), lots))
   {
      LogSkipOnce(s, lvl, "reversal skipped: insufficient free margin for min lot");
      return false;
   }

   trade.SetTypeFillingBySymbol(sym);
   bool sent = (r == 1) ? trade.Buy(lots, sym, rp, rs, tp, RevComment(lvl, r))
                        : trade.Sell(lots, sym, rp, rs, tp, RevComment(lvl, r));
   bool ok   = sent && OrderFilledOK(trade.ResultRetcode());
   if(ok)
   {
      revState[s][lvl]  = r;
      revFiredI[s][lvl] = li;
      revFiredQ[s][lvl] = lq;
      string msg = PCTime() + " | " + (r == 1 ? "Buy" : "Sell") + " " + sym + " reversal " + tfName[lvl + 1] +
                   " @ " + DoubleToString(lots, VolumeDigits(lotStep)) + " (" + tfName[lvl + 1] + " " +
                   (dir == 1 ? "buy" : "sell") + " faded at " + klName[li] + " " + klLineName[lq] + " " +
                   DoubleToString(L, digits) + ")";
      NotifyAll(msg);
   }
   else
   {
      string fail = PCTime() + " | " + sym + " reversal " + tfName[lvl + 1] + " order failed, retcode " +
                    IntegerToString(trade.ResultRetcode());
      Print(fail); Telegram(fail);
   }
   return ok;
}

//==================================================================
// 14. LIFECYCLE: OnInit / OnDeinit / OnTick
//==================================================================

int OnInit()
{
   // Reset scalar runtime state cleanly across consecutive MT5 Strategy Tester / optimization passes
   dayStartEq         = 0.0;
   dayKey             = -1;
   weekStartEq        = 0.0;
   weekKey            = -1;
   equityHWM          = 0.0;
   profitFloorLocked  = false;
   tierAnnounced      = 0;
   milestonesCount    = ParseMilestones(InpWithdrawMilestones);
   lastMilestoneHit   = 0.0;
   lastBalDealTime    = 0;
   guardPushed        = "";
   lastHeartbeatTime  = 0;
   unknownLoggedCount = 0;
   tgConsecFails      = 0;
   tgBackoffUntil     = 0;

   // Restore or clear persistent profit-floor lock, milestone state, and withdrawal cursor on live restarts
   if(!InTester())
   {
      string pfGv = GVPrefix() + "PFLOCK";
      string msGv = GVPrefix() + "MSTONE";
      string btGv = GVPrefix() + "BAL_T";
      if(InpResetProfitLock)
      {
         GlobalVariableDel(pfGv);
         GlobalVariableDel(msGv);
      }
      else
      {
         if(GlobalVariableCheck(pfGv) && GlobalVariableGet(pfGv) > 0.5)
            profitFloorLocked = true;
         if(GlobalVariableCheck(msGv))
            lastMilestoneHit = GlobalVariableGet(msGv);
      }
      if(GlobalVariableCheck(btGv))
         lastBalDealTime = (datetime)MathRound(GlobalVariableGet(btGv));
      else
         lastBalDealTime = TimeCurrent();
   }

   // M1: initialize EVERY handle slot to INVALID_HANDLE before any allocation
   for(int s = 0; s < MAX_SYMS; s++)
   {
      ichD1[s] = INVALID_HANDLE;
      klIchW1[s] = INVALID_HANDLE; klIchMN1[s] = INVALID_HANDLE;
      klAtrD1[s] = INVALID_HANDLE; klAtrW1[s]  = INVALID_HANDLE; klAtrMN1[s] = INVALID_HANDLE;
      for(int t = 0; t < TFS; t++)    ich[s][t] = INVALID_HANDLE;
      for(int l = 0; l < LEVELS; l++) atr[s][l] = INVALID_HANDLE;
   }

   symsCount = ParseSymbols(Symbols);
   if(symsCount <= 0)
   {
      Print("OnInit failed: no valid symbols in \"", Symbols, "\"");
      return(INIT_FAILED);
   }

   bool needKL    = InpKLTP || InpRevEnabled;
   bool needD1Atr = needKL || InpHTFD1Tenkan || InpHTFD1Cloud;
   for(int s = 0; s < symsCount; s++)
   {
      lastM1bar[s]         = 0;
      symBlockedUnknown[s] = false;
      lastEnvLogBar[s]     = 0;
      lastEnvLogMsg[s]     = "";
      holdUntil[s] = 0; lockDir[s] = 0; lockTier[s] = 0; lockLine[s] = 0.0; lockLi[s] = 0; lockBar[s] = 0;

      for(int l = 0; l < LEVELS; l++)
      {
         state[s][l]          = 0;
         entryPrice[s][l]     = 0.0;
         peakHigh[s][l]       = 0.0;
         peakLow[s][l]        = 0.0;
         peakRebuilt[s][l]    = false;
         peakFrom[s][l]       = 0;
         beMoved[s][l]        = false;
         exitNotified[s][l]   = false;
         revState[s][l]       = 0;
         revFiredI[s][l]      = -1;
         revFiredQ[s][l]      = -1;
         lastSkipLogBar[s][l] = 0;
         lastSkipLogMsg[s][l] = "";
         htfLogBar[s][l][0]   = 0;
         htfLogBar[s][l][1]   = 0;
         ResetKLMemory(s, l, false);
      }

      for(int t = 0; t < TFS; t++)
      {
         ich[s][t] = iIchimoku(syms[s], tfs[t], Tenkan, Kijun, SenkouB);
         if(ich[s][t] == INVALID_HANDLE) return(INIT_FAILED);
      }

      ichD1[s] = iIchimoku(syms[s], PERIOD_D1, Tenkan, Kijun, SenkouB);
      if(ichD1[s] == INVALID_HANDLE) return(INIT_FAILED);

      for(int l = 0; l < LEVELS; l++)
      {
         atr[s][l] = iATR(syms[s], tfs[l + 1], InpATRPeriod);
         if(atr[s][l] == INVALID_HANDLE) return(INIT_FAILED);
      }

      if(needD1Atr)
      {
         klAtrD1[s] = iATR(syms[s], PERIOD_D1, InpATRPeriod);
         if(klAtrD1[s] == INVALID_HANDLE) return(INIT_FAILED);
      }

      // M1: allocate ONLY non-duplicate KL handles (W1/MN1 Ichimoku + W1/MN1 ATR) when §75 is enabled
      if(needKL)
      {
         klIchW1[s]  = iIchimoku(syms[s], PERIOD_W1,  Tenkan, Kijun, SenkouB);
         klIchMN1[s] = iIchimoku(syms[s], PERIOD_MN1, Tenkan, Kijun, SenkouB);
         klAtrW1[s]  = iATR(syms[s], PERIOD_W1,  InpATRPeriod);
         klAtrMN1[s] = iATR(syms[s], PERIOD_MN1, InpATRPeriod);
         if(klIchW1[s] == INVALID_HANDLE || klIchMN1[s] == INVALID_HANDLE ||
            klAtrW1[s] == INVALID_HANDLE || klAtrMN1[s] == INVALID_HANDLE)
            return(INIT_FAILED);

         LoadSymKLState(s);
         for(int i = 0; i < KLN; i++)
         {
            klFormBar[s][i] = 0; klFormHi[s][i] = 0.0; klFormLo[s][i] = 0.0;
            for(int q = 0; q < 4; q++)
            {
               tchN[s][i][q] = 0; tchV[s][i][q] = 0.0; tchIn[s][i][q] = false;
               tchBar[s][i][q] = 0; tchBarHit[s][i][q] = false;
               revUsed[s][i][q] = false; revUsedV[s][i][q] = 0.0;
               if(i >= (int)InpKLMinTF) KLLoadLine(s, i, q);
            }
         }
      }
   }

   // C1: warn explicitly if running multi-position settings on a netting account
   long marginMode = AccountInfoInteger(ACCOUNT_MARGIN_MODE);
   if(marginMode == ACCOUNT_MARGIN_MODE_RETAIL_NETTING && (!InpOnePosition || (InpRevEnabled && !InpRevNoConflict)))
      Print(PCTime() + " | WARNING: account is NETTING mode — keep InpOnePosition=true and InpRevNoConflict=true");

   trade.SetDeviationInPoints(Slippage);
   trade.SetExpertMagicNumber(MAGIC);
   LoadTelegramConfig();
   SyncStateFromPositions();
   trkCount = 0;
   TrackOpenPositions();
   RefreshAccountGuards();
   WriteHeartbeat(true);
   Telegram(PCTime() + " | Ichimoku VPS EA (§89 stall fix, §98 close alerts) started on " + Symbols +
            " (magic " + IntegerToString(MAGIC) + ")");
   return(INIT_SUCCEEDED);
}

void OnDeinit(const int reason)
{
   for(int s = 0; s < symsCount; s++)
   {
      for(int t = 0; t < TFS; t++)
         if(ich[s][t] != INVALID_HANDLE) { IndicatorRelease(ich[s][t]); ich[s][t] = INVALID_HANDLE; }
      if(ichD1[s] != INVALID_HANDLE)    { IndicatorRelease(ichD1[s]);    ichD1[s]    = INVALID_HANDLE; }
      for(int l = 0; l < LEVELS; l++)
         if(atr[s][l] != INVALID_HANDLE) { IndicatorRelease(atr[s][l]); atr[s][l] = INVALID_HANDLE; }
      if(klIchW1[s] != INVALID_HANDLE)  { IndicatorRelease(klIchW1[s]);  klIchW1[s]  = INVALID_HANDLE; }
      if(klIchMN1[s] != INVALID_HANDLE) { IndicatorRelease(klIchMN1[s]); klIchMN1[s] = INVALID_HANDLE; }
      if(klAtrD1[s] != INVALID_HANDLE)  { IndicatorRelease(klAtrD1[s]);  klAtrD1[s]  = INVALID_HANDLE; }
      if(klAtrW1[s] != INVALID_HANDLE)  { IndicatorRelease(klAtrW1[s]);  klAtrW1[s]  = INVALID_HANDLE; }
      if(klAtrMN1[s] != INVALID_HANDLE) { IndicatorRelease(klAtrMN1[s]); klAtrMN1[s] = INVALID_HANDLE; }
   }
}

datetime lastSlowLog = 0;

// §89: time every pass so a blocking call can never again go unnoticed
void OnTick()
{
   ulong t0 = GetTickCount64();
   ProcessTick();
   if(InpSlowPassWarnSec <= 0 || InTester()) return;
   ulong ms = GetTickCount64() - t0;
   if(ms < (ulong)InpSlowPassWarnSec * 1000) return;
   datetime now = TimeGMT();
   if(lastSlowLog != 0 && now - lastSlowLog < 3600) return;
   lastSlowLog = now;
   Print(PCTime() + " | WARNING: slow pass (§89): one OnTick took " + DoubleToString(ms / 1000.0, 1) + " s");
}

void ProcessTick()
{
   bool synced = false;
   bool guardsRefreshed = false;

   for(int s = 0; s < symsCount; s++)
   {
      // H4: direct O(1) per-symbol M1 bar close check (replaces global lastMinuteKey)
      datetime bar1 = iTime(syms[s], PERIOD_M1, 1);
      if(bar1 <= 0 || bar1 == lastM1bar[s]) continue;
      lastM1bar[s] = bar1;

      if(!synced)
      {
         int    prevSt[MAX_SYMS][LEVELS];
         long   prevPid[MAX_SYMS][LEVELS];
         double prevLine[MAX_SYMS][LEVELS];
         int    prevLi[MAX_SYMS][LEVELS];
         for(int a = 0; a < symsCount; a++)
            for(int l = 0; l < LEVELS; l++)
            {
               prevSt[a][l]   = state[a][l];
               prevPid[a][l]  = posId[a][l];
               prevLine[a][l] = tpLine[a][l];
               prevLi[a][l]   = tpLi[a][l];
            }
         SyncStateFromPositions();
         synced = true;
         if(InpKLTP)
            for(int a = 0; a < symsCount; a++)
               for(int l = 0; l < LEVELS; l++)
                  if(prevSt[a][l] != 0 && state[a][l] == 0)
                     DetectBrokerTP(a, l, prevSt[a][l], prevPid[a][l], prevLine[a][l], prevLi[a][l]);
      }

      if(!guardsRefreshed)
      {
         RefreshAccountGuards();
         WriteHeartbeat(false);
         guardsRefreshed = true;
      }

      // M4: do not hammer broker with orders/modifies while disconnected, AutoTrading off, or market closed
      string envWhy = "";
      if(!TradeEnvironmentOK(s, envWhy))
      {
         LogEnvOnce(s, envWhy);
         continue;
      }

      // M2: reset per-bar alignment + key-level cache once for this symbol
      ResetBarCache(s);

      // Track levels that exited on this M1 bar (M4: prevent same-bar exit -> immediate re-entry whipsaw)
      bool exitedThisBar[LEVELS];
      for(int l = 0; l < LEVELS; l++) exitedThisBar[l] = false;

      // #2 Milestone profit-floor lock: flatten every trend & reversal position and stay paused
      if(profitFloorLocked)
      {
         for(int l = 0; l < LEVELS; l++)
            if(state[s][l] != 0 && ExitLevel(s, l, "profit floor lock"))
               exitedThisBar[l] = true;
         if(HasAnyRevPosition(s))
            CloseAllReversals(s, "profit floor lock");
         continue;
      }

      // C2: Friday weekend flat closes every trend and reversal position
      if(FridayFlatNow())
      {
         for(int l = 0; l < LEVELS; l++)
            if(state[s][l] != 0 && ExitLevel(s, l, "Friday weekend flat"))
               exitedThisBar[l] = true;
         if(HasAnyRevPosition(s))
            CloseAllReversals(s, "Friday weekend flat");
         continue;
      }

      // Exits, key-level TP and profit protection per level (M5: single SL/TP modify per ticket)
      for(int l = 0; l < LEVELS; l++)
      {
         if(state[s][l] != 0 && InCloudTouch(s, l + 1, state[s][l]))
         {
            if(ExitLevel(s, l, "kumo touch")) exitedThisBar[l] = true;
         }

         if(InpRejectionExit && state[s][l] != 0)
         {
            int rj = RejectionCandle(s, l + 1);
            if(rj != 0 && rj == -state[s][l])
               if(ExitLevel(s, l, "rejection")) exitedThisBar[l] = true;
         }

         if(state[s][l] != 0)
         {
            bool klExited = false;
            ManageLevelProtectionAndTP(s, l, klExited);
            if(klExited) exitedThisBar[l] = true;
         }
      }

      // §75 reversals, touch tracking and re-entry lock release
      if(InpRevEnabled && (InpRevFirstTouch || InpRevOncePerLine)) KLUpdateTouches(s);
      if(HasAnyRevPosition(s)) ManageReversals(s);
      if(InpKLTP) KLReleaseLock(s);

      bool klHold   = InpKLTP && TimeCurrent() < holdUntil[s];
      bool revFired = false;

      string blockWhy = EntryBlockReason(s);
      int    topTier  = -1;
      int    topDir   = 0;
      string topVia   = "--";
      double topLots  = 0.0;

      if(blockWhy == "")
      {
         for(int l = LEVELS - 1; l >= 0; l--)
         {
            if(state[s][l] != 0)
            {
               if(InpOnePosition) break;      // C1: running tier blocks itself & all smaller tiers
               continue;
            }
            if(l == 0 && !InpM5Tier) continue;
            if(InpNoSameBarReentry && exitedThisBar[l]) continue;

            int st = ChainAligned(s, l + 1);
            if(st == 0) continue;
            if(InpCloudBiasEnabled && !LevelCloudBiasOK(s, l, st)) continue;

            string via = "--";
            if(!EntryBiasOK(s, l, st, via)) continue;

            // §85 D1 trend scope: all tiers when InpD1TrendAllTiers = true, else H4 tier only
            if((InpD1TrendAllTiers || (l == LEVELS - 1 && InpD1Filter)) && DailyAlignCached(s) != st)
               continue;

            // §75 reversal path (isolated from open trend trades when InpRevNoConflict = true)
            if(InpRevEnabled && revState[s][l] == 0 && l >= InpRevMinTier && l <= InpRevMaxTier &&
               TryReversal(s, l, st))
            {
               revFired = true;
               continue;
            }
            if(revFired) continue;

            // H2: use 'continue' (not 'break') so klHold does not asymmetrically depend on H4 alignment
            if(klHold) continue;
            if(InpRevNoConflict && HasAnyRevPosition(s)) continue;
            if(InpKLTP && lockDir[s] == st && (InpKLLockAllTiers || l <= lockTier[s])) continue;

            // §86 HTF loss filters (ValidPx-hardened): skip blocked tier, smaller tier may still open
            string htfWhy = HTFLossBlock(s, l, st);
            if(htfWhy != "")
            {
               HTFLogBlock(s, l, st, htfWhy);
               continue;
            }

            // M6: validate sizing BEFORE closing smaller tiers on supersede
            string sizeWhy = "";
            double lots = RiskLots(s, l, st, sizeWhy);
            if(lots <= 0.0) { LogSkipOnce(s, l, sizeWhy); continue; }

            topTier = l;
            topDir  = st;
            topVia  = via;
            topLots = lots;
            break;
         }
      }

      if(revFired)
      {
         KLMarkFired(s);
         ManageReversals(s);
      }

      if(topTier >= 0)
      {
         // Close any smaller tiers still running (C4: broker close FIRST, notify AFTER)
         for(int l = 0; l < topTier; l++)
         {
            if(state[s][l] != 0)
            {
               if(CloseLevelPositions(s, l))
               {
                  state[s][l]        = 0;
                  exitNotified[s][l] = false;
                  ResetKLMemory(s, l, true);
                  NotifyAll(PCTime() + " | Close " + syms[s] + " " + tfName[l + 1] +
                            " (superseded by " + tfName[topTier + 1] + ")" +
                            ClosedResultText());
               }
               else
               {
                  string warn = PCTime() + " | " + syms[s] + " " + tfName[l + 1] +
                                " superseded by " + tfName[topTier + 1] + " but still open — will retry";
                  Print(warn);
                  if(!InpQuietRetries || !exitNotified[s][l])
                  {
                     exitNotified[s][l] = true;
                     SendNotification(warn);
                     Telegram(warn);
                  }
               }
            }
         }

         // Re-check margin after lower tiers freed margin (C2: skip if lotMin still doesn't fit)
         if(!CapLotsToMargin(syms[s], (topDir == 1), topLots))
         {
            LogSkipOnce(s, topTier, "insufficient free margin for min lot");
            continue;
         }

         if(!OpenLevel(s, topTier, topDir, topLots, topVia))
         {
            string fail = PCTime() + " | " + syms[s] + " " + tfName[topTier + 1] +
                          " entry signal but order failed, retcode " + IntegerToString(trade.ResultRetcode());
            Print(fail); Telegram(fail);
         }
      }
   }

   if(synced)
   {
      TrackOpenPositions();
      ReportOtherCloses();
   }
}
//Fear God and Live
