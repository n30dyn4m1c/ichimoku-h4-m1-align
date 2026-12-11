# Manual Trading Rules

Rules for reading and trading Ichimoku by hand, in line with the live EA. They
include the parts that are hard to code. "§" numbers point to
[EXPERIMENTAL-NOTES.md](experiments/EXPERIMENTAL-NOTES.md).

| Label | Meaning |
|---|---|
| **[EA]** | The live build does this |
| **[Tested]** | Measured in the notes, mostly by simulation on gold |
| **[Judgment]** | Opinion, not tested |

The rules have not been tested together as one system. Paper trade them first.

## 1. H4 bias

1. **Use only the last closed H4 candle.** Buy bias: it closed above the
   tenkan, kijun and cloud, and its chikou is above the candle, tenkan, kijun
   and cloud 26 bars back. Reverse for sells. Anything else is flat. [EA]
2. **That bias holds until the next H4 close.** Ignore flips inside the
   candle. H4 normally closes at 1, 5 and 9 AM/PM New York time, an hour off
   for a few weeks around the clock changes.
3. **If the forming candle disagrees with the closed one, stand aside.** It
   can confirm a bias, never create one. [the idea behind §33]
4. **Write down the flip price before the close:** the furthest line price
   must close beyond. A close that barely clears it is flat. [Judgment]
5. **D1 must agree.** [EA] The strongest filter: profit factor 1.42 to 1.92.
   [Tested, §86]
6. **If H4 is flat, do not scalp.** The EA can use H1 instead, but on M5
   those were the weak trades. [Tested, §48]

## 2. Location

7. **Skip M15 and M30 trades within 1 ATR(H4) of the H4 cloud.** They lost in
   every year from 2023 to 2026. [EA; Tested, §86]
8. **Do not chase** more than 4.5 ATR(H4) from the H4 kijun. [EA on H1 and H4
   trades; Tested, §86]
9. **Do not enter just in front of a flat H4, D1 or W1 line.** See section 5.
   [Tested, small gain, §78]

## 3. Entry

10. **M1 is the trigger, not the reason.** M1, M5 and M15 must all agree, with
    the M1 cloud twisted the trade's way now and at its far end. [EA]
11. **The best pullback is to the H4 kijun.** Buys won 62% when the touching
    candle closed back above it, and 27% when it closed below. [Tested on
    proxy data, §7]
12. **Missed it? Wait for the next setup.** Never fade the trend to catch the
    pullback.

**Pure M1 scalping had no edge:** M1/M5 breakouts won about 48% at 1:1 (§68).
That test had no H4 filter, so M1 scalps with a closed H4 bias are untested.
Use M1 to time M15 or higher trades.

## 4. Exit

13. **Set a hard stop at entry and never widen it.**
14. **Exit when price touches the trade timeframe's cloud.** On M15 and M30,
    go to break-even at +1 ATR, then trail 1 ATR behind the peak from +2 ATR.
    On H1 and H4 the EA starts both at +0.5 ATR. [EA]
15. **Take profit at the next H4, D1 or W1 line.** Re-enter the same way only
    after *that line's timeframe* closes beyond it. Realigned lower
    timeframes are too early. [EA; Tested, §75]

## 5. The flat kijun

Trade *to* the flat kijun, stand aside *at* it, and trade *away* from it only
after two closes.

A flat kijun means its 26-bar high-low midpoint has not changed. A clear close
above the kijun shows that price **is** above equilibrium, not that it will
stay there. Only about 40% of H4 line touches ended with an H4 close beyond
the line (§75).

### The magnet: price drawn to a flat kijun

1. **Only take it with the trend.** H4 and D1 agree and the flat kijun is
   *ahead* of price, such as a D1 kijun above an H4 uptrend. [Judgment; not
   tested as its own entry]
2. **The kijun is the target, not the entry.** Enter with at least 1 ATR of
   the trade timeframe left to the line. If price is already close, it is too
   late.
3. **Take the full profit at the touch.** After touching an H4 line, price
   pulled back further than it ran on 58% of the time. [Tested, §75]
4. **Do not trade against the trend to reach the kijun.** Price returned to
   the H4 kijun in 97% of cases, but fading the breakout to get there won 0 of
   13. [Tested on proxy data, §7]

### The whiplash: price at the kijun

5. **No trades within 1 ATR(H4) of a flat H4 or D1 kijun**, in either
   direction, until the continuation rules below are met. M1 to M15 crosses
   mean nothing here.
6. **Mark the top and bottom of the chop.** While price is inside, there is no
   bias. [Judgment]

### The continuation: price has decided

7. **One close beyond is a warning, two is the signal.** Wait for two H4
   closes beyond the kijun, at least one by 0.3 ATR(H4). Going from one close
   to two cut continuations that hit the tight stop from 181 to 79. [Tested,
   §78; not in the live build]
8. **For a D1 kijun, a D1 close is stronger evidence** than an H4 close.
9. **Check that the kijun starts to turn the trade's way.** While flat it can
   still pull price back. [Judgment]
10. **Check what is next.** The chikou needs clear space, and the next H4, D1
    or W1 line should be at least 1 ATR away. [Judgment]
11. **Enter on M1/M5 realignment** with the stop on the other side of the
    chop. If H4 closes back through the kijun, get out. [Judgment]

## 6. What is hard to code [Judgment]

- **Chikou space:** skip if it is about to run into old candles or cloud.
- **Cloud quality:** prefer a thick, sloping future cloud. A thin or
  repeatedly twisting one means a range.
- **Flat tenkan and kijun close together:** no trend, no trade.
- **Reaction at a line:** strong closes beyond it matter, wicks do not.
- **News:** no new entries just before major US releases.
- **Not triggers:** PO3 levels and intraday kihon times showed no reliable
  edge. [Tested, §68, §93–95]

## 7. Discipline [Judgment]

- Risk 0.5–1% per trade, not the EA's percentages.
- One position at a time. Stop for the day after two losses.
- Never add to a loser or raise size after a good week.
- Do not trade by hand on the EA's account: manual trades use the margin and
  equity it sizes from.

## 8. Paper-trade log

For each trade, write down the H4 bias before the close, the bias after it,
the judgment rule used and the result in R. Rules that keep helping are the
ones worth coding.
