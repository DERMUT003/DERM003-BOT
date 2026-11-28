"""
================================================================================
 XAUUSDm EXPANSION & REVERSAL TRADING BOT — V7.1 "QUALITY ENTRY"
 (V7.1 rationale: see the V7.1 block above vf_zone_flow; V7.0 notes follow)
================================================================================
 V7.0 — WHY V6.2 DID NOT IMPROVE PROFITABILITY (6 logs, 26 Oct - 4 Nov 2026)
  * The volume gate was a net LOSS-MAKER: VOL_NO_CONFIRM blocked 125 setups that
    would have averaged +0.20R each (+25.4R) while the trades it passed averaged
    ~0R. 7% of reads passed. Zone "buy share" had mean 49.4% / sd 5.4%, so a 53%
    line was noise. The share also mirrored price direction (lagging), and
    "absorption" fired on tick-count spikes (rvol 2.9x with only 48% buyers).
  * This broker's MT5 feed has NO real volume and NO buy/sell flags: buy/sell
    volume can only be ESTIMATED. V7 says so, estimates it better, and measures
    whether the estimate predicts anything before trusting it.
  * See the V7 block above vf_zone_flow() for the full design. Run
    `python <file> --selftest` first.  New files written next to the script:
    v7_evals_SPACE.csv (features per evaluation) and v7_calib_store_SPACE.csv (live flow
    features used for calibration).
================================================================================
================================================================================
 XAUUSDm EXPANSION & REVERSAL TRADING BOT — V6.0 (previous header follows) "VOLUME SENTINEL"
================================================================================
 V6.0 CHANGE SUMMARY — forensic review of the V5.0 week logs, Wed 14 - Fri 23 Oct 2026
 (7 logs, 143k lines, 17 fired trades).

 ------------------------------------------------------------------------------
 1. THE TRADE LEDGER (log times; fire -> outcome)
 ------------------------------------------------------------------------------
   Wed 14 13:21 REV SELL  +$5.40  WIN     Wed 14 15:03 REV BUY   +$1.54  WIN
   Thu 15 15:21 EXP BUY  -$17.40  LOSS    (planned 1R was $11.45 — see RC5)
   Mon 19 12:35 REV SELL  +$2.30  WIN
   Tue 20 13:57 EXP SELL  -$7.75  LOSS    Tue 20 16:19 REV BUY   +$4.58  WIN
   Tue 20 19:40 REV BUY   -$7.00  LOSS    Tue 20 22:16 REV SELL  open at log end (-0.20R)
   Wed 21 07:18 REV BUY   -$8.13  LOSS    Wed 21 08:17 REV BUY   +$1.75  WIN
   Wed 21 09:33 REV BUY   -$8.12  LOSS
   Thu 22 15:18 REV SELL  +$2.41  WIN     Thu 22 17:59 REV SELL  +$3.22  WIN
   Fri 23 09:00 REV SELL  +$0.70  WIN (trailing stop, scratch)
   Fri 23 13:20 REV BUY   outcome NOT LOGGED (the log goes silent 13:59-15:58 with
                          this trade open; last print -0.51R, peak only +0.03R)
   Fri 23 16:15 REV BUY   -$9.86  LOSS    Fri 23 20:06 EXP SELL  +$3.82  WIN
   RESOLVED: 15 trades, 9W / 6L = 60% win rate, +$25.72 won, -$58.26 lost,
   NET -$32.54. Average win $2.86 vs average loss $9.71 (payoff 0.29, profit
   factor 0.44). At that payoff the bot needs a ~77% win rate just to break
   even; it had 60%. (Sample is small — read the correlations as strong
   leads, not proof.)

 ------------------------------------------------------------------------------
 2. WHY IT MISFIRED — ROOT CAUSES
 ------------------------------------------------------------------------------
  RC1  THE VOLUME INPUT WAS BROKEN, SO THE BOT WAS TRADING VOLUME-BLIND.
       Ticks were fetched for only the last 600 SECONDS, so m1["delta"] was
       non-zero for ~10 of 1,500 bars and 0.0 for the rest. Every normaliser
       (m1["delta"].iloc[-50:-1].abs().mean()) was therefore ~5x too small and
       tanh(delta / tiny) pinned "orderflow" at +/-1.00 — the Vettor's
       order-flow reading was exactly +1.00 on 15 of the 17 fires (winners and
       losers alike), i.e. it carried no information. Unchanged ticks also inherited the previous sign
       (ffill), turning "delta" into little more than a tick count.
  RC2  THE ONE VOLUME-DERIVED INPUT THAT DID VARY WAS RIGHT — AND IGNORED.
       The Vettor's side-aligned "footprint" (absorption) reading:
         footprint >= +0.68 ......  7 wins / 1 loss   net +$13.45
         footprint <= -0.50 ......  2 small wins / 5 losses  net -$45.99
       5 of the 6 resolved losses (Thu15, Tue19:40, Wed07:18, Wed09:33,
       Fri16:15) were entered with footprint at -0.97 .. -1.00 — i.e. the tape
       said the other side was in control at the extreme and the bot bought /
       sold into it anyway. That gap alone is the whole week's loss.
  RC3  LOSERS NEVER WORKED. 5 of 6 resolved losers peaked at <= +0.03R before
       reversing to the stop (the sixth peaked +0.19R). These were not "good
       trades that got unlucky" — they were entries with no buyer/seller
       follow-through at the entry region. Winners typically moved at once.
  RC4  COUNTER-TREND REVERSAL BUYS IN A DOWN-LEG. Gold fell 4168 -> 3998 over
       the week. Reversal SELLs (with the leg): 5 wins, 0 losses (+1 still open).
       Reversal BUYs (against it): 3 wins / 4 losses (+1 unlogged). Counter-
       trend fades need proof of real buyers at the low; the bot had none.
  RC5  NEGATIVE PAYOFF GEOMETRY. Planned rewards were 0.15-0.6R against 1R
       stops (e.g. Wed 21 08:17: 1.74 pts of target vs 6.71 pts of stop), and
       the V5 net-R:R floor was only 0.15R. A 0.3R average win cannot pay for
       a 1R average loss. One loss (Thu 15) realised $17.40 against a planned
       $11.45 (slippage/gap through the stop).
  RC6  GATES THAT COST MONEY. The V5 shadow audit (107 shadow records) shows
       RANGE_BREAKOUT skipped 8 winners in 10 (+1.92R), TRIGGER_QUALITY
       skipped 7 in 8 (+0.47R), NO_PULLBACK / NO_CONFIRMATION cancelled ~30
       qualified setups, and the loss-lock / same-side guard blocked 9 winners
       in 16. Meanwhile the analyzer rejected 1,773 reversal candidates with
       "lacks rejection / displacement / CHoCH" — structure-only tests that a
       volume absorption read can legitimately replace. Result: ~2.4 trades a
       day, almost all of them low-reward.
  RC7  OPERATIONAL. (a) _modify_sl() sent "tp": 0.0, silently deleting the
       broker take-profit the first time the stop was moved to break-even;
       (b) the Fri 23 log goes dark for two hours with a live position, with
       no watchdog and no reconnect; (c) a $1000 daily-loss switch and a -15%
       V5 daily halt could stop the bot from trading at all.

 ------------------------------------------------------------------------------
 3. WHAT V6.0 CHANGES
 ------------------------------------------------------------------------------
  V6.1  VOLUME FLOW ENGINE (vf_* functions, CFG.V6_*). Real aggressor-side tick
        classification over a 75-minute tick window (fixes RC1 for every legacy
        input too), a buy/sell volume split for EVERY bar, net buyer/seller
        volume INSIDE any price band, a rolling volume profile (POC, high-volume
        walls, low-volume vacuums), and a per-bar [VOLZONE] report of net
        volume at every important zone near price (swings, EQH/EQL, OB, FVG,
        supply/demand, VWAP, POC).
  V6.2  STRICT VOLUME ENTRY GATE. No entry unless the entry REGION shows (a)
        live volume, (b) buyer/seller dominance >= 56% on the entry side,
        (c) the latest bars agreeing, (d) no opposing dominance >= 62%, and (e)
        reversal: absorption at the extreme / breakout: expansion volume. It is
        checked at signal time, re-checked on the reaction bar before the order
        is sent, and place_batch() itself refuses any order without a
        confirmed volume read. Fails closed.
  V6.3  VOLUME-AWARE EXHAUST TARGET. Targets are picked from the obstacle
        ladder + the volume profile: stop short of the first obstacle that
        leaves >= 0.60R; stop before a high-volume wall; when flow is strong
        look THROUGH a too-close obstacle to the next one instead of skipping
        the trade; cap scales 1.2R -> 2.4R with flow strength. Net-R:R floor
        raised 0.15R -> 0.50R (0.40R on strong flow). While in a trade, if
        volume still pushes as price nears the target, the target is EXTENDED
        and half the open profit is locked instead of closing a runner early.
  V6.4  MORE QUALITY TRADES, NOT FEWER. (a) New third engine "vol-zone":
        price taps an important zone, a reaction bar closes away from it, and
        the zone's own net volume agrees -> a trade, with a zone-anchored stop.
        (b) Volume replaces structure-only tests where it is better evidence:
        absorption satisfies "rejection/CHoCH" and counts as a 7th confluence
        vote. (c) RANGE_BREAKOUT / TRIGGER_QUALITY / LTF_OPPOSITION are waived
        only when volume flow is strong. (d) NO_PULLBACK / NO_CONFIRMATION
        cancels become a volume RELEASE when flow is strong. (e) cooldowns
        4/10/12 -> 2/3/4 bars.
  V6.5  NO DAILY LOSS LIMIT, NO LOSS LOCK. MAX_DAILY_LOSS_USD and the V5 daily
        halt are gone; the 2-loss lock is gone. Loss memory now works only by
        RAISING THE VOLUME BAR (+0.05 score per consecutive loss, max +0.15,
        +0.05 more for the same side) — the bot keeps trading, but only on
        better volume. Open trades are still closed only by stop or target.
  V6.7  (V6.1 release) ALWAYS-ON BIG-VOLUME TRACKER. Every closed bar, in or out of a trade, the
        bot scans the last 1/2/3/5 bars for BIG NET buyer or seller volume at ANY price — one side
        owning >= 62% of volume, >= 1.25x normal volume, net volume >= 2 robust-sigmas above the
        last 200 bars, and price actually driving with it. Each surge is logged ([VOLSURGE]),
        remembered for 60 bars as a support/resistance zone (it joins the [VOLZONE] report and the
        zone engine), and the new vol-surge engine arms an entry INSIDE the surge zone (a retest
        40% back from its extreme, stop beyond the surge origin) — or enters on the volume bar if
        the pullback never comes and flow stays strong. No structure label is needed.
  V6.8  (V6.2 release) ANTI-SILENCE, from the Mon 26 Oct log (17:31-21:43, 1 trade-worthy signal
        in 4 hours): (a) rvol floor 0.80 vs a busier 120-bar median blocked every evening bar
        (rvol3 sat at 0.5-0.8) -> 0.50; (b) 53-56% buyer/seller imbalance is NORMAL in a quiet
        tape, but 56% was required -> 53%; (c) score floor 0.20; (d) the volume-aware target is now
        computed BEFORE the net-R:R check (planned 0.2-0.5R from the old nearest-obstacle target
        was failing 0.50R even when volume was fine); (e) loss memory now EXPIRES after 60 min (it
        lasted until the next win, which an idle bot can never get); (f) idle relaxation: no
        entry for 45 min -> thresholds relax one step (max 3, hard floors, safety vetoes never
        relax); (g) TRIGGER_QUALITY / RANGE_BREAKOUT waived on ordinary volume confirmation;
        (h) expansion accepts one-sided aligned volume without a 1.15x spike; (i) a
        [HEARTBEAT] line every 15 min says exactly WHY nothing traded.
  V6.6  FIXES. _modify_sl keeps the broker TP; main-loop watchdog (stall log +
        MT5 re-initialise after repeated empty fetches).
  HONEST CAVEATS. 15 resolved trades is a small sample; the footprint/volume
  correlation is strong but not statistical proof. XAUUSD CFD "volume" is TICK
  volume (no real contracts), so buy/sell volume is an aggressor-tick estimate.
  The new thresholds (V6_*) are starting points — the V5 journal/shadow audit
  keeps running, so after a week run `python <file> --report` and tune from the
  gate-by-gate counterfactuals. Run `python <file> --selftest` first.
  Test on DEMO before any live use.

================================================================================
 V5.0 (previous release) header follows.
================================================================================
 XAUUSDm EXPANSION & REVERSAL TRADING BOT — V5.0 "SENTINEL"
================================================================================
 V5.0 CHANGE SUMMARY — forensic review of V4.5 live logs, Mon 05 - Thu 08 Oct 2026
 (37 real trades: 24 W / 13 L, net -$14.88, profit factor 0.88; Tue +$23.94,
 Mon +$0.43, Wed -$13.30, Thu -$25.95). Full ledger + evidence is in the
 accompanying V5_0_FORENSIC_REPORT.md. Root causes found, and the V5 answer:

  RC1 NEGATIVE PAYOFF GEOMETRY. Average win 0.40R ($4.37) vs average loss 0.92R
      ($9.21); mean planned reward 0.51R needs a 66% win rate, achieved 64.9%.
      Costs (spread $0.24/oz) tip it negative. The V4.0j comment calls 0.22R
      "the number that made the bot mathematically unprofitable" — and V4.1
      set it back to 0.22. -> V5_MIN_NET_RR: planned R MINUS costs >= 0.15R (a
      stale-target floor; raising it to 0.30 cost more winners than losses in
      replay), checked at signal time AND again at the real fire price.
  RC2 THE SCORE CANNOT RANK SETUPS. Winners averaged 0.578, losers 0.581
      (AUC 0.55). 56% of order-flow inputs sit at +/-1.00; RSI divergence is
      "YES" on 64% of bars, so "4 confluences" is cheap; the sweep trigger
      fires on 92% of bars. -> decisions now rest on explicit structural
      gates (below) plus a transparent A/B grade, not on the saturated score.
  RC3 "MOMENTUM-BOS" TRIGGERS ARE NOT DISPLACEMENT. 7 trades fired on a bar
      whose range was BELOW ATR(M1) (bodies as small as 3-7%): 3W/4L, -$29.44.
      -> TRIGGER_QUALITY gate.
  RC4 CONTINUATION INTO LIVE OPPOSING STRUCTURE / CHOP. Expansion entries with
      M1 and M3 both opposing, and breakouts in a 'range' regime, lost every
      time (4 trades, -$47.64, 0 winners). -> LTF_OPPOSITION, RANGE_BREAKOUT.
  RC5 FADES WITH NO STRUCTURE SHIFT. A reversal with neither CHoCH nor
      measured deceleration relies only on distance-from-mean measures.
      -> REV_NO_STRUCTURE_SHIFT.
  RC6 REPEATING THE SAME LOSING IDEA. Wed 18:01/18:51/19:41 SELLs into a V-bounce
      and Thu 16:02/16:27 SELLs: the 10-minute cooldown is not loss-aware.
      Four straight losses on Wed cost $35.97 (29% of equity). -> V5Guard.
  RC7 THE "WATCH" NEVER WATCHED. 17 of 30 limit fills came on the very next bar;
      the 30 limit fills went 18W/12L for -$34.83. Three timeout market-
      releases kept a stale target (0.10-0.13R of reward left). -> retest-
      confirm entry; stale setups are CANCELLED, not chased.
  RC8 SIZING vs ACCOUNT. $13 risk on ~$100 = 13%; the 0.01-lot floor pushed two
      losses to $13.33 and $16.30. -> equity-proportional risk + RISK_CAP.
  RC9 PATCHING FROM 2-3 DATA POINTS. Each release added gates from a handful of
      trades, with no way to learn whether a gate helped. -> V5 SHADOW tracker
      and JSONL journal: every blocked/cancelled setup is followed and scored,
      so each gate is audited by its own counterfactual, and buckets with a
      statistically negative record are QUARANTINED automatically.

 DELIBERATE CHANGES TO PRIOR INSTRUCTIONS (switchable in CFG.V5_*): V4.1 said
 "no frequency change, no circuit breaker". V5 reduces frequency (replaying the
 gates on the 37 logged trades keeps ~15) and reintroduces an ENTRY-SIDE
 loss-streak guard. Exits are untouched: a trade still closes ONLY on its
 stop-loss or its target. HONEST CAVEAT: the gates were derived from 37
 in-sample trades; expect the replay's improvement to shrink out of sample.
 The shadow audit exists precisely so the next review can tell which gates
 earned their keep. Run:  python <file> --selftest   and   python <file> --report

================================================================================
 V4.5 (previous release) header follows.
================================================================================
 V4.5 CHANGE SUMMARY — forensic review of a 3-WAY PARALLEL run of V4.2, V4.3,
 and V4.4 across Wed/Thu/Fri 30-Sep to 02-Oct-2026 (9 logs, ~90,000 lines).
 Wed/Thu/Fri totals: V4.2 -$44.90, V4.3 -$77.72, V4.4 -$85.93 — every version
 lost money overall, and V4.4 (the most recently "fixed" one) was the worst.
 --------------------------------------------------------------------------
 FIRST, A FINDING THAT ISN'T A CODE BUG AT ALL, AND MATTERS MORE THAN ANY OF
 THEM: on Friday, V4.2's log shows "Batch CLOSED: reason=STOP_OUT(margin)" at
 16:08, followed by a four-hour cascade of "Order rejected retcode=10019
 comment=no money" every time it correctly found a new setup. V4.4's Friday
 log shows the identical pattern starting 18:49. The trading ACCOUNT ran out
 of free margin mid-afternoon — almost certainly because three bot instances
 were drawing on the same account at once, so each one's open risk ate into
 a shared, limited pool of capital. A bot cannot out-think a margin call: no
 amount of smarter entry logic fixes an account that has no money left to
 place the next (good) trade with. Recommendation, separate from everything
 below: run each version on its own funded account, or one bot at a time,
 for any comparison to be fair. This alone likely explains a meaningful share
 of "every version failed badly" on that particular day.

 WHAT THIS RELEASE ACTUALLY CHANGES — three mechanisms, all aimed at the
 same thing you described: a bot that watches before it commits, understands
 liquidity has a hierarchy, and tells a pullback apart from a reversal using
 the market's own next few bars rather than guessing at the moment of entry.

 V4.5a — ARM & WATCH (the central change; see the CFG.ARM_WATCH_* block and
   Executor._check_arm_invalidation for the full reasoning). Every confirmed
   signal — expansion AND reversal, not just extended ones as before — is now
   armed as a pullback-limit order and WATCHED for up to 4 bars rather than
   fired at market immediately. Two things end that wait: a fill at the
   better price (unchanged from the old anti-chase), or genuine invalidation
   — a real displacement bar closing meaningfully back through the signal's
   own origin level, which means the "reversal" was actually a pullback and
   the prior trend just resumed, or the "breakout" was a fakeout snapping
   back into range. On invalidation the order is CANCELLED, not released at
   market — the one case this mechanism can skip an already-qualified
   signal, and only because the market itself argued against it while
   waiting. If neither happens, it still releases at market on timeout,
   exactly as before — a setup is never starved of its entry by patience
   alone, only by the market actively disagreeing.
 V4.5b — LIQUIDITY HIERARCHY (bigger_pool_beyond()). A reversal firing on a
   swept liquidity pool now also checks whether a BIGGER, still-untapped
   equal-high/equal-low cluster sits just beyond the one just taken. Real
   order flow often clears the near pool before running to a bigger, more
   obvious one — a reversal betting the move is over while a larger draw
   still sits ahead needs the same strong-trend confluence bar already used
   for a fast (ADX) or persistent (HTF-streak) trend, for the same reason:
   weak evidence shouldn't be enough to fight a strong pull in either case.
 V4.5c — RISK_PER_TRADE_USD nudged $15.00 -> $13.00. Not a new rejection —
   a calibration. MT5's 0.01 minimum lot step means a wide structural stop
   sometimes can't be sized down to the exact risk target; V4.4's Friday log
   shows two losses realized at $19.69 and $19.89 against a $15 target
   (31-33% over) purely from that rounding. Lowering the target pulls the
   floor-bound worst case back toward a less costly number without turning
   away a single setup.

 WHAT THIS RELEASE DELIBERATELY DOES NOT CLAIM: this is not machine learning,
 and the bot does not rewrite its own rules from its own trade history
 intraday. That is a materially different, much higher-risk undertaking (see
 the earlier discussion in this conversation about why auto-flipping
 direction on pattern-matched past losses is dangerous on the trade volumes
 a single account produces). What V4.5 adds is deterministic, inspectable
 market-structure logic — grounded in real SMC/ICT concepts your own logs
 evidenced a need for — not a statistical model trained on outcomes. Every
 one of its decisions is logged with the reasoning behind it, same as every
 release before it.

================================================================================
 V4.4 CHANGE SUMMARY (superseded in part above — kept for the full record)
 --------------------------------------------------------------------------
 THE FIND: every reversal loss the two bots had IN COMMON — meaning the same
 setup on the same market, so not noise — was the SAME mechanical failure:

   15:24:03, both bots, same bar: the EXPANSION engine is asked for a SELL
   first and correctly refuses —
     "Reject: quality gate — expansion SELL vs HTF majority bullish
      {15: 'bullish', 16385: 'neutral'}"
   One signal later, on the SAME bar, the REVERSAL engine is asked for a
   SELL and FIRES — fading the exact same bullish HTF majority the
   expansion engine just refused to fight. It lost -$13.57 / -$10.67.
   16:27:05: identical pattern, HTF unanimously bullish this time, reversal
   SELL fires on confluence=3, loses -$11.96 / -$11.59.
   21:28-21:31: identical pattern again, loses -$9.12 / -$8.55 / -$8.56.

 Root cause: `_quality_gate`'s HTF-majority check is written
 `if kind == "expansion" ...` — it was NEVER applied to reversals at all.
 Reversal only had the narrower ADX-based hard-block (needs ADX>28) from
 earlier versions, plus V4.3's persistence check (needs 3+ refreshes of
 UNANIMOUS bias). Neither caught these: ADX never got that high, and 2 of
 the 3 cases weren't unanimous or long-lived enough for the persistence
 counter. All three were also regime="squeeze" — a classification that was
 (like "range") completely EXEMPT from any confluence-count floor, so the
 weakest one fired on just 1/6 confluence.

 This is precisely "the bot doesn't know the correct direction" stated
 mechanically: a reversal is a fade BY DEFINITION, yet it was allowed to bet
 against the higher timeframe on WEAKER evidence than the engine that trades
 WITH the higher timeframe requires to even agree. Fixed by holding both
 engines to the same standard — not by making reversals stricter across the
 board, but by closing a gap where they were, inconsistently, looser than
 continuation trades on the exact question ("does this fight the HTF?")
 that matters most for a countertrend bet:
   V4.4a — `fading_htf_majority`: if the reversal side opposes whichever way
     more HTF timeframes lean (any non-tied vote, not just unanimous), it
     now needs the same 4/6 strong-trend confluence bar the ADX and
     persistence checks already use. A reversal WITH the HTF lean, or in a
     genuinely flat/neutral HTF, is completely unaffected.
   V4.4b — "squeeze" removed from the confluence-exempt regime list. A
     coiling M10 range can still sit inside a clear, tradeable higher-
     timeframe direction; that's different from genuine two-sided chop.
     "range" is left exempt — nothing in the evidence implicated it.

 MEASURED IMPACT (replaying the exact logged conditions through the new
 gate, not a guess): of V4.2's 8 losses, V4.4 blocks the 3 confirmed
 HTF-majority fades (-$10.52, -$11.96, -$8.35 = $30.83 avoided) plus a 4th,
 structurally identical, still-open trade at the log's cutoff. It also
 blocks one genuine winner (+$4.85, a BUY fading a 1-0 bearish lean on only
 confluence=3) — disclosed rather than hidden: net swing on V4.2's day is
 +$25.98 (avoided losses minus the foregone win). Of V4.3's 5 losses, V4.4
 blocks 4 (-$10.67, -$11.59, -$8.55, -$8.56 = $39.37 avoided) with ZERO
 winners blocked in that run. Two losses in each run — V4.2's 10:22
 (-$13.57) and 21:01 (-$9.12) — had flat/neutral HTF readings at entry, so
 this mechanism does not explain them; they remain honest, unexplained
 variance, and no new rule was built to chase a single data point.

 HONEST SCOPE NOTE: one loss neither version's HTF reading explains
 (V4.3's 18:24, -$19.16) turned out to be a position-sizing artifact — the
 structural stop was wide enough that even the broker's minimum lot (0.01)
 implied $18.57 of risk against a $15 target, before slippage added the
 rest. This is a real, known effect of lot-size granularity, not a
 decision-logic defect, and no gate was added for it this round per your
 instruction not to introduce new setup-skipping — it's disclosed here so
 it isn't mistaken for something V4.4 claims to fix.

================================================================================
 V4.3 CHANGE SUMMARY (superseded in part above — kept for the full record)
 --------------------------------------------------------------------------
 Both days were net positive with a healthy ~73% win rate — a real
 improvement on the earlier sessions. The reason-code fix from V4.2 is
 confirmed working (`TARGET(broker_tp)` now appears correctly throughout
 instead of the old blanket "HARD_SL"). Eight losses across both days were
 examined individually, tracing each one to its entry conditions and the
 bar-by-bar price action that followed.

 THE CLEAN, WELL-EVIDENCED FIND — a genuine "fake sweep" mechanism:
   24-Sep 10:54 REVERSAL BUY: HTF bias had been unanimously BEARISH on
   *both* timeframes for at least 30 straight minutes (STRUCT lines at
   10:26, 10:36, 10:46 all confirm), yet ADX(M10) was only ~12 — a slow
   grind, classified "range", nowhere near the existing 28-ADX hard-block
   for fading a trend. A liquidity trap fired at the bare minimum (2-of-3,
   missing the velocity component — the weakest possible pass) on the
   bare minimum 2/6 confluence, targeting only 0.53R. Within two bars price
   had already erased 0.68R against it; it ran to a full loss. The sweep
   didn't hold — price simply continued in its original direction, exactly
   the pattern you asked me to find.
   FIX: the Analyzer now tracks how many consecutive structure refreshes
   (10 min apart) HTF bias has been unanimous in one direction. If a
   reversal fades a direction that's been unanimous for >= 3 refreshes
   (~30 min), it now needs the same strong-trend confluence bar (4/6) as a
   high-ADX trend does — REGARDLESS of what ADX itself says. This closes
   the gap where a slow, persistent trend hides from the ADX-based filter
   by never being fast. It also applies inside "range"-classified regimes,
   which were previously exempt from any confluence requirement at all.

 WHAT WAS CHECKED AND NOT CHANGED, for transparency:
   - Two Fri-25 losses (15:12, 15:26) were both late continuation BUYs
     entered 3.2-3.5x ATR above VWAP/EMA200, into a move that had already
     run — but two of the day's biggest WINS (12:01, 13:14) were entered
     at a similarly large extension and worked fine. The data does not
     support a reliable extension-based cutoff without more days of
     evidence, so no gate was added here — flagging it as a pattern to
     watch, not one to act on yet.
   - "Consolidation Prior: NO" (a displacement with no genuine squeeze
     beforehand) was checked as a possible quality filter: across both
     days it produced 5 wins and 3 losses, no worse than the
     consolidation-confirmed group (which includes the 15:12/15:26 losses
     above) — not a reliable signal, so no gate was added.
   - The "off" session was checked for a disproportionate loss rate: 8
     total off-session trades across both days, 3 losses — not a large
     enough or clean enough sample to justify tightening beyond the
     existing 1.10x session threshold multiplier.
   - The trap's "velocity" component is almost never true in this dataset
     (present in only 1 of 19 confirmed reversal signals across both
     days) — including in a trade that still lost — so it is not a
     reliable standalone differentiator and was left as-is.
 Being honest about what the evidence does and doesn't support matters more
 than shipping a fix for everything — a rule built on 2-3 data points is a
 coin flip wearing a lab coat.

================================================================================
 V4.2 CHANGE SUMMARY (superseded in part above — kept for the full record)
 --------------------------------------------------------------------------
 The day's directional read was healthy: price fell persistently from ~4345
 to ~4289 and every one of the 17 trades taken was a SELL — the Class-1 sign
 fixes from V4.0/4.1 are doing their job, and the HTF filter correctly
 rejected 216 countertrend BUY attempts against the prevailing downtrend.
 The remaining losses traced to four separate, narrower defects:

 ROOT CAUSE 1 — THE STOP WAS SOMETIMES TIGHTER THAN THE REAL STRUCTURE.
   SL_MAX_ATR_M10_MULT (1.40) caps the STOP DISTANCE itself, not the lot.
   Lot is already derived from the stop, so a wide genuine structural
   distance only produces a smaller lot — capping the distance instead
   throws away the actual invalidation point and replaces it with an
   arbitrary nearer one. 7 of 17 trades (41%) were capped; 3 of the 5
   losses (60%) were on a capped stop. Example: the 08:44 SELL's real
   invalidating swing was 13.4pts away; the cap chopped the stop to 6.455,
   and a bounce that only reached ~4335 (well short of the real swing at
   4343) stopped it out for -$12.91 before the move resumed in its favour.
   FIX: SL_MAX_ATR_M10_MULT raised 1.40 -> 3.50 — now a pathological-case
   guard only, not a routine clamp. This is what "tight SL" was.

 ROOT CAUSE 2 — THE LOG WAS LYING ABOUT WHY TRADES CLOSED.
   Since V4.0k attached a real broker take-profit, most winners are now
   closed by the broker hitting that TP directly — but MT5's own deal
   reason code for that closure was fetched and then discarded, so the
   fallback label defaulted to "HARD_SL" regardless. 10 of the day's 12
   real wins are logged as `reason=HARD_SL` despite a positive REAL_PNL.
   The win/loss accounting was always correct (it uses the real PnL sign),
   but the label — exactly what you'd read auditing a day's trades — was
   wrong. FIX: the real MT5 DEAL_REASON_* code is now used when available.

 ROOT CAUSE 3 — GOOD RUNS WERE GIVEN ALL THE WAY BACK.
   The 15:38 SELL ran to peak +0.62R and then reversed through to a full
   -0.83R loss because BE_AT_R (0.90R) was never reached, so nothing ever
   protected the run. FIX: BE_AT_R 0.90->0.50, TRAIL_START_R 1.05->0.65,
   MIN_LOCK_R 0.50->0.25. This still only ever MOVES the stop-loss — it is
   not a new exit type, and it complies with "closed only by SL or target."

 ROOT CAUSE 4 — FADING A STRONG TREND ON THE BARE MINIMUM EVIDENCE.
   The 17:40 SELL was a reversal (a fade) taken on confluence=2/6 — the
   floor — while ADX(M10) was 32 in a market that had been trending for
   hours. It lost the full stop. FIX: reversals now need 4/6 confluences
   (not 2) when ADX(M10) > 30. Continuation (expansion) entries and
   reversals in weak-trend/range/mixed regimes are untouched.

 None of the four fixes above changes entry frequency for a normal trend
 day, and none of them adds any exit condition beyond "stop-loss" or
 "reaches the exhaustion target" — root cause 3 only moves the stop-loss
 sooner, per your instruction in the previous round.

================================================================================
 V4.1 CHANGE SUMMARY (superseded in part above — kept for the full record)
 --------------------------------------------------------------------------
 V4.0 made two kinds of change: (A) fixed provable sign/direction bugs, and
 (B) added a stricter risk/exit architecture (higher RR floors, a score
 margin, an ATR-relative spread gate, and three new exit conditions —
 time stop, stall stop, structural invalidation — plus consecutive-loss and
 daily-R circuit breakers). Group (B) changed how often the bot enters and
 added ways for it to exit a trade early. Explicit instruction: leave entry
 frequency untouched, and once a trade is in, close it ONLY by its stop-loss
 or by reaching the exhaustion-target region — nothing else. So in V4.1:
   - MIN_RR_EXPANSION / MIN_RR_REVERSAL reverted to V3.8's own 0.22 —
     the accept/reject boundary is numerically identical to V3.8.
   - SCORE_MARGIN_MIN gate removed — score-vs-threshold comparison is back
     to the exact V3.8 line (`score < threshold`).
   - The ATR-relative spread gate removed — it was a new reject path that
     did not exist in V3.8.
   - _check_v40_exits (time/stall/structural-invalidation) deleted outright,
     not just disabled, so there is no dormant early-close code path. This
     also restores the file's own pre-existing "NON-NEGOTIABLE CONSTRAINT #2"
     (a batch closes ONLY at the exhaustion target or the stop-loss) which
     V4.0 had quietly overridden — that was a mistake on my part, not
     something you'd asked for.
   - Consecutive-loss / daily-R circuit breakers removed — they paused new
     entries after a losing streak, which is a frequency change.
 What V4.1 KEEPS from V4.0, because these are direction-accuracy fixes, not
 frequency or exit changes:
   - All six Class-1 sign corrections (below) — this is the actual answer to
     "the bot fails to accurately detect the correct direction of price."
   - The structural stop (V4.0h) and derived position sizing (V4.0i) — this
     changes WHERE the stop sits (a real invalidating swing instead of a
     flat dollar figure) and how big the position is, not whether a signal
     is accepted. A tighter, better-placed stop is exactly what "sniper
     entry" means.
   - The R-anchored target's PLACEMENT logic (V4.0j) — the target is still
     clamped to sit off the real obstacle with a buffer rather than a raw
     projection that could point through a wall — but the RR requirement
     that gated frequency is back to 0.22, so nothing new is rejected.
   - The real broker take-profit (V4.0k) — the position now carries its own
     TP order at the exhaustion target, so "closed by reaching the target
     region" is enforced by the broker itself, not by a 5-second poll.
   - The R-based chandelier trail (V4.0l) — this only ever MOVES the stop-
     loss in the trade's favour; it is still an SL exit, not a new exit type,
     and it is what stopped V3.8 handing back 76% of an open winner (18:37
     in the log: "profit $12.46 -> SL trail lock $3.00").
   - Kind-aware Vettor weighting and the stricter flip bar (V4.0s/t) — these
     are direction-accuracy fixes to the confirmation layer, not frequency
     gates; they change how the vettor DECIDES, not how often it is asked.

================================================================================
 V4.0 CHANGE SUMMARY (superseded in part above — kept for the full record)
 --------------------------------------------------------------------------
 A forensic review of the 21-Sep-2026 live log (17,221 lines, 466 signals,
 6 confirmed batches, net -$13.72) found that the dominant losses were NOT
 caused by missing indicators. They were caused by (1) a reproducible
 sign/space bug that made four separate "directional" gates completely
 direction-blind, and (2) a risk architecture whose average target was
 roughly 0.4R against a 1.0R stop. Both are fixed here.

 CLASS 1 — DIRECTION-BLIND GATES (proved from the log, not guessed)
   The Analyzer stores sub-scores in MARKET-DIRECTION space (positive =
   bullish) and score_signal_aligned() flips them into SUPPORTS-SIDE space.
   Several already-directional quantities were ALSO pre-flipped by side,
   so the two flips cancelled and the gate lost all directional meaning.
   Log proof: at 15:39:02 the identical value vetoed both sides —
       "HARD VETO - momentum fighting buy  (align=-0.34 < -0.25)"
       "HARD VETO - momentum fighting sell (align=-0.34 < -0.25)"
   This pairing occurs for EVERY one of the 73 hard vetoes in the log.
   V4.0a  _score_expansion: subs["orderflow"] / subs["momentum"] no longer
          double-flipped. The expansion momentum floor now actually requires
          momentum in the TRADE's direction (previously it required momentum
          AGAINST it for every sell).
   V4.0b  _score_reversal: the reversal "momentum" sub was
          tanh((|roc_prev| - |roc_now|)/0.2) — a DECELERATION MAGNITUDE with
          no directional content at all, yet it fed a gate labelled
          "momentum fighting the trade". Split into two honest quantities:
          mom_dir (directional, drives the hard veto) and mom_decay
          (deceleration, drives the decel-momentum confluence vote).
   V4.0c  _score_reversal: is_overextended used abs(close - ema21), so a
          REVERSAL BUY counted "overextended" while price was stretched far
          ABOVE the mean. This is exactly the 14:52 loser: "Overextended:
          YES" on a BUY with RSI(M1)=76.7 and price +1.37xATR above VWAP.
          Now signed — a buy only counts overextension BELOW the mean.
   V4.0d  _score_reversal: the `if is_overextended: subs["ema_vwap"] = 0.8`
          override forced a BULLISH value on both sides, rewarding every buy
          and penalising every sell. Log proof: 14:51 REV SELL ema_vwap=+0.80
          and 14:52 REV BUY ema_vwap=+0.80 on consecutive bars. Now signed.
   V4.0e  _score_reversal: subs["orderflow"] was derived from a d_score that
          is hardcoded +1.0/+0.4 for buys and -1.0/-0.4 for sells, so after
          alignment it was ALWAYS positive — free points, and MIN_OF_ALIGN
          could never fire on a reversal. Now built from real signed delta.
   V4.0f  SignalVettor: subs["other"] for expansions multiplied a NON-
          directional magnitude (ADX + bandwidth) by the side sign, so trend
          strength counted AGAINST every sell expansion. Sign removed.
   V4.0g  adaptive_threshold_enhanced was fed abs(momentum)/abs(structure);
          now fed side-aligned values, so a trade is only granted the
          easier threshold when momentum/structure actually back it.

 CLASS 2 — RISK ARCHITECTURE (the actual P&L killer)
   The 21-Sep log: risk $15.00/trade, realised wins $5.67 / $7.61 / $3.00,
   losses -$15.00 / -$15.00. 4 wins out of 5 closed trades and still a
   losing day, because MIN_HEADROOM_RR_* was 0.22 — the bot was explicitly
   permitted to target 0.22R against a 1.0R stop (break-even win rate 82%).
   V4.0h  Stops are now STRUCTURAL: beyond the invalidating swing, plus an
          ATR buffer and the live spread, clamped to sane ATR multiples.
   V4.0i  Lot size is DERIVED from the stop so risk-per-trade is constant in
          dollars regardless of how wide the structural stop has to be
          (CFG.RISK_MODE = "fixed_risk"; set "fixed_lot" to keep V3.8's
          behaviour). 1R therefore means the same thing on every trade.
   V4.0j  Targets are R-ANCHORED. A setup is rejected unless there is at
          least MIN_RR_* of clean room to the next obstacle AFTER the stop
          and spread are paid. The exhaustion target is then clamped into
          [MIN_RR x R, usable room].
   V4.0k  A real broker TP is now attached to every order, so the target is
          filled on a spike instead of waiting for the next 5-second poll.
   V4.0l  Trailing rewritten in R: break-even at BE_AT_R, then a chandelier
          ATR trail that never locks less than MIN_LOCK_R once TRAIL_START_R
          has been seen. V3.8 locked only $3.00 at +$12.46 (log 18:37) and
          gave back 76% of an open winner.
   V4.0m  Partial TP now triggers at +1R rather than at 50% of a target that
          was itself often under 1R.

 CLASS 3 — TRADE AND OPPORTUNITY MANAGEMENT
   The 09:29 SELL was held for 5h11m before stopping out at 14:40. The bot
   scanned no new setups for that entire window — a single losing hold cost
   the whole London session. The "no early invalidation of ANY kind" rule
   from earlier versions is the direct cause and is relaxed here in the
   three narrow, evidence-gated ways below. All three are CFG switches; set
   them False to restore the old hold-to-target-or-stop behaviour exactly.
   V4.0n  TIME STOP — close at market after MAX_BARS_IN_TRADE bars.
   V4.0o  STALL STOP — close if the trade has not reached STALL_MIN_R by
          STALL_BARS (a thesis that has not started working is wrong).
   V4.0p  STRUCTURAL INVALIDATION — close if an opposing CHoCH plus an
          opposing displacement bar both print while the trade is still
          below INVALIDATION_MAX_R. Two independent pieces of evidence are
          required, so ordinary noise cannot trigger it.
   V4.0q  Consecutive-loss and daily-R circuit breakers.

 CLASS 4 — DECISION QUALITY
   V4.0r  A signal must clear its threshold by SCORE_MARGIN_MIN. The log
          shows entries fired at score=0.31 vs thresh=0.31 — a coin flip
          dressed as a decision.
   V4.0s  The Vettor's regression channel and bootstrap projection are
          trend-following by construction, so they structurally oppose every
          reversal. At 14:51 they dropped a 4/6-confluence REVERSAL SELL
          (support +0.03) and one bar later passed a 2/6-confluence REVERSAL
          BUY (support +0.41) that lost the full stop. Channel/projection
          weighting is now kind-aware: slope dominates for expansions,
          distance-from-centre (the mean-reversion term) dominates for
          reversals.
   V4.0t  A Vettor FLIP must now clear a strictly higher bar than a plain
          confirm, and cannot fire in the same direction as a side that was
          just dropped for weak evidence.
   V4.0u  Spread is gated against ATR rather than against a fixed 2000-point
          ceiling that never once bound in the entire log.

 HONEST SCOPE NOTE: these are corrections to demonstrable defects, verified
 against the log line-by-line. They are not a guarantee of profitability,
 and one trading day of six trades cannot validate any of them. Forward-test
 on demo and judge on expectancy (average R), not on win rate.
================================================================================
 PREVIOUS RELEASE NOTES (V3.8 and earlier) FOLLOW
================================================================================
 Symbol      : XAUUSDm  (MetaTrader 5 micro-lot gold)
 Timeframes  : M1 (entry) + M10 (structure) + M15/H1 (bias)
 Strategies  : SMC / ICT (BOS, CHoCH, FVG, OB, breakers, liquidity sweeps),
               Supply & Demand, S/R, Order-flow delta + CVD, Footprint proxies,
               Body/Wick ratios, EMAs (9/21/50/200), MAs (85/160), VWAP, RSI, ATR, BB, ADX,
               Fibonacci extensions, Volatility cone / projection.
 V3.2        : HARD RULE — batch is never market-closed until price reaches the
               exhaustion-target REGION (SL / trailing still protect).
 V3.4        : 54-batch log autopsy (28% full-SL rate, reversal engine losing
               at 32% vs 10% for expansion): real deal-history loss
               classification, volatility-adjusted stop, graduated liquidity/
               confluence rebuild, a lighter pre-send Arbiter, staggered
               entries, debounce.
 V3.5        : Built from "The XAUUSDm EXP+REV Bot — Full Story" consolidated
               upgrade prompt (Part 4), which supersedes the original 9
               priorities above after a second, smaller live-log review (6
               batches) surfaced two NEW findings the V3.4 fixes didn't cover:
                 (1) A REVERSAL fired with THREE soft confirmations
                     (overextension, RSI divergence, wick rejection) and still
                     lost heavily — it faded a move where ADX(M10) was
                     38.6->43.9 and CLIMBING, ATR(M10) still expanding.
                     Overextension/divergence measure distance-from-mean, not
                     whether the thrust has stopped, and look identical either
                     way during a genuine volatility spike.
                 (2) The anti-late "earliness" reference reset every single
                     bar (measured from the trigger bar's own close), so a
                     fast multi-bar impulse could look "early" on every bar
                     of a move that was, in aggregate, very extended from
                     where it actually began.
               Section letters below match the prompt's Section A-E:
                 A   Re-verified/kept from V3.4: real PnL lookup, dynamic SL,
                     graduated liquidity, reversal confluence + momentum hard
                     veto, debounce (all unchanged in spirit, still present).
                 B   classify_volatility_regime() — a new EXPLOSIVE flag,
                     layered ON TOP of "trending" (ADX elevated AND climbing,
                     ATR still accelerating, consecutive same-direction
                     displacement bars). When explosive, a reversal needs
                     genuine multi-bar momentum-DECAY evidence
                     (_check_momentum_decay) — confluence-counting more of the
                     same distance-from-mean evidence is not accepted as a
                     substitute. Expansion entries route through anti-chase
                     (Section C) instead of filling at market.
                 C   impulse_extension() replaces the trigger-bar-relative
                     anti-late/earliness reference with the TRUE origin of
                     the current impulse (most recent opposing swing).
                     compute_pullback_level() + Executor's pending-limit-with-
                     timeout mechanism (_place_pending_limit /
                     _check_pending_fill_or_timeout) let an extended/explosive
                     signal wait briefly for a small pullback before paying
                     up at market — with a guaranteed market-fallback timeout
                     so a qualified signal is NEVER simply skipped.
                 D   SignalVettor — replaces the lighter V3.4 Arbiter with the
                     richest single pre-send check in the bot: price-action
                     shape, a 20-candle regression channel, a bootstrap
                     future-path projection, multi-timeframe RSI + its RoC,
                     fresh order-flow, a footprint-style absorption proxy,
                     structural-zone proximity, and ADX/BB/ATR context, all
                     combined into a side-aligned support score. EXPLOSIVE /
                     true-impulse-extension raises the required bar rather
                     than adding a separate gate. FLIP only if the opposite
                     side beats the original by a real margin AND
                     independently re-clears its own full scorer.
                 E   Telemetry: every verdict/close logs the specific factors
                     that drove it (confluence counts, explosive detail,
                     vettor support scores, real PnL, closing reason).
               NON-NEGOTIABLE CONSTRAINTS (unchanged from the prompt):
                 1. Trade frequency is never reduced — MAX_TRADES_PER_SIGNAL,
                    batch cadence, and signals scanned per bar are untouched.
                 2. NO early invalidation exit of ANY kind. A batch closes
                    ONLY at the exhaustion target or the stop-loss
                    (hard/trailing-locked). A fresh opposing BOS/CHoCH/
                    displacement after entry is logged for visibility only
                    (Executor._log_post_entry_opposing_signal) — never acted
                    on. This REMOVES V3.4's Executor._check_invalidation.
                 3. Partial-TP profit management (banking some legs once a
                    trade is already meaningfully in profit en route to
                    target) is explicitly NOT invalidation and is kept here.
 V3.6        : Built from a forensic trade-by-trade comparison of a 7/7-win
               live day against a 6-loss/9 live day on V3.5 output — the
               user's report that the Vettor seemed "gullible" and lacked
               zone awareness was investigated and CONFIRMED with specific
               log evidence, not taken at face value. Every fix below was
               cross-checked against the winning day's trades so it doesn't
               quietly reject good setups (one candidate fix was narrowed
               after it would have blocked a real winner — see V3.6a):
                 a. Vettor severe trajectory-conflict tripwire — the 20-bar
                    regression channel AND the bootstrap projection were both
                    severely against a trade (channel=-0.70 projection=-0.87)
                    while tick-level orderflow/footprint (which saturate to
                    +-1.00 very easily) dragged it through anyway. Narrow by
                    design: both must be severely negative, not mildly, so
                    normal noise (seen even in winners) isn't penalized.
                 b. Reversal confluence-count gate broadened from
                    "trending"-only to also cover "mixed" (range/squeeze stay
                    exempt) — a mixed-regime reversal fired on a single
                    confirmation and lost.
                 c. Extreme-stretch stop widening — a continuation-direction
                    reversal entered at ~1.75x the normal "overextended"
                    trigger carries materially elevated snap-back risk that a
                    normal ATR-based stop doesn't size for; more confluences
                    don't help when the confirmations are all measuring the
                    same "far from mean" phenomenon.
                 d. Momentum floor on the weaker "momentum-BOS" expansion
                    alt-trigger (no real displacement candle backing it) —
                    two losses fired on this trigger with flat/negative
                    momentum.
                 e. Zone-breach awareness — the bot could see headroom to the
                    NEXT obstacle ahead of a trade but had no way to see that
                    a supply/demand/EQH/EQL level had already failed AGAINST
                    the trade in the last few bars; this was the user's
                    explicit, correct diagnosis and is now checked directly.
                 f. Internal analyzer-level flip on reversal gate rejections
                    (Analyzer._try_reversal). The four fixes above (a-d) add
                    new ways a signal can be rejected, which by itself trades
                    off some raw frequency for quality — measured directly
                    against two real trading days, ~29% of previously-fired
                    signals would now be blocked, 4-of-5 of them losers. To
                    claw frequency back WITHOUT reopening the bad setups this
                    release specifically targets: when the preliminarily-
                    detected reversal side fails its own gate for any reason,
                    the OPPOSITE side is tried once via the exact same
                    _score_reversal() gate-set (confluence, momentum veto,
                    headroom — everything), firing it only if it
                    independently clears every check on its own merits. This
                    is never a blind mechanical flip — if neither side
                    genuinely qualifies, the bar is still skipped. (Expansion
                    has no same-bar analog since a displacement candle's
                    direction is fixed by its own open/close; the existing
                    expansion->reversal engine fallback in Analyzer.detect()
                    already serves that role and is now explicitly documented
                    as such.)
 V3.7        : Built from a 3-day (Wed/Thu/Fri), 24-trade forensic review of
               live V3.6 output: 70.8% overall win rate (17W/7L, +$46.31).
               The REVERSAL engine alone is at 80% (12W/3L, +$62.14) and its
               3 losses don't share an exploitable signature (checked, and
               deliberately left untouched this round — see CFG comments).
               The EXPANSION engine was the actual drag: 55.6% (5W/4L,
               -$15.83). One prior hypothesis (V3.6e's zone-breach flag) was
               RE-CHECKED against the full 24-trade population rather than
               just the losers, and found NOT predictive (73% win rate among
               flagged trades, actually above the 70.8% average) — its
               penalty is now lowered rather than raised, an honest
               correction rather than doubling down on a false lead.
               Fixes actually implemented, each mapped to specific evidence:
                 a. "range" regime no longer gets an easier displacement bar
                    (only "squeeze" — genuine pre-breakout coiling — does).
                 b. Momentum floor extended to the genuine-displacement
                    expansion path (previously only the weaker alt-trigger
                    path had one), deliberately lenient so it only rejects
                    clearly negative momentum.
                 c. Obstacle-retest awareness — a level that already turned
                    price back earlier the same session is now treated as a
                    weaker breakout/exhaustion target (moderate penalty,
                    since the direct evidence was thin at n=2).
 V3.8        : Built from a rigorous, week-long, day-by-day HEAD-TO-HEAD
               comparison of V3.6 (baseline) against V3.7 running on
               IDENTICAL market days (Tue/Wed/Thu). Baseline: 23 confirmed
               trades, 78.3% win rate, +$47.89. V3.7: only 17 confirmed
               trades, 82.4% win rate, +$38.93 — a HIGHER win rate but a
               real ~26% cut in frequency that cost more in missed winners
               than it saved in avoided losers. Investigated and traced to
               a specific root cause, not general "V3.7 is stricter":
                 BUG FOUND: obstacle_recently_rejected() (V3.7c) was firing
                 250-400 TIMES PER DAY — it should be a rare, high-value
                 flag, and the loose "any nearby touch that closed on the
                 near side" test made it fire on ordinary chop constantly.
                 Directly traced in the logs to killing a genuine +$16.63
                 winner the baseline correctly caught: the false-positive
                 penalty dragged that setup's score down on an earlier bar,
                 which broke the debounce mechanism's bar-to-bar continuity,
                 which then rejected the real signal as an "unechoed
                 marginal pass" two bars later. Fixed at the source
                 (obstacle_recently_rejected now requires an ACTUAL test of
                 the level plus a MEANINGFUL rejection margin, not just
                 proximity) and hardened downstream (DEBOUNCE_MAX_BAR_GAP
                 widened from an exact 1-bar match to a 2-bar window, so
                 transient scoring noise from any single cause can no longer
                 silently break a persistent, genuinely-repeating setup).
               Beyond the bug fix, two genuinely new detection capabilities
               were built from scratch, directly answering the standing
               request for the bot to recognize traps and to catch early
               expansion moves rather than only reacting after the fact:
                 - detect_liquidity_trap() — a first-class, three-part trap/
                   stop-hunt signature (spike VELOCITY + a real, meaningful
                   REJECTION margin + order-flow ABSORPTION opposing the
                   spike) that is materially stronger evidence than the
                   plain sweep+rejection check already gating reversal
                   entry, and now earns its own confluence vote plus a
                   direct boost to the price_action/liquidity sub-scores.
                 - detect_coiled_spring_breakout() — recognizes the FIRST
                   break out of a genuine, SUSTAINED multi-bar compression
                   as a third expansion trigger path (tried only after both
                   the primary displacement bar and the momentum-BOS alt-
                   trigger fail), letting the bot catch a real move a bar or
                   two earlier than waiting for full displacement size,
                   which is the entire premise of trading a squeeze. Held to
                   its own momentum floor, same discipline as the existing
                   alt-trigger path, so it can't fire on a weak, undermanned
                   break just because the compression looked tight.
 Risk        : 0.01 lot, batch of 5 per verified signal (anti-chase pullback-
               or-market, never staggered by time alone), no stacking,
               volatility-adjusted stop (was fixed -$20, now also widened
               further on extreme-stretch reversal entries — see V3.6c),
               no TP (computed, structure-aware exhaustion exit), trailing:
               +$8 -> BE+Spread, then step lock every +$4 profit ($3 lock),
               plus partial-TP profit banking. NO early invalidation exit
               (constraint #2, unchanged from V3.5).
================================================================================
"""

from __future__ import annotations

import os
import sys
import time
import math
import json
import queue
import signal
import ctypes
import logging
import threading
import traceback
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

try:
    import MetaTrader5 as mt5
except ImportError:
    print("ERROR: MetaTrader5 package not installed. Run:  pip install MetaTrader5")
    sys.exit(1)


class CFG:
    MT5_PATH   = r"C:\Program Files\MT5BOT2\Terminal64.exe"
    MT5_LOGIN  = None
    MT5_PASSWORD = None
    MT5_SERVER = None

    SYMBOL = "XAUUSDm"

    TF_ENTRY     = mt5.TIMEFRAME_M1
    TF_STRUCT    = mt5.TIMEFRAME_M10
    TF_BIAS      = [mt5.TIMEFRAME_M15, mt5.TIMEFRAME_H1]
    BARS_M1      = 1500
    BARS_M10     = 800
    BARS_HTF     = 400
    STRUCTURE_REFRESH_MIN = 10

    LOT                    = 0.01   # used only when RISK_MODE == "fixed_lot"
    MAX_TRADES_PER_SIGNAL  = 1
    SL_USD                 = 20.0
    TRAIL_TRIGGER_USD      = 8.0    # legacy, superseded by the R-based trail (V4.0l)
    TRAIL_STEP_USD         = 4.0    # legacy
    TRAIL_LOCK_USD         = 3.0    # legacy
    SPREAD_MAX_POINTS      = 2000   # legacy hard ceiling; the real gate is SPREAD_MAX_ATR_FRAC
    SLIPPAGE_POINTS        = 30

    MAX_DAILY_LOSS_USD     = None   # V6.0: REMOVED. The bot never stops trading because of a daily loss.

    # ========================================================================
    # V4.0 RISK ARCHITECTURE — the single most important block in this file.
    # ------------------------------------------------------------------------
    # V3.8 risked a flat $15-20 per trade and then accepted any target that
    # offered 0.22R of room. Over the 21-Sep log that produced +$5.67, +$7.61
    # and +$3.00 winners against -$15.00 losers: four wins in five closed
    # trades and still a losing day. Expectancy, not win rate, is what the
    # bot is now optimised for.
    # ========================================================================
    RISK_MODE            = "fixed_risk"  # "fixed_risk" (lot derived from stop) or "fixed_lot"
    # V4.5 — nudged down from $15.00. This is a calibration, not a new skip
    # gate: MT5's minimum lot step (0.01) means a wide structural stop
    # sometimes CANNOT be sized down to exactly the risk target — the 0.01
    # floor binds and the realized risk comes out higher than intended. The
    # 02-Oct V4.4 Friday log shows this directly: two losses realized $19.69
    # and $19.89 against a $15 target (31-33% over) purely from this
    # rounding, not from any decision made. Lowering the target to $13 pulls
    # those floor-bound worst cases back down to roughly $17-18 instead of
    # ~$20, without rejecting a single setup — every trade that qualified
    # before still qualifies now; it simply risks slightly less.
    RISK_PER_TRADE_USD   = 13.00         # 1R, in account currency — constant on every trade
    MIN_LOT              = 0.01
    MAX_LOT              = 0.10   # HARD exposure guard. RISK_MODE="fixed_risk" derives the lot
                                  # from the stop, so a tight structural stop CAN size above the
                                  # 0.01 you ran on V3.8. Lower this (or set RISK_MODE="fixed_lot")
                                  # if you want exposure pinned exactly where it was.
    LOT_STEP             = 0.01

    # --- V4.0h: structural stop placement ---
    # The stop goes beyond the swing that actually invalidates the idea, plus
    # a volatility buffer and the live spread — then it is clamped so a
    # pathological swing can never produce an absurd stop.
    STRUCT_SL_LOOKBACK_BARS = 25     # M1 bars searched for the invalidating swing
    STRUCT_SL_ATR_BUFFER    = 0.55   # x ATR(M1) of air beyond that swing
    SL_MIN_ATR_M1_MULT      = 1.30   # floor: never tighter than this x ATR(M1)
    # V4.2 — root cause #1 of today's (23-Sep) losses. This ceiling was 1.40,
    # and it is a CAP ON THE STOP DISTANCE ITSELF, not on the lot. Lot is
    # already derived from the stop (V4.0i), so a wide genuine structural
    # distance simply produces a smaller lot — it never increases risk. There
    # was no reason for this cap to bind as tightly as it did, and it cost
    # money: on 23-Sep, 7 of 17 placed trades (41%) had "capped@ATR(M10)" in
    # the log, meaning the SL was NOT placed at the real invalidating swing —
    # it was chopped down to a nearer, arbitrary price. Of the day's 5 real
    # losses, 3 (60%) were on a capped stop:
    #   08:44 SELL: true anchor swing_high@4343.448 was 13.4pts from entry,
    #     capped down to 6.455 — the position was stopped by a bounce that
    #     peaked around 4335, well short of the REAL invalidation point at
    #     4343, then reversed and would likely have continued in the trade's
    #     favour had the genuine structural stop been honoured.
    #   09:16 and 15:38 SELL: same pattern, both capped, both lost.
    # Raised from 1.40 to 3.50 — high enough that it essentially never binds
    # under normal structure and only guards against a genuinely pathological
    # swing (bad data, a detection glitch). The floor above still prevents
    # the opposite failure (a stop tighter than the noise floor).
    SL_MAX_ATR_M10_MULT     = 3.50   # ceiling: pathological-case guard only

    # --- V4.0j: R-anchored targets. THESE TWO NUMBERS REPLACE THE 0.22 THAT
    # --- MADE THE BOT MATHEMATICALLY UNPROFITABLE. ---
    # V4.1: set back to V3.8's own MIN_HEADROOM_RR_* value (0.22) so the
    # accept/reject boundary — and therefore signal frequency — is unchanged.
    # What V4.0h/i/j still improve, independent of this number, is WHERE the
    # stop and target actually sit: a real structural swing instead of a flat
    # dollar figure, and a target placed off the real obstacle (with a buffer)
    # instead of a raw 60-bar projection that could point through a wall.
    # That is a precision ("sniper entry") improvement, not a frequency one.
    MIN_RR_EXPANSION     = 0.22
    MIN_RR_REVERSAL      = 0.22
    TARGET_OBSTACLE_BUFFER_ATR = 0.30  # stop short of the obstacle by this x ATR(M1)

    # --- V4.0l: R-based trade management (replaces the USD ladder) ---
    # V4.2 — root cause #3 of today's losses: the "give-back" pattern. The
    # 15:38 SELL ran to peak=+0.62R (a healthy chunk of a full R) and then
    # reversed all the way through to a full -0.83R loss, because nothing
    # protective ever engaged — BE_AT_R was 0.90R, which that trade never
    # reached. This is still an SL-only mechanism (the stop only ever MOVES,
    # never a forced early close), so it fits your "closed only by SL or
    # target" rule exactly — it just moves the SL sooner, before a real
    # winner is given all the way back.
    BE_AT_R              = 0.50   # move to break-even + costs at this many R (was 0.90)
    TRAIL_START_R        = 0.65   # chandelier trail engages here (was 1.05)
    TRAIL_ATR_MULT       = 1.35   # trail distance, x ATR(M1), from the run extreme
    MIN_LOCK_R           = 0.25   # once TRAIL_START_R is seen, never lock less than this (was 0.50)
    PARTIAL_TP_AT_R      = 1.00   # V4.0m: bank the partial at 1R, not at 50% of a sub-1R target

    # V4.1: the V4.0 circuit breakers (consecutive-loss pause, daily-R halt),
    # the score-margin gate, the time/stall/structural-invalidation exits and
    # the ATR-relative spread gate have all been REMOVED in this release.
    # Every one of them changed how often the bot enters or how it exits an
    # open trade, and per instruction entry frequency is untouched and a
    # trade is closed only by its stop-loss or by reaching the exhaustion
    # target — never anything else. See the V4.1 section of this header.

    # V3.3->V4.0: directional score (supporting factors only). Reversal threshold
    # lowered from 0.40 -> 0.34 as part of Priority 4 recalibration: liquidity and
    # earliness sub-scores used to be near-fixed ~1.0 "free points" (~16% of total
    # weight); now that they're graduated/honest (see _score_reversal), a typical
    # genuinely-good setup scores lower on those two dimensions than before, so the
    # threshold is lowered by a comparable amount to avoid quietly cutting frequency.
    # Quality is now enforced by the Priority 3 confluence-count gate and the hard
    # momentum veto, not by a blunt score cutoff.
    SCORE_THRESHOLD_TREND      = 0.38
    SCORE_THRESHOLD_REVERSAL   = 0.34

    REGIME_THRESH_MULT = {
        "trending": 1.00,
        "squeeze":  0.85,
        "mixed":    0.92,
        "range":    1.00,
        "news":     999.0,
    }
    SESSION_PROFILE = {
        "asia":   {"mult": 1.02, "prefer": "both"},
        "london": {"mult": 0.90, "prefer": "both"},
        "ny_am":  {"mult": 0.90, "prefer": "both"},
        "ny_pm":  {"mult": 0.98, "prefer": "both"},
        "off":    {"mult": 1.10, "prefer": "both"},
    }
    MAX_BARS_SINCE_TRIGGER     = 5
    MAX_ATR_FROM_ORIGIN        = 2.2

    # V4.0j: superseded by MIN_RR_EXPANSION / MIN_RR_REVERSAL above. Kept as a
    # secondary floor only; the binding constraint is now the R-anchored one.
    MIN_HEADROOM_RR_TREND    = 0.22
    MIN_HEADROOM_RR_REVERSAL = 0.22
    HEADROOM_ATR_FLOOR       = 0.22
    MIN_SAFE_SL_FRAC         = 0.15
    MIN_SAFE_ATR_FRAC        = 0.25

    # Close ONLY when price is in the exhaust-target region (never early)
    CLOSE_ONLY_AT_EXHAUST_TARGET = True
    EXHAUST_REGION_ATR_FRAC      = 0.12   # treat "region" as target +/- 0.12*ATR

    FRACTAL_LEFT           = 3
    FRACTAL_RIGHT          = 3
    EQ_LEVEL_TOL_ATR       = 0.10
    DISPLACEMENT_ATR_MULT  = 1.55
    DISPLACEMENT_BODY_PCT  = 0.62

    EMAS      = [9, 21, 50, 200]
    MA_85     = 85
    MA_160    = 160
    RSI_LEN   = 14
    ATR_LEN   = 14
    BB_LEN    = 20
    BB_STD    = 2.0
    ADX_LEN   = 14

    SESSIONS = {
        "asia":   (0,  7),
        "london": (7,  11),
        "ny_am":  (12, 15),
        "ny_pm":  (15, 18),
    }
    NO_TRADE_WINDOWS = [("00:00", "01:00")]

    POLL_SLEEP_SEC = 5
    MAGIC = 20260712

    MOMENTUM_CONFIRMATION_REQUIRED = False
    HTF_FILTER_ENABLED = True
    HTF_ADX_HARD_BLOCK = 28
    ALLOW_COUNTER_TREND = False
    OVEREXTEND_EMA200_ATR = 6.0
    SWEEP_BLOCK_LOOKBACK = 2

    MIN_OF_ALIGN          = -0.15
    MIN_STRUCT_ALIGN_EXP  = 0.15
    MIN_MOM_ALIGN_IF_OF_FIGHTS = 0.20

    COOLDOWN_BARS_AFTER_WIN  = 2     # V6.0 (was 4): volume confirmation, not waiting, is the safety now
    COOLDOWN_BARS_AFTER_LOSS = 3     # V6.0 (was 10)
    NO_FLIP_BARS             = 4     # V6.0 (was 12)
    LOSS_USD_PER_POS         = 5.0   # legacy threshold — superseded by real deal-based loss classification (V4.0 Priority 1); kept only for reference

    TREND_REVERSAL_NEEDS_CONFIRM = True

    # ============================================================================
    # V3.5 — Built from "The XAUUSDm EXP+REV Bot — Full Story" consolidated
    # upgrade prompt (Part 4), which supersedes the original 9-priority prompt.
    # Two rounds of live-log review preceded this: Round 1 (54 batches, V3.3,
    # 28% full-stop-loss rate, reversal engine losing at 32% vs 10% for
    # expansion) produced the original priorities; Round 2 (6 batches, V3.4,
    # built from Round 1 but not fully implemented) found a NEW failure mode —
    # a reversal with THREE confirmations still lost heavily fading a
    # genuinely explosive, still-accelerating move — plus a subtler bug where
    # the anti-late "earliness" reference reset every bar, letting the bot
    # look "early" on every bar of a move that was, in aggregate, very
    # extended. Section letters below match the prompt's Section A-E.
    #
    # NON-NEGOTIABLE CONSTRAINTS (restated verbatim from the prompt):
    #   1. Never reduce trade frequency — batch cadence, signals scanned per
    #      bar, and MAX_TRADES_PER_SIGNAL=5 stay intact. Quality/timing only.
    #   2. NO EARLY INVALIDATION EXIT OF ANY KIND. A batch closes ONLY at the
    #      exhaustion target or the (hard/trailing-locked) stop-loss. A fresh
    #      opposing BOS/CHoCH/displacement after entry is LOGGED for
    #      visibility only — never acted on. (This REMOVES V4.0's
    #      Executor._check_invalidation entirely — see POST_ENTRY_VISIBILITY_*.)
    #   3. The partial-TP mechanism (banking some legs once a trade is already
    #      meaningfully in profit en route to target) is explicitly NOT
    #      invalidation and is kept/added here as pure profit management.
    # ============================================================================

    # --- Section A1: real deal-history-based win/loss classification ---
    REAL_PNL_LOOKUP_ENABLED   = True
    REAL_PNL_LOOKUP_PAD_MIN   = 3     # minutes of slack around batch.opened_at when querying history_deals_get

    # --- Section A2: volatility-scaled stop instead of a fixed $20 ---
    SL_BASE_USD       = 20.0     # same nominal risk as before at "normal" volatility
    SL_ATR_BASELINE   = 12.0     # ATR(M10) considered "normal" (logs ranged ~6 to ~30)
    SL_ATR_MIN_MULT   = 0.75     # floor: never tighter than 0.75x base, even in dead-quiet regimes
    SL_ATR_MAX_MULT   = 1.85     # ceiling: never wider than 1.85x base, even in extreme volatility

    # --- Section A3/A4: reversal liquidity/confluence rebuild ---
    LIQ_TAP_LOOKBACK_BARS     = 120   # window used to count how many times a level was already tapped (freshness)
    LIQ_TAP_MAX_PENALTY_TAPS  = 4     # taps at/above this count -> liquidity quality floors out
    REVERSAL_MIN_CONFLUENCE          = 2     # of {overextension, divergence, CHoCH, climactic, decel-momentum}
    # V4.2 — root cause #4 of today's losses: fading a STRONG trend on the
    # bare minimum evidence. The 17:40 SELL (a reversal — i.e. a fade) fired
    # with confluence=2/6, the minimum allowed, while ADX(M10) was 32 and the
    # regime had printed "trending" continuously for hours (persistent
    # downtrend all session, price 4345->4289). It lost the full stop. Fading
    # a weak/choppy trend on 2 confluences is a reasonable bet; fading a
    # strong, established trend on the same bare minimum is not — the
    # evidence bar should rise with the thing you're arguing against. This
    # only tightens REVERSAL entries when the prevailing trend is strong; it
    # does not touch expansion (continuation) entries or reversals in a
    # range/mixed/weak-trend regime at all.
    REVERSAL_STRONG_TREND_ADX        = 30     # ADX(M10) above this = "strong" trend
    REVERSAL_MIN_CONFLUENCE_STRONG_TREND = 4  # required confluence when fading it
    # V4.3 — companion to the ADX check above, for a trend that persists
    # without ever being fast enough to trip ADX (see the Analyzer streak-
    # tracking note in refresh_structure for the evidence). If HTF bias has
    # been unanimous across every HTF timeframe for this many consecutive
    # structure refreshes (each STRUCTURE_REFRESH_MIN apart), a reversal
    # fading it needs the same strong-trend confluence bar as a high-ADX
    # trend does — regardless of what ADX itself says.
    HTF_BIAS_PERSISTENCE_REFRESHES   = 3      # ~30 min at the default 10-min refresh
    # V4.5 — liquidity hierarchy (see bigger_pool_beyond()). A bigger,
    # untapped equal-high/equal-low pool within this many xATR(M1) beyond the
    # level just swept demotes that sweep to "maybe not the real one yet,"
    # raising the confluence bar the same way a strong/persistent trend does.
    LIQUIDITY_HIERARCHY_MAX_ATR      = 3.0
    REVERSAL_DECEL_MOM_MIN_ALIGN     = 0.15  # side-aligned momentum sub must exceed this to count as "decelerating"
    REVERSAL_MOMENTUM_HARD_VETO      = -0.25 # side-aligned momentum below this -> HARD reject, no matter what else agrees
    SWEEP_FOLLOWTHROUGH_LOOKBACK     = 2     # bars after the swept level to check for continuation (invalidates the sweep)

    # --- Section A5: debounce marginal single-bar threshold crossings ---
    DEBOUNCE_ENABLED           = True
    DEBOUNCE_MARGIN_STRONG     = 0.06   # score - threshold >= this -> fires immediately, no debounce
    DEBOUNCE_PREV_MIN_FRAC     = 0.85   # the prior bar's candidate must have scored >= this fraction of ITS threshold
    # V3.8: allow the "prior bar" echo to be up to this many bars back, not
    # exactly 1. Root cause: transient score noise (e.g. the V3.7c obstacle-
    # retest bug, now fixed) could make a persistent, genuinely-repeating
    # setup miss registering on exactly one bar, breaking continuity and
    # killing an otherwise-valid signal on the very next bar. A 2-bar window
    # is still "the same developing setup," not a stale, unrelated one.
    DEBOUNCE_MAX_BAR_GAP       = 2

    # --- Section B: Volatility-Regime Classifier v2 -- "trending" vs "explosive" ---
    # An EXPLOSIVE flag is a second-order refinement WITHIN "trending", not a
    # replacement for the existing 5-way regime classifier. Root cause it
    # fixes: a reversal with 3 soft confirmations (overextension, RSI
    # divergence, wick rejection) still lost heavily fading a move where
    # ADX(M10) was 38.6->43.9 and climbing, ATR(M10) rising -- those two
    # confirmations measure DISTANCE FROM MEAN, not whether the thrust has
    # actually stopped, and look identical during a still-accelerating move.
    EXPLOSIVE_ADX_MIN          = 32.0   # ADX(M10) must already be elevated...
    EXPLOSIVE_ADX_SLOPE_BARS   = 8      # ...and RISING over this many bars...
    EXPLOSIVE_ADX_SLOPE_MIN    = 4.0    # ...by at least this many ADX points (not just high -- climbing)
    EXPLOSIVE_ATR_LOOKBACK_BARS = 15    # ATR(M10) acceleration reference window
    EXPLOSIVE_ATR_ACCEL_MIN    = 1.25   # current ATR / ATR ~15 bars ago must exceed this (still expanding, not priced-in)
    EXPLOSIVE_DISP_LOOKBACK_BARS = 8    # window to count consecutive same-direction displacement bars
    EXPLOSIVE_CONSEC_DISP_MIN  = 3      # 3+ in a row is a strong explosive-move signature
    EXPLOSIVE_TICKVEL_MULT     = 1.6    # tick_volume vs its own recent average -- secondary confirmation
    EXPLOSIVE_MOMENTUM_DECAY_BARS = 2   # consecutive bars of genuinely SHRINKING displacement required to fade an explosive move
    EXPLOSIVE_IMPULSE_EXT_MIN  = 3.0    # a single signal's own true-impulse-extension (Section C1) this large forces
                                        # local "explosive" treatment even if the regime-level flag isn't set

    # --- Section C1/C2: true impulse-origin extension + anti-chase entry timing ---
    MAX_IMPULSE_EXTENSION_ATR  = 3.2    # anti-late reject gate: true extension from the impulse's actual origin swing
    ANTI_CHASE_ENABLED         = True
    ANTI_CHASE_PULLBACK_ATR_FRAC = 0.35 # fallback pullback distance (x ATR-M1) toward the impulse origin
    ANTI_CHASE_TIMEOUT_BARS    = 4      # bars to wait for the pullback fill before releasing at market anyway
    ANTI_CHASE_ZONE_LOOKBACK   = 6      # how many recent FVGs/OBs to consider for a nearer pullback level

    # ========================================================================
    # V4.5 — ARM & WATCH. This is the central change of this release.
    # ------------------------------------------------------------------------
    # Complaint this answers: "it simply enters... without keenly observing
    # price behaviour... it lacks patience... I expect that it does not
    # immediately enter but rather keep the idea... and keep observing to get
    # the best entry... price can retrace before proceeding in the direction
    # it has been going, yet the bot treats it as a reversal."
    #
    # Previously, anti-chase (the pullback-limit mechanism) only engaged for
    # signals whose OWN impulse was already extended (>=3x ATR) or for a
    # forced-explosive expansion. Every other signal — the large majority —
    # fired immediately at market the instant it crossed its score threshold,
    # with zero observation of what price did next. V4.5 makes EVERY
    # confirmed signal, expansion or reversal, go through a brief, bounded
    # watch-and-confirm window before it is allowed to risk money:
    #   1. ARM: place the entry as a pullback-limit order exactly as
    #      anti-chase already did, but for every signal, not just extended
    #      ones (if price never pulls back, it fires at market on timeout —
    #      see point 3; a qualified signal is never silently skipped because
    #      of this alone).
    #   2. WATCH FOR INVALIDATION: on every bar while armed, check whether
    #      the market has produced DECISIVE evidence the idea was wrong —
    #      not "it moved a little against us" (normal noise), but a genuine
    #      displacement-confirmed break back through the signal's own origin
    #      level. For a reversal, this is exactly "price was just a pullback,
    #      not a reversal" — the HTF trend resumes with force before our
    #      countertrend entry ever filled. For an expansion, this is exactly
    #      a failed/fakeout breakout snapping back into the range before the
    #      continuation entry ever filled. If this fires, the order is
    #      CANCELLED — not taken at market — because the evidence that
    #      justified the trade no longer exists.
    #   3. TIMEOUT: if neither a fill nor an invalidation happens within
    #      ARM_WATCH_MAX_BARS bars, release at market exactly as before —
    #      the original "never skips a qualified signal" guarantee holds
    #      whenever the market gave no reason to doubt the setup.
    # This is patience with a point, not strictness for its own sake: it
    # changes WHEN and WHETHER an already-qualified setup is risked, using
    # the market's own next few bars as the deciding evidence — it does not
    # add a single new score threshold, confluence requirement, or rejection
    # gate. Nothing about which setups qualify has changed.
    ARM_WATCH_ENABLED           = True
    ARM_WATCH_MAX_BARS          = 4       # shares the anti-chase timeout; patience is bounded, not indefinite
    # Invalidation distance: how far beyond the signal's own origin price
    # (in xATR-M1) a REAL displacement bar must close before the idea is
    # abandoned. Deliberately wider than ordinary noise (CFG.MIN_SAFE_ATR_FRAC
    # territory) so a normal two-sided chop never trips it — this is for a
    # genuine, confirmed resumption of the opposite side, not a wiggle.
    ARM_WATCH_INVALIDATION_ATR  = 0.65

    # --- Section D: the Signal Vettor -- one rich pre-send check ---
    VETTOR_ENABLED             = True
    VETTOR_REGRESSION_LOOKBACK = 20     # "the last 20 closed M1 candles" per the prompt, verbatim
    VETTOR_BOOTSTRAP_SAMPLES   = 200
    VETTOR_BOOTSTRAP_HORIZON   = 5
    VETTOR_OF_LOOKBACK_BARS    = 3
    VETTOR_WEIGHTS = {
        "price_action": 0.14,
        "channel":      0.14,
        "projection":   0.14,
        "rsi_mtf":      0.10,
        "orderflow":    0.14,
        "footprint":    0.12,
        "zone":         0.12,
        "other":        0.10,
    }
    VETTOR_EXPLOSIVE_EXTRA_STRICT = 0.20  # additional support required when explosive / impulse-extended
    VETTOR_FLIP_MARGIN         = 0.20   # opposite side must beat the original by at least this margin to be considered
    # V4.0t: a flip is a second-guess of the bot's own primary read, so it is
    # held to a strictly higher bar than a plain confirm. 14:51/14:52 in the
    # 21-Sep log: a 4/6-confluence SELL was dropped, then a 2/6-confluence BUY
    # in the opposite direction fired one bar later and lost the full stop.
    VETTOR_FLIP_EXTRA_STRICT   = 0.12
    # V4.0s: channel/projection are trend-following by construction, so at
    # fixed weights they oppose every reversal on principle. Split the channel
    # sub-score's slope term and mean-reversion term by signal kind instead.
    VETTOR_CHANNEL_SLOPE_W_EXPANSION = 0.75
    VETTOR_CHANNEL_SLOPE_W_REVERSAL  = 0.30
    VETTOR_SPREAD_CONF_PENALTY = 0.7    # confidence multiplier applied when spread is currently unusually wide

    # --- Section E / constraint #2: log-only visibility for post-entry signals ---
    # Replaces V4.0's Executor._check_invalidation entirely. Nothing here ever
    # closes a position -- it only writes a WARN line so a post-entry opposing
    # break is auditable in the next log review, per the user's explicit
    # instruction to trust the vetted entry and the stop-loss.
    POST_ENTRY_VISIBILITY_LOG_ENABLED = True

    # --- Constraint #3: partial-TP profit management (kept/added, NOT invalidation) ---
    PARTIAL_TP_ENABLED   = True
    PARTIAL_TP_FRACTION  = 0.4    # bank ~40% of the batch (2 of 5) at the milestone
    PARTIAL_TP_PROGRESS  = 0.50   # trigger once price covers this fraction of the distance to the exhaustion target
    PARTIAL_TP_MIN_USD   = 3.0    # only bank if each remaining position is already at least this much in profit

    # ============================================================================
    # V3.6 — Built from a forensic trade-by-trade comparison of a 7/7-win day
    # (Mon 07/09) against a 6-loss/9 day (Tue 08/09) on live V3.5 output. Every
    # fix below is tied to a SPECIFIC reproducible failure mode found in the
    # Tuesday losers, and every fix was cross-checked against Monday's winners
    # to make sure it doesn't quietly reject good trades (one candidate fix —
    # a blanket "channel/projection disagree" penalty — was dropped/narrowed
    # for exactly this reason: it would have blocked a Monday winner).
    # ============================================================================

    # --- V3.6a: severe Vettor trajectory-conflict tripwire ---
    # Root cause: the Vettor's tick-level orderflow/footprint sub-scores
    # saturate to +-1.00 very easily and can outweigh the 20-bar regression
    # channel + bootstrap projection even when BOTH of the latter are
    # strongly against the trade (Tue 07:32 REVERSAL BUY: channel=-0.70
    # projection=-0.87, yet orderflow/footprint=+1.00/+1.00 pushed support to
    # +0.19 and it fired -> -$15.05). Deliberately narrow (both must be
    # SEVERELY negative, not just mildly) so it does not touch cases like
    # Monday's 10:45 winner (channel=-0.27 projection=-0.41, support=+0.15,
    # WON) where mild disagreement is normal noise, not a real conflict.
    VETTOR_SEVERE_CONFLICT_THRESH  = -0.5   # both channel AND projection must be <= this (side-aligned) to trip
    VETTOR_SEVERE_CONFLICT_PENALTY = 0.20   # added to confirm_min when tripped
    VETTOR_CONFIRM_MIN = 0.08           # modest general tightening (was 0.05; Tue 16:15 passed at exactly
                                             # 0.05 on a momentum=-0.02 alt-trigger expansion). Still comfortably
                                             # below every Monday winner's support (lowest was +0.14).

    # --- V3.6b: broaden the reversal confluence-count gate beyond "trending" ---
    # Root cause: Tue 08:57 REVERSAL BUY fired with n_confirmations=1 only
    # because regime="mixed" is exempt from the >=2-confluence rule -> -$14.72.
    # "range" stays exempt (genuinely mean-reverting context where a single
    # strong confirmation is legitimately enough); "mixed" no longer is.
    # V4.4 — "squeeze" moved OUT of the exempt set. All three of the 29-Sep
    # parallel-run shared losses (15:24, 16:27, 21:28 — every single fade
    # loss both bots had in common that day) were regime="squeeze" with
    # confluence as low as 1/6, each fading a clear HTF lean. A coiling M10
    # range can still sit inside a tradeable higher-timeframe direction —
    # that's a different situation from genuine two-sided chop and doesn't
    # deserve the same free pass "range" gets.
    REVERSAL_CONFLUENCE_REGIMES = ("trending", "mixed", "squeeze")

    # --- V3.6c: extreme-stretch stop-widening for continuation-direction fades ---
    # Root cause: Tue 11:10 and 14:11 REVERSAL SELLs were entered at
    # dist_ema21 ~1.74-1.78x the normal "overextended" trigger (17.1-17.5 vs a
    # ~9.8-10.4 threshold) -- both had PLENTY of confluence (4/5 and 3/5), so
    # more confirmations don't help here: an extreme, already-very-stretched
    # move carries materially elevated violent-snapback risk that a normal
    # ATR(M10)-based stop doesn't size for. Widening the stop specifically in
    # this situation gives the trade room to survive the bounce instead of
    # being stopped right before it would have resumed.
    EXTREME_STRETCH_MULT        = 1.6   # dist_ema21 > this x the normal 1.5*ATR "overextended" trigger
    EXTREME_STRETCH_SL_WIDEN_MULT = 1.3 # widen the dynamic SL by this factor when extreme-stretch fires

    # --- V3.6d: momentum floor on the weaker "momentum-BOS" expansion trigger ---
    # Root cause: the alt_trigger path (no real displacement bar, just an ROC
    # proxy) had no momentum floor. Tue 09:43 (momentum=+0.06, right after TWO
    # reversal attempts got hard-vetoed for fighting momentum on the prior two
    # bars) and Tue 16:15 (momentum=-0.02, actually negative) both fired and
    # lost -$14.73 / -$15.00. A genuine displacement-bar trigger is unaffected.
    EXPANSION_ALT_TRIGGER_MOM_MIN = 0.10

    # --- V3.6e: zone-breach awareness (the user's explicit "does the bot know
    # about DEM/SUP/SPT/RES" question) ---
    # zone_proximity_score previously only measured headroom to the NEXT
    # obstacle ahead of the trade; it never checked whether price already
    # closed THROUGH a supply/demand zone or a fresh EQH/EQL against the trade
    # in the last few bars -- a real gap, addressed here structurally even
    # though it wasn't the dominant driver in this specific 9-trade sample.
    #
    # V3.7 CORRECTION: a 3-day, 24-trade forensic check found this flag is
    # NOT actually predictive at full strength -- 15 of 24 confirmed trades
    # had it set, and 11 of those 15 (73%) WON, slightly ABOVE the overall
    # 70.8% win rate. The original 0.6 penalty was calibrated off a biased
    # sample (only the 4 losers were checked, not the full population).
    # Lowered to 0.3 -- still real evidence, but no longer strong enough to
    # meaningfully cost frequency on what is mostly noise.
    ZONE_BREACH_LOOKBACK_BARS = 6
    ZONE_BREACH_PENALTY        = 0.3

    # ============================================================================
    # V3.7 — Built from a 3-day (Wed/Thu/Fri), 24-trade forensic review of live
    # V3.6 output: 70.8% overall win rate (17W/7L, +$46.31) confirms V3.6's
    # fixes are working -- the REVERSAL engine alone is at 80% (12W/3L,
    # +$62.14) and its 3 losses don't share any exploitable signature (one
    # loss's Vettor support score, +0.32, sits ABOVE four separate winning
    # trades -- tightening the Vettor floor further would fit noise, not
    # signal, so the reversal side is deliberately left untouched this round).
    # The EXPANSION engine is the actual drag: 55.6% win rate (5W/4L,
    # -$15.83). Every fix below targets a specific, evidenced expansion
    # weakness and was checked against the 5 winners so it doesn't cost them.
    # ============================================================================

    # --- V3.7a: "range" regime no longer gets an easier displacement bar ---
    # Root cause: 2 of 4 expansion losses (Thu 13:14, 13:57) fired in "range"
    # regime, where the displacement threshold was being LOWERED (x0.75) --
    # backwards for a low-trend, chop-prone environment where breakouts are
    # inherently lower-probability. "squeeze" (genuine pre-breakout coiling,
    # a different and more legitimate setup) keeps the reduction; plain
    # "range" no longer does. Checked against the one range-regime winner
    # (Wed 08:11): it used the alt-trigger path, which this change doesn't
    # touch, so it's unaffected.
    EXPANSION_DISP_MULT_REDUCED_REGIMES = ("squeeze",)

    # --- V3.7b: momentum floor extended to ALL expansion triggers ---
    # Root cause: only the weaker alt-trigger path had a momentum floor
    # (V3.6d). The genuine-displacement path had none at all. Thu 13:14 fired
    # on a real displacement bar with momentum=-0.29 (clearly negative) and
    # lost. Deliberately lenient (only rejects clearly negative momentum, not
    # merely "not positive enough") so it doesn't touch Wed 13:20 (a winner
    # with momentum=-0.08, mildly negative) or Thu 13:57 (momentum=+0.13,
    # unaffected either way -- that loss looks like acceptable variance on a
    # genuinely strong displacement bar, not a fixable defect).
    EXPANSION_DISPLACEMENT_MOM_FLOOR = -0.15

    # ============================================================================
    # V3.8 — Built from a rigorous head-to-head, week-long comparison of V3.6
    # (baseline) against V3.7 running on IDENTICAL market days. Two classes of
    # finding: (1) a critical V3.7 implementation bug that quietly cost real
    # frequency and quality, confirmed and fixed; (2) genuinely new detection
    # capability, built from scratch, answering the standing request for the
    # bot to recognize traps and catch early expansion moves rather than only
    # reacting after the fact. See CFG.OBSTACLE_RETEST_* above (recalibrated)
    # and CFG.DEBOUNCE_MAX_BAR_GAP above (added robustness) for fix #1.
    # ============================================================================

    # --- V3.8 Advanced Intelligence: Coiled-Spring / Early-Expansion detector ---
    # See detect_coiled_spring_breakout() for the full rationale: catches the
    # FIRST break out of a genuine, SUSTAINED multi-bar compression, a bar or
    # two earlier than waiting for a full-size displacement candle allows —
    # directly answers the standing request to "detect early expansion moves
    # before they get exhausted." Tried only as a third fallback, after both
    # the primary displacement bar and the momentum-BOS alt-trigger have
    # already failed to find anything on this bar — never replaces them.
    COILED_SPRING_COMPRESSION_BARS      = 8
    COILED_SPRING_COMPRESSION_ATR_MULT  = 1.8
    COILED_SPRING_MIN_RANGE_ATR_MULT    = 0.9
    COILED_SPRING_MIN_BODY_PCT          = 0.55
    # Same discipline as the alt-trigger path (V3.6d): a trigger that doesn't
    # meet the full displacement-size bar still needs real momentum backing.
    COILED_SPRING_MOM_MIN               = 0.05

    # --- V3.8 Advanced Intelligence: liquidity-trap / stop-hunt recognition ---
    # See detect_liquidity_trap() for the full rationale: a genuine 3-part
    # trap signature (velocity + real rejection + order-flow absorption) is
    # materially stronger evidence than the plain sweep+rejection check that
    # already gates reversal entry, and now earns its own confluence vote —
    # directly answers the standing request to "identify traps and take
    # advantage of them to capture early reversal moves."
    LIQUIDITY_TRAP_LOOKBACK_BARS = 3

    # --- V3.7c: obstacle-already-rejected awareness ---
    # Root cause: 2 of 4 expansion losses (Wed 17:31 and 20:07, ~2.5 hours
    # apart) were BOTH breakout attempts through the exact same EQH level
    # that had already turned price back earlier that session. A level that
    # has already proven itself as a ceiling/floor this session is mechanically
    # weaker to break on a repeat attempt than a fresh, untested one -- basic
    # technical-analysis principle, though the direct evidence here is thin
    # (n=2), so the penalty is kept moderate (a caution nudge, not a veto).
    #
    # V3.8 BUG FIX: a head-to-head week-long run against the V3.6 baseline
    # showed this firing 250-400 TIMES PER DAY (should be rare) because the
    # detection only required loose proximity, not a real rejection candle.
    # Confirmed directly responsible for killing a genuine +$16.63 winner the
    # baseline caught the same day (dragged its headroom score down just
    # enough to break debounce continuity on the prior bar). Detection
    # tightened in obstacle_recently_rejected() itself (real test + real
    # rejection margin required); lookback shortened to be more session-
    # relevant. See that function's docstring for the full account.
    OBSTACLE_RETEST_LOOKBACK_BARS = 20
    OBSTACLE_RETEST_TOL_ATR_FRAC  = 0.10
    OBSTACLE_RETEST_MIN_REJECT_ATR_FRAC = 0.15
    OBSTACLE_RETEST_PENALTY       = 0.35

    # ========================================================================
    # V5.0 — SENTINEL. See the V5.0 section of the file header for the evidence
    # behind every number below (Mon-Thu 05-08 Oct V4.5 logs: 37 trades,
    # 24W/13L, -$14.88, profit factor 0.88).
    # ========================================================================
    V5_ENABLED                 = True
    V5_DATA_DIR                = ""          # "" = a v5_data/ folder next to this script
    V5_ENTRY_MODE              = "confirm"   # "confirm" (retest-confirm, default) | "arm_limit" (V4.5 behaviour)

    # --- equity-proportional risk (a fixed $13 was 13% of a ~$100 account) ---
    V5_RISK_PCT_EQUITY         = 10.0        # risk target = this % of equity ...
    V5_RISK_MIN_USD            = 6.0         # ... but never below this
    V5_MAX_RISK_PCT_EQUITY     = 18.0        # catastrophe cap: skip if the 0.01-lot floor forces more than this
    V5_SLIPPAGE_ALLOW_PX       = 0.10        # price units added to spread when costing a trade

    # --- static gates (each one switchable) ---
    V5_GATE_TRIGGER_QUALITY    = True
    V5_ALT_TRIG_MIN_RNG_ATR    = 1.00        # momentum-BOS trigger bar range must be >= 1.0 x ATR(M1)
    V5_ALT_TRIG_MIN_BODY       = 0.35        # ... and body >= 35% of range (not a doji)
    V5_GATE_RANGE_BREAKOUT     = True
    V5_GATE_LTF_OPPOSITION     = True
    V5_GATE_REV_NEEDS_SHIFT    = True
    V5_GATE_NET_RR             = True
    V5_MIN_NET_RR              = 0.15        # planned R minus costs (in R) must be >= this (kills stale/near-zero-reward setups only)
    V5_GATE_RISK_CAP           = True

    # --- grade (used only in elevated-caution states) ---
    V5_GRADE_ADX_STRONG        = 25.0
    V5_GRADE_ADX_OK            = 20.0
    V5_GRADE_NET_RR            = 0.50
    V5_GRADE_MAX_EXT_ATR       = 2.0
    V5_GRADE_A_MIN_POINTS      = 4

    # --- loss-memory guard (ENTRY-SIDE ONLY; never touches open trades) ---
    V5_GUARD_ENABLED           = True
    V5_SAMESIDE_MIN            = 45          # after a loss on a side, repeats within this need Grade A
    V5_LOCK_AFTER_LOSSES       = 2
    V5_LOCK_MIN                = 45
    V5_LOCK_MIN_3PLUS          = 90
    V5_PROBATION               = False       # Grade-A-only after a lock expires (replay: cost 3 winners, saved 0 -> off)
    V5_DAILY_HALT_PCT          = None        # V6.0: REMOVED (was 15.0). No daily halt of any kind.

    # --- retest-confirm entry ---
    V5_CONFIRM_MAX_BARS        = 6
    V5_CONFIRM_MIN_BODY        = 0.40        # reaction bar body >= 40% of its range
    V5_PULLBACK_TOL_ATR        = 0.10

    # --- shadow audit + edge journal + quarantine ---
    V5_SHADOW_ENABLED          = True
    V5_SHADOW_MAX_BARS         = 120
    V5_LEDGER_MAX_AGE_DAYS     = 14
    V5_GATE_QUARANTINE         = True
    V5_Q_MIN_N                 = 12          # real trades in a bucket before it can be quarantined
    V5_Q_Z                     = 1.0         # quarantine if meanR + Z*SE < 0
    V5_Q_SD_FLOOR              = 0.5
    V5_Q_RELEASE_MIN_N         = 8           # shadow trades needed to release a quarantine


    # ========================================================================
    # V6.0 — VOLUME SENTINEL. Evidence + reasoning are in the V6.0 header.
    # ========================================================================
    V6_ENABLED                 = True     # master switch for the volume gate (strict: no volume -> no entry)
    V6_TICK_SECONDS            = 4500     # tick history fetched per bar (was 600s -> delta was 0 for 99% of bars)
    V6_MIN_TICKS_PER_BAR       = 8        # aggressor-classified ticks needed before a bar uses tick-level volume
    V6_TICK_WEIGHT             = 0.65     # tick-level vs close-location blend where both exist
    V6_ZONE_LOOKBACK_BARS      = 6        # closed bars inspected for "volume in the region"
    V6_MIN_ZONE_TICKS          = 25       # ticks inside the band before tick-level zone flow is trusted
    V6_ZONE_REACH_ATR          = 2.0      # zones further than this x ATR(M1) from price are ignored
    V6_ZONE_HALF_ATR           = 0.30     # half-width (x ATR(M1)) given to point levels (swings, EQH/EQL, VWAP)
    V6_MAX_ZONES               = 8
    V6_PROFILE_BARS            = 360
    V6_PROFILE_STEP_ATR        = 0.25
    V6_HVN_MULT                = 1.6      # >= 1.6x median bin volume = high-volume node (wall)
    V6_LVN_MULT                = 0.5      # <= 0.5x = volume vacuum (price travels fast through it)

    # --- the strict entry confirmation (vf_evaluate) ---
    V6_MIN_SHARE               = 0.53     # V6.2 (was 0.56): quiet-market imbalance is 53-56%; 54%/55% near-misses blocked most evaluations
    V6_MIN_RVOL                = 0.50     # V6.2 (was 0.80): 0.80 vs a busier 120-bar median blocked EVERY evening bar (rvol3 sat at 0.5-0.8)
    V6_MIN_ZONE_ACTIVITY       = 0.50     # region volume vs one typical bar
    V6_CONTRA_VETO             = 0.62     # opposing share at/above this in the region = hard no
    V6_MIN_SCORE               = 0.10     # V6.2 (was 0.30): scores of +0.20..+0.29 were rejected
    V6_STRONG_SCORE            = 0.40     # V6.2 (was 0.52): keeps 'strong' reachable in a quiet tape
    V6_ABSORB_LOOKBACK_BARS    = 6
    V6_ABSORB_RVOL             = 1.15
    V6_BREAKOUT_RVOL           = 1.15
    V6_BREAKOUT_SHARE          = 0.58

    # --- risk memory: volume ESCALATION instead of lock-outs ---
    V6_ESCALATE_PER_LOSS       = 0.03     # V6.2 (was 0.05): 
    V6_ESCALATE_MAX            = 0.09     # V6.2 (was 0.15): 
    V6_ESCALATE_SAMESIDE       = 0.03     # V6.2 (was 0.05): 
    # NOTE: there is NO daily loss limit, NO loss lock and NO daily halt in V6.

    # --- volume-aware exhaustion target / reward ---
    V6_MIN_PLANNED_RR          = 0.60     # minimum clean room (x R) the target must offer
    V6_MIN_NET_RR              = 0.45     # V6.2 (was 0.50): 
    V6_MIN_NET_RR_STRONG       = 0.35     # V6.2 (was 0.40): 
    V6_TARGET_BASE_R           = 1.20     # cap on target distance with merely 'ok' flow
    V6_TARGET_MAX_R            = 2.40     # cap with the strongest flow
    V6_LOOKTHROUGH_SCORE       = 0.35     # V6.2 (was 0.45): 
    V6_EXT_ENABLED             = True     # extend the target (not just close) when volume still pushes
    V6_EXT_PROGRESS            = 0.70     # fraction of the way to target at which extension is considered
    V6_EXT_MIN_SCORE           = 0.40
    V6_EXT_MAX_COUNT           = 2
    V6_EXT_LOCK_FRAC           = 0.50     # on extension, lock this fraction of open profit with the stop

    # --- frequency: volume-zone engine + faster re-arming ---
    V6_ZONE_ENGINE             = True     # third signal engine: volume reaction at important zones
    V6_ZONE_TOUCH_ATR          = 0.35     # price must have tapped the zone within this x ATR(M1)
    V6_ZONE_MIN_BODY           = 0.35     # reaction bar body/range
    V6_RELEASE_ENABLED         = True     # no pullback came but flow is strong -> enter on the volume bar instead of cancelling
    V6_RELEASE_MIN_BARS        = 2
    # --- V6.1: ALWAYS-ON BIG-VOLUME SURGE TRACKER + ENGINE ---
    V6_SURGE_ENABLED           = True     # scan EVERY bar for big net buyer/seller volume, trade where it appears
    V6_SURGE_WINDOWS           = (1, 2, 3, 5)   # bar windows examined each bar
    V6_SURGE_SHARE             = 0.62     # aligned share of volume inside the window
    V6_SURGE_RVOL              = 1.25     # window volume vs rolling median (per bar)
    V6_SURGE_Z                 = 2.0      # net volume must be this many robust-sigmas above normal
    V6_SURGE_NET               = 0.30     # net volume per bar, as a fraction of a typical bar's volume
    V6_SURGE_MIN_MOVE_ATR      = 0.50     # price must have actually moved with the volume (a 'drive')
    V6_SURGE_RETRACE           = 0.40     # entry zone = retest of the surge zone, this fraction back from its extreme
    V6_SURGE_KEEP_BARS         = 60       # a surge stays a tracked zone for this many bars
    V6_SURGE_REARM_BARS        = 4        # do not re-signal the same surge sooner than this
    # --- V6.2: ANTI-SILENCE ---
    V6_ESCALATE_DECAY_MIN      = 60       # loss memory expires after this many minutes (it used to last until the next WIN —
                                          # and a bot that is not trading can never win, so it stayed 'on guard' all day)
    V6_IDLE_STEP_MIN           = 45       # no entry for this long -> relax the volume thresholds one step
    V6_IDLE_MAX_STEPS          = 3        # at most 3 steps (share -0.01, rvol -0.05, score -0.04 each; hard floors apply)
    V6_HEARTBEAT_MIN           = 15       # log a 'why no trade' summary this often
    V6_WATCHDOG_STALL_SEC      = 180      # log a loud warning if the main loop stalls this long
    V6_RECONNECT_AFTER_FAILS   = 6        # consecutive empty bar fetches before re-initialising MT5

    # ========================================================================
    # V7.0 — FLOW ENGINE (see the V7 block above vf_zone_flow for the evidence)
    # ========================================================================
    V7_SHRINK_K                = 12       # pseudo-ticks of Bulk-Volume-Classification prior blended into each bar's tick share
    V7_CALIB_BARS              = 900      # bars used to MEASURE whether flow predicts the next bars
    V7_CALIB_HORIZON           = 5        # forward bars for the information-coefficient test
    V7_CALIB_EVERY_SEC         = 300      # re-measure this often
    V7_GOV_WINDOW              = 40       # pass-rate governor window (evaluations)
    V7_GOV_LOW                 = 0.20     # pass-rate below this relaxes the score threshold (anti-silence)
    V7_GOV_HIGH                = 0.65     # pass-rate above this tightens it (anti-rubber-stamp)
    V7_GOV_MAX_RELAX           = 0.10
    V7_GOV_MAX_TIGHTEN         = 0.08
    V7_THR_FLOOR               = 0.0
    V7_ABSORB_LOOKBACK         = 10       # bars back in which the absorbing extreme may sit
    V7_ABSORB_MIN              = 0.35     # absorption strength (0..1) that counts as 'absorbing'
    V7_DEAD_ACTIVITY           = 0.30     # zone activity (x a typical bar) below this AND rvol3 below V7_DEAD_RVOL = dead tape
    V7_DEAD_RVOL               = 0.40
    V7_VETO_Z                  = 1.8      # opposing robust-z of the last 3 bars' net flow that vetoes (with real activity)
    V7_RELEASE_MIN_SCORE       = 0.25     # flow score needed to release an armed setup whose pullback never came
    V7_TRUST_MIN               = 0.20     # calibrated trust below this = flow is a light tie-break only and the veto is OFF
    V7_CSV_LOG                 = True     # write v7_evals_SPACE.csv next to the script (features per evaluation, for the next review)
    # ---- V7.1 quality-entry layer
    V7_IDB_ENABLED             = True     # intraday-bias model (VWAP / day open / EMA / 2h drift)
    V7_IDB_STRONG              = 0.45     # |bias| at/above this = the day has a clear owner
    V7_IDB_MILD                = 0.25
    V7_SIG_LEVEL_ATR           = 0.45     # a swept level within this x ATR(M10) of a significant level counts as that level
    V7_CONFIRM_BREAK_PREV      = True     # reaction candle must also close beyond the previous bar's extreme
    V7_SL_MIN_ATR_M10          = 0.65     # stop floor: never tighter than this x ATR(M10) (was only 1.3 x ATR(M1))

    DEBUG_MODE = True


class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    BLUE   = "\033[94m"
    MAGENTA= "\033[95m"
    CYAN   = "\033[96m"
    WHITE  = "\033[97m"
    GREY   = "\033[90m"
    BG_RED   = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_BLUE  = "\033[44m"


def _enable_windows_ansi():
    if os.name == "nt":
        try:
            k = ctypes.windll.kernel32
            k.SetConsoleMode(k.GetStdHandle(-11), 7)
        except Exception:
            pass


_enable_windows_ansi()


def _ts() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(msg: str, color: str = C.WHITE, tag: str = "INFO"):
    tag_color = {
        "INFO":   C.WHITE,
        "OK":     C.GREEN,
        "WARN":   C.YELLOW,
        "ERROR":  C.RED,
        "DEBUG":  C.GREY,
        "SIGNAL": C.MAGENTA,
        "TRADE":  C.CYAN,
        "EXIT":   C.BLUE,
        "STRUCT": C.YELLOW,
        "REGIME": C.CYAN,
        "SCORE":  C.MAGENTA,
    }.get(tag, C.WHITE)
    print(f"{C.DIM}[{_ts()}]{C.RESET} {tag_color}{C.BOLD}[{tag:6s}]{C.RESET} {color}{msg}{C.RESET}")

def debug(msg: str, color: str = C.GREY):
    if CFG.DEBUG_MODE:
        log(f"  {msg}", color, "DEBUG")


def banner(title: str, color: str = C.CYAN):
    bar = "=" * 78
    print(f"{color}{C.BOLD}{bar}\n  {title}\n{bar}{C.RESET}")


class MT5Client:
    def __init__(self):
        self.symbol_info = None
        self.point       = 0.01
        self.digits      = 2
        self.tick_value  = 1.0
        self.tick_size   = 0.01
        self.contract_size = 100.0
        self.currency    = "USD"

    def connect(self) -> bool:
        banner("MT5 CONNECTION", C.CYAN)
        log(f"Initializing MT5 terminal at: {CFG.MT5_PATH}", C.WHITE, "INFO")

        kwargs = {"path": CFG.MT5_PATH}
        if CFG.MT5_LOGIN:
            kwargs.update(login=CFG.MT5_LOGIN,
                          password=CFG.MT5_PASSWORD,
                          server=CFG.MT5_SERVER)

        if not mt5.initialize(**kwargs):
            log(f"mt5.initialize() failed: {mt5.last_error()}", C.RED, "ERROR")
            return False
        log("MT5 initialized OK", C.GREEN, "OK")

        acc = mt5.account_info()
        if acc is None:
            log(f"account_info() returned None: {mt5.last_error()}", C.RED, "ERROR")
            return False
        log(f"Account #{acc.login}  |  {acc.server}  |  bal={acc.balance:.2f} {acc.currency}  |  leverage=1:{acc.leverage}",
            C.GREEN, "OK")
        self.currency = acc.currency

        if not mt5.symbol_select(CFG.SYMBOL, True):
            log(f"Failed to select symbol {CFG.SYMBOL}: {mt5.last_error()}", C.RED, "ERROR")
            return False

        si = mt5.symbol_info(CFG.SYMBOL)
        if si is None:
            log(f"symbol_info({CFG.SYMBOL}) is None", C.RED, "ERROR")
            return False

        self.symbol_info   = si
        self.point         = si.point
        self.digits        = si.digits
        self.tick_value    = si.trade_tick_value
        self.tick_size     = si.trade_tick_size
        self.contract_size = si.trade_contract_size

        log(f"Symbol {CFG.SYMBOL}: point={self.point}  digits={self.digits}  "
            f"tick_size={self.tick_size}  tick_value={self.tick_value}  "
            f"contract={self.contract_size}", C.WHITE, "INFO")
        log(f"Trade mode: {si.trade_mode}   Filling: {si.filling_mode}   "
            f"Min lot: {si.volume_min}  Max lot: {si.volume_max}", C.WHITE, "INFO")

        return True

    def shutdown(self):
        mt5.shutdown()
        log("MT5 shutdown.", C.YELLOW, "INFO")

    def get_balance(self) -> float:
        acc = mt5.account_info()
        return acc.balance if acc else 0.0

    def get_equity(self) -> float:
        acc = mt5.account_info()
        return acc.equity if acc else 0.0

    def get_bars(self, timeframe, count) -> Optional[pd.DataFrame]:
        rates = mt5.copy_rates_from_pos(CFG.SYMBOL, timeframe, 0, count)
        if rates is None or len(rates) == 0:
            log(f"copy_rates_from_pos failed for tf={timeframe}: {mt5.last_error()}",
                C.RED, "ERROR")
            return None
        df = pd.DataFrame(rates)
        df["time"] = pd.to_datetime(df["time"], unit="s")
        return df

    def get_ticks(self, seconds: int = 300) -> Optional[pd.DataFrame]:
        utc_now = datetime.now(timezone.utc)
        frm = utc_now - timedelta(seconds=seconds)
        ticks = mt5.copy_ticks_range(CFG.SYMBOL, frm, utc_now, mt5.COPY_TICKS_ALL)
        if ticks is None or len(ticks) == 0:
            return None
        df = pd.DataFrame(ticks)
        df["time"] = pd.to_datetime(df["time_msc"], unit="ms")
        return df

    def spread_points(self) -> int:
        tick = mt5.symbol_info_tick(CFG.SYMBOL)
        if tick is None:
            return 9999
        return int(round((tick.ask - tick.bid) / self.point))

    def current_price(self, side: str) -> float:
        tick = mt5.symbol_info_tick(CFG.SYMBOL)
        return tick.ask if side == "buy" else tick.bid


def usd_to_price_distance(mt5c: MT5Client, usd: float, lot: float) -> float:
    val_per_price_per_lot = mt5c.tick_value / mt5c.tick_size
    return usd / (val_per_price_per_lot * lot)


def price_distance_to_usd(mt5c: MT5Client, dist: float, lot: float) -> float:
    val_per_price_per_lot = mt5c.tick_value / mt5c.tick_size
    return dist * val_per_price_per_lot * lot


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()

def rsi(s: pd.Series, n: int = 14) -> pd.Series:
    d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    rs = up / dn.replace(0, np.nan)
    return 100 - 100 / (1 + rs)

def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    h, l, c = df["high"], df["low"], df["close"]
    tr = pd.concat([(h - l),
                    (h - c.shift()).abs(),
                    (l - c.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1/n, adjust=False).mean()

def bollinger(s: pd.Series, n: int = 20, k: float = 2.0):
    ma = s.rolling(n).mean()
    sd = s.rolling(n).std(ddof=0)
    return ma, ma + k*sd, ma - k*sd, (2*k*sd)/ma

def adx(df: pd.DataFrame, n: int = 14) -> pd.Series:
    h, l, c = df["high"], df["low"], df["close"]
    up   = h.diff()
    dn   = -l.diff()
    plus_dm  = np.where((up > dn) & (up > 0), up, 0.0)
    minus_dm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = pd.concat([(h - l),
                    (h - c.shift()).abs(),
                    (l - c.shift()).abs()], axis=1).max(axis=1)
    atr_s = tr.ewm(alpha=1/n, adjust=False).mean()
    plus_di  = 100 * pd.Series(plus_dm,  index=df.index).ewm(alpha=1/n, adjust=False).mean() / atr_s
    minus_di = 100 * pd.Series(minus_dm, index=df.index).ewm(alpha=1/n, adjust=False).mean() / atr_s
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    return dx.ewm(alpha=1/n, adjust=False).mean()

def roc(s: pd.Series, n: int = 5) -> pd.Series:
    return (s / s.shift(n) - 1.0) * 100.0

def slope(s: pd.Series, n: int = 5) -> pd.Series:
    def _sl(x):
        if x.isna().any(): return np.nan
        y = x.values
        xs = np.arange(len(y))
        return np.polyfit(xs, y, 1)[0]
    return s.rolling(n).apply(_sl, raw=False)

def resample_ohlc(df: pd.DataFrame, minutes: int) -> pd.DataFrame:
    if df is None or df.empty: return df
    x = df.set_index("time")
    o = x["open"].resample(f"{minutes}min").first()
    h = x["high"].resample(f"{minutes}min").max()
    l = x["low"].resample(f"{minutes}min").min()
    c = x["close"].resample(f"{minutes}min").last()
    v = x["tick_volume"].resample(f"{minutes}min").sum() if "tick_volume" in x else None
    out = pd.DataFrame({"open": o, "high": h, "low": l, "close": c})
    if v is not None: out["tick_volume"] = v
    out = out.dropna().reset_index()
    return out

def session_vwap(df: pd.DataFrame) -> pd.Series:
    tp = (df["high"] + df["low"] + df["close"]) / 3.0
    v  = df["tick_volume"].astype(float)
    day = df["time"].dt.date
    vp = (tp * v).groupby(day).cumsum()
    vv = v.groupby(day).cumsum()
    return vp / vv.replace(0, np.nan)

def simple_divergence(df: pd.DataFrame, side: str, lookback: int = 20) -> bool:
    if len(df) < lookback + 2: return False
    window = df.iloc[-(lookback+1):-1]
    if "rsi" not in window.columns: return False

    last_bar = window.iloc[-1]
    prev_window = window.iloc[:-1]

    if side == "buy":
        min_low_idx = prev_window["low"].idxmin()
        min_low_price = prev_window.loc[min_low_idx, "low"]
        min_low_rsi = prev_window.loc[min_low_idx, "rsi"]
        return last_bar["low"] <= min_low_price * 1.002 and last_bar["rsi"] > min_low_rsi + 1.5
    else:
        max_high_idx = prev_window["high"].idxmax()
        max_high_price = prev_window.loc[max_high_idx, "high"]
        max_high_rsi = prev_window.loc[max_high_idx, "rsi"]
        return last_bar["high"] >= max_high_price * 0.998 and last_bar["rsi"] < max_high_rsi - 1.5


@dataclass
class Swing:
    idx:   int
    time:  pd.Timestamp
    price: float
    kind:  str

def find_swings(df: pd.DataFrame, left=3, right=3) -> List[Swing]:
    highs, lows = df["high"].values, df["low"].values
    out: List[Swing] = []
    for i in range(left, len(df) - right):
        if highs[i] == max(highs[i-left:i+right+1]):
            out.append(Swing(i, df["time"].iloc[i], float(highs[i]), "H"))
        if lows[i]  == min(lows[i-left:i+right+1]):
            out.append(Swing(i, df["time"].iloc[i], float(lows[i]),  "L"))
    return out

def structure_state(swings: List[Swing]) -> Dict[str, Any]:
    if len(swings) < 4:
        return {"bias": "neutral", "last_event": None, "last_swing_high": None, "last_swing_low": None}

    highs = [s for s in swings if s.kind == "H"]
    lows  = [s for s in swings if s.kind == "L"]
    if len(highs) < 2 or len(lows) < 2:
        return {"bias": "neutral", "last_event": None,
                "last_swing_high": highs[-1] if highs else None,
                "last_swing_low":  lows[-1]  if lows  else None}

    hh = highs[-1].price > highs[-2].price
    hl = lows[-1].price  > lows[-2].price
    lh = highs[-1].price < highs[-2].price
    ll = lows[-1].price  < lows[-2].price

    if hh and hl:   bias = "bullish"
    elif lh and ll: bias = "bearish"
    else:           bias = "neutral"

    return {
        "bias": bias,
        "last_swing_high": highs[-1],
        "last_swing_low":  lows[-1],
        "prev_swing_high": highs[-2],
        "prev_swing_low":  lows[-2],
    }

def detect_bos_choch(df: pd.DataFrame, swings: List[Swing], lookback_bars: int = 3) -> Optional[Dict[str, Any]]:
    if len(swings) < 3:
        return None
    state = structure_state(swings)
    sh = state.get("last_swing_high")
    sl = state.get("last_swing_low")

    for offset in range(2, 2 + lookback_bars):
        if offset >= len(df): continue
        c = df["close"].iloc[-offset]
        if sh and c > sh.price:
            return {"type": "BOS_up" if state["bias"] == "bullish" else "CHoCH_up", "level": sh.price}
        if sl and c < sl.price:
            return {"type": "BOS_dn" if state["bias"] == "bearish" else "CHoCH_dn", "level": sl.price}
    return None


def equal_levels(swings: List[Swing], tol: float) -> Dict[str, List[float]]:
    highs = sorted([s.price for s in swings if s.kind == "H"])
    lows  = sorted([s.price for s in swings if s.kind == "L"])
    def cluster(arr):
        out = []
        cur = []
        for p in arr:
            if not cur or abs(p - cur[-1]) <= tol:
                cur.append(p)
            else:
                if len(cur) >= 2: out.append(sum(cur)/len(cur))
                cur = [p]
        if len(cur) >= 2: out.append(sum(cur)/len(cur))
        return out
    return {"eqh": cluster(highs), "eql": cluster(lows)}

def bigger_pool_beyond(side: str, swept_level: float, cache: Dict[str, Any],
                       atr_m1: float, max_atr_mult: float = 3.0) -> Tuple[bool, Optional[float]]:
    """V4.5 — liquidity hierarchy. Answers the complaint directly: "the bot
    lacks deep knowledge about liquidity... it should be aware that liquidity
    will be swept and, based on how price is moving, detect that price is
    running to sweep liquidity."

    Real order flow often takes the NEAREST resting liquidity first and then
    continues toward a BIGGER, more obvious pool before genuinely reversing
    — smart money sweeping stops in stages, not all at once. A reversal that
    fires on the first (smaller) sweep while a second, bigger equal-high/
    equal-low cluster still sits untapped just beyond it is betting that the
    move is over when the more likely draw is still ahead. This does not
    forbid such a reversal — it only means the sweep just seen may not be
    THE liquidity event, so the trade needs the same strong-trend confluence
    bar used elsewhere in this file for a fade with reduced confidence.

    `side`: the reversal's side (which direction it is betting price turns).
    A sell-side reversal follows a high being swept, so the "beyond" pool to
    check for is another, more extreme, still-untapped equal-high; symmetric
    for buy."""
    if atr_m1 <= 0:
        return False, None
    pools: List[float] = []
    for d in (cache.get("liq_m1") or {}, cache.get("liq_m10") or {}):
        pools.extend(d.get("eqh" if side == "sell" else "eql", []))
    if not pools:
        return False, None
    if side == "sell":
        beyond = [p for p in pools if p > swept_level + 1e-9]
    else:
        beyond = [p for p in pools if p < swept_level - 1e-9]
    if not beyond:
        return False, None
    nearest_beyond = min(beyond) if side == "sell" else max(beyond)
    dist = abs(nearest_beyond - swept_level)
    if dist <= max_atr_mult * atr_m1:
        return True, nearest_beyond
    return False, None


def detect_sweep(df: pd.DataFrame, levels: Dict[str, List[float]], lookback: int = 3) -> Optional[Dict[str, Any]]:
    if len(df) < lookback + 1: return None
    for offset in range(2, 2 + lookback):
        if offset >= len(df): continue
        r = df.iloc[-offset]
        for lvl in levels["eqh"]:
            if r["high"] > lvl and r["close"] < lvl:
                return {"side": "sell", "level": lvl, "time": r["time"], "bar_high": r["high"], "bar_low": r["low"]}
        for lvl in levels["eql"]:
            if r["low"] < lvl and r["close"] > lvl:
                return {"side": "buy", "level": lvl, "time": r["time"], "bar_high": r["high"], "bar_low": r["low"]}
    return None


def sweep_has_follow_through(m1: pd.DataFrame, sweep: Dict[str, Any], trigger_idx: int,
                             lookback: int = 2) -> bool:
    """Priority 3 — 'post-sweep follow-through' check. A liquidity grab is only
    treated as a genuine sweep (i.e. exhaustion, not continuation) if price has
    NOT gone on to make a new extreme in the sweep direction in the bars since.
    Returns True if the sweep still looks like a genuine grab (no continuation),
    False if price kept running the sweep direction (treat sweep as invalid)."""
    match = m1.index[m1["time"] == sweep["time"]]
    if len(match) == 0:
        return True  # can't verify against fresh data -> don't block on this alone
    sweep_idx = int(match[0])
    start = sweep_idx + 1
    end = min(trigger_idx + 1, len(m1))
    if start >= end:
        return True
    window = m1.iloc[start:end].tail(lookback + (end - start))
    if window.empty:
        return True
    if sweep["side"] == "sell":   # swept an EQH -> expecting reversal DOWN
        continuation = bool((window["high"] > sweep["bar_high"]).any())
    else:                          # swept an EQL -> expecting reversal UP
        continuation = bool((window["low"] < sweep["bar_low"]).any())
    return not continuation


def detect_coiled_spring_breakout(m1: pd.DataFrame, i: int, atr_series: pd.Series,
                                  compression_bars: int = 8, compression_atr_mult: float = 1.8,
                                  min_range_atr_mult: float = 0.9, min_body_pct: float = 0.55) -> Dict[str, Any]:
    """V3.8 Advanced Intelligence — Early-Expansion / Coiled-Spring detector.

    Root motivation: the standard displacement-bar trigger is fundamentally
    REACTIVE — it only fires once a bar has ALREADY produced a large enough
    range, by which point a genuine breakout may already be partially spent.
    Trading a real squeeze breakout is different in kind: after several bars
    of genuine, sustained compression, even a bar that DOESN'T meet the full
    displacement-size requirement can be the real, early start of the move —
    catching it a bar or two sooner is the entire point of trading squeezes.

    Requires ALL of:
      1. SUSTAINED compression — the full high/low range of the
         `compression_bars` bars immediately before this one fits inside a
         tight band (<= compression_atr_mult x ATR). A single quiet bar is
         not a squeeze; several bars genuinely coiled together is.
      2. A clean break of that compression range on THIS bar's close.
      3. Real (if not full-size) conviction on the breaking bar: decent
         body% and at least a moderate range — not just a 1-tick poke
         outside the range, which would be noise, not a breakout.
    """
    result = {"is_coiled_spring": False, "direction": None, "compression_strength": 0.0}
    if i < compression_bars + 2 or i >= len(m1):
        return result
    a1 = atr_series.iloc[i]
    if pd.isna(a1) or a1 <= 0:
        return result

    pre_window = m1.iloc[i - compression_bars:i]
    if pre_window.empty:
        return result
    compression_range = pre_window["high"].max() - pre_window["low"].min()
    is_tight = compression_range <= compression_atr_mult * a1
    if not is_tight:
        return result

    bar = m1.iloc[i]
    rng = bar["high"] - bar["low"]
    body = abs(bar["close"] - bar["open"])
    body_pct = (body / rng) if rng > 0 else 0.0

    breaks_up = bar["close"] > pre_window["high"].max()
    breaks_dn = bar["close"] < pre_window["low"].min()
    direction = "buy" if breaks_up else ("sell" if breaks_dn else None)
    if direction is None:
        return result

    conviction_ok = body_pct >= min_body_pct and rng >= min_range_atr_mult * a1
    if not conviction_ok:
        return result

    result["is_coiled_spring"] = True
    result["direction"] = direction
    result["compression_strength"] = max(0.0, 1.0 - (compression_range / (compression_atr_mult * a1)))
    return result


def detect_liquidity_trap(side: str, m1: pd.DataFrame, sweep: Optional[Dict[str, Any]],
                          atr_m1: float, lookback: int = 3) -> Dict[str, Any]:
    """V3.8 Advanced Intelligence — explicit liquidity-trap / stop-hunt
    recognition, a first-class upgrade on the plain sweep+rejection check.

    A plain "sweep" (see detect_sweep) only asks "did a wick poke past a
    level and close back over the line" — a weak, easily-satisfied test that
    fires on ordinary noise as much as on genuine stop-hunts. A real trap has
    a specific, recognizable THREE-PART signature that ordinary noise rarely
    reproduces all at once:
      1. VELOCITY   — the spike bar's range is a genuine outlier vs the
                      immediately preceding bars (a real "grab", not drift).
      2. REJECTION  — price snaps back through the level by a MEANINGFUL
                      margin within a few bars (not a marginal close-back).
      3. ABSORPTION — order-flow on the spike bar itself actively opposes
                      the spike's own direction (real participants faded the
                      move as it happened, not just in hindsight).
    All three present -> high-confidence trap (confidence=1.0). Two of three
    still meaningfully outranks a plain sweep (confidence=0.67) and counts as
    a genuine trap. Fewer than two is not treated as a trap at all — this is
    a deliberately high bar so it functions as real signal, not noise.
    """
    result = {"is_trap": False, "confidence": 0.0, "reason": "no sweep evidence"}
    if not sweep or atr_m1 is None or atr_m1 <= 0:
        return result
    match = m1.index[m1["time"] == sweep["time"]]
    if len(match) == 0:
        return result
    sweep_idx = int(match[0])
    sweep_bar = m1.iloc[sweep_idx]

    prior_window = m1.iloc[max(0, sweep_idx - 10):sweep_idx]
    avg_range = (prior_window["high"] - prior_window["low"]).mean() if not prior_window.empty else atr_m1
    sweep_range = sweep_bar["high"] - sweep_bar["low"]
    velocity_ok = bool(pd.notna(avg_range) and avg_range > 0 and sweep_range > 1.4 * avg_range)

    after = m1.iloc[sweep_idx + 1: sweep_idx + 1 + lookback]
    rejection_ok = False
    if not after.empty:
        if side == "buy":   # swept an EQL -> want a strong close back ABOVE the level
            rejection_ok = bool((after["close"] - sweep["level"] >= 0.25 * atr_m1).any())
        else:                # swept an EQH -> want a strong close back BELOW the level
            rejection_ok = bool((sweep["level"] - after["close"] >= 0.25 * atr_m1).any())

    of_ok = False
    if "delta" in m1.columns:
        d = m1["delta"].iloc[sweep_idx]
        if pd.notna(d):
            of_ok = bool(d > 0) if side == "buy" else bool(d < 0)

    n_met = sum([velocity_ok, rejection_ok, of_ok])
    result["is_trap"] = n_met >= 2
    result["confidence"] = n_met / 3.0
    result["reason"] = f"velocity={velocity_ok} rejection={rejection_ok} absorption={of_ok}"
    return result


def is_displacement_bar(bar: pd.Series, atr_val: float,
                        atr_mult: float = None, body_pct: float = None) -> bool:
    """Shared displacement-candle test (extracted so expansion entries, reversal
    'original-trend still pushing' checks, the arbiter, and the early-invalidation
    exit all agree on one definition of 'a real displacement bar')."""
    if atr_mult is None: atr_mult = CFG.DISPLACEMENT_ATR_MULT
    if body_pct is None: body_pct = CFG.DISPLACEMENT_BODY_PCT
    if pd.isna(atr_val) or atr_val <= 0:
        return False
    rng = bar["high"] - bar["low"]
    if rng <= 0:
        return False
    body = abs(bar["close"] - bar["open"])
    return rng >= atr_mult * atr_val and body >= body_pct * rng


def dynamic_sl_usd(atr_m10: float) -> float:
    """Priority 5 — volatility-adjusted stop. Same fixed-fractional risk
    philosophy (0.01 lot, batch of 5) but the DOLLAR stop distance scales with
    current ATR(M10) instead of being a constant $20 regardless of regime.
    Clamped so quiet sessions don't get an unreasonably tight stop and
    news/extreme-trend sessions don't get an unreasonably wide one."""
    if atr_m10 is None or pd.isna(atr_m10) or atr_m10 <= 0:
        return CFG.SL_BASE_USD
    mult = atr_m10 / CFG.SL_ATR_BASELINE
    mult = max(CFG.SL_ATR_MIN_MULT, min(CFG.SL_ATR_MAX_MULT, mult))
    return CFG.SL_BASE_USD * mult


# ============================================================================
# V4.0h/i/j — structural stop, derived position size, R-anchored target.
# ============================================================================
def structural_stop_distance(side: str, price: float, m1: pd.DataFrame,
                             atr_m1: float, atr_m10: float, spread_dist: float) -> Dict[str, Any]:
    """V4.0h — place the stop beyond the swing that actually invalidates the
    idea, not at an arbitrary dollar amount.

    V3.8 used a flat dollar stop (dynamic_sl_usd) converted to a price
    distance. That has no relationship to where the trade is actually wrong,
    so it was simultaneously too tight in fast conditions and too wide in
    quiet ones, and it made "1R" mean a different thing on every trade.

    Returns the stop distance in PRICE units plus the anchor used, so the
    decision is auditable in the log.
    """
    n = len(m1)
    lb = min(CFG.STRUCT_SL_LOOKBACK_BARS, max(5, n - 2))
    window = m1.iloc[n - 1 - lb:n - 1]
    if window.empty:
        anchor, src = price, "none"
    elif side == "buy":
        anchor, src = float(window["low"].min()), "swing_low"
    else:
        anchor, src = float(window["high"].max()), "swing_high"

    raw = abs(price - anchor) + atr_m1 * CFG.STRUCT_SL_ATR_BUFFER + spread_dist
    floor_d = max(atr_m1 * CFG.SL_MIN_ATR_M1_MULT, atr_m10 * CFG.V7_SL_MIN_ATR_M10) + spread_dist
    ceil_d = max(floor_d + 1e-9, atr_m10 * CFG.SL_MAX_ATR_M10_MULT + spread_dist)

    dist = raw
    clamp = ""
    if dist < floor_d:
        dist, clamp = floor_d, "floored@ATR(M1)"
    elif dist > ceil_d:
        dist, clamp = ceil_d, "capped@ATR(M10)"
    return {"distance": float(dist), "anchor": float(anchor), "source": src,
            "raw": float(raw), "clamp": clamp}


def position_size_for_risk(mt5c: "MT5Client", risk_usd: float, sl_dist: float) -> float:
    """V4.0i — derive the lot so that a full stop always costs exactly
    RISK_PER_TRADE_USD. Without this, a structural stop would silently change
    the size of a loss from trade to trade and make every R-based rule below
    meaningless."""
    if CFG.RISK_MODE != "fixed_risk":
        return CFG.LOT
    if sl_dist <= 0:
        return CFG.MIN_LOT
    val_per_price_per_lot = mt5c.tick_value / mt5c.tick_size
    if val_per_price_per_lot <= 0:
        return CFG.MIN_LOT
    raw_lot = risk_usd / (sl_dist * val_per_price_per_lot)
    steps = math.floor(raw_lot / CFG.LOT_STEP)
    lot = steps * CFG.LOT_STEP
    lot = max(CFG.MIN_LOT, min(CFG.MAX_LOT, lot))
    return round(lot, 2)


def r_anchored_target(side: str, price: float, structural_target: float,
                      sl_dist: float, obstacle_distance: float,
                      atr_m1: float, min_rr: float) -> Dict[str, Any]:
    """V4.0j — the fix for the defect that cost the most money.

    V3.8 computed a target from a 60-bar fib/cone projection and then let any
    setup through if MIN_HEADROOM_RR_* (0.22!) of room existed. A 0.22R target
    against a 1.0R stop needs an 82% strike rate simply to break even, which
    is why the 21-Sep log shows four wins in five closed trades and a net
    loss.

    Here the obstacle defines the USABLE room (minus a buffer, so the target
    is not sitting inside the level that will reject price), and the setup is
    rejected outright unless that usable room is worth at least `min_rr`. The
    projection is then clamped into [min_rr x R, usable room] — so the bot
    never aims short of its own risk, and never aims through a wall.
    """
    usable = obstacle_distance - atr_m1 * CFG.TARGET_OBSTACLE_BUFFER_ATR
    need = min_rr * sl_dist
    if usable < need:
        return {"ok": False, "usable_rr": usable / max(sl_dist, 1e-9),
                "need_rr": min_rr, "target": None, "rr": 0.0}
    proj_dist = abs(structural_target - price)
    tgt_dist = max(need, min(proj_dist, usable))
    target = price + tgt_dist if side == "buy" else price - tgt_dist
    return {"ok": True, "usable_rr": usable / max(sl_dist, 1e-9),
            "need_rr": min_rr, "target": float(target),
            "rr": tgt_dist / max(sl_dist, 1e-9)}



def find_fvgs(df: pd.DataFrame, lookback: int = 60) -> List[Dict[str, Any]]:
    out = []
    n = len(df)
    start = max(2, n - lookback)
    for i in range(start, n - 1):
        h1, l1 = df["high"].iloc[i-2], df["low"].iloc[i-2]
        h3, l3 = df["high"].iloc[i],   df["low"].iloc[i]
        if h1 < l3:
            out.append({"type": "bull", "top": l3, "bot": h1, "idx": i,
                        "time": df["time"].iloc[i]})
        elif l1 > h3:
            out.append({"type": "bear", "top": l1, "bot": h3, "idx": i,
                        "time": df["time"].iloc[i]})
    return out

def find_order_blocks(df: pd.DataFrame, atr_series: pd.Series,
                      lookback: int = 80) -> List[Dict[str, Any]]:
    out = []
    n = len(df)
    start = max(3, n - lookback)
    for i in range(start, n - 3):
        rng = df["high"].iloc[i+1] - df["low"].iloc[i+1]
        body = abs(df["close"].iloc[i+1] - df["open"].iloc[i+1])
        a = atr_series.iloc[i+1]
        if pd.isna(a) or a == 0: continue
        if rng >= CFG.DISPLACEMENT_ATR_MULT * a and body >= CFG.DISPLACEMENT_BODY_PCT * rng:
            if df["close"].iloc[i+1] > df["open"].iloc[i+1] and df["close"].iloc[i] < df["open"].iloc[i]:
                out.append({"type": "bull",
                            "top": df["high"].iloc[i], "bot": df["low"].iloc[i],
                            "idx": i, "time": df["time"].iloc[i]})
            elif df["close"].iloc[i+1] < df["open"].iloc[i+1] and df["close"].iloc[i] > df["open"].iloc[i]:
                out.append({"type": "bear",
                            "top": df["high"].iloc[i], "bot": df["low"].iloc[i],
                            "idx": i, "time": df["time"].iloc[i]})
    return out


def supply_demand_zones(df: pd.DataFrame, atr_series: pd.Series,
                        lookback: int = 200) -> List[Dict[str, Any]]:
    out = []
    n = len(df)
    start = max(5, n - lookback)
    for i in range(start, n - 3):
        a = atr_series.iloc[i]
        if pd.isna(a) or a == 0: continue
        base_rng = df["high"].iloc[i] - df["low"].iloc[i]
        if base_rng > 0.6 * a: continue
        leg_before = df["close"].iloc[i] - df["close"].iloc[i-2]
        leg_after  = df["close"].iloc[i+2] - df["close"].iloc[i]
        if leg_after > 1.2 * a and leg_before > 0:
            out.append({"type": "demand", "top": df["high"].iloc[i],
                        "bot": df["low"].iloc[i], "idx": i, "time": df["time"].iloc[i]})
        elif -leg_after > 1.2 * a and leg_before < 0:
            out.append({"type": "supply", "top": df["high"].iloc[i],
                        "bot": df["low"].iloc[i], "idx": i, "time": df["time"].iloc[i]})
    return out


def compute_headroom(side: str,
                     price: float,
                     m1: pd.DataFrame,
                     m10: pd.DataFrame,
                     sd_zones: List[Dict[str, Any]],
                     liq_m10: Dict[str, List[float]],
                     sw_m10: List[Swing]) -> Dict[str, Any]:
    """V3.2: ignore BB bands and session extremes as hard walls — they caused
    false 'obstacle too close' / 0.25x ATR rejects on otherwise clean runs."""
    obstacles: List[Tuple[float, str]] = []

    for z in sd_zones:
        if side == "buy" and z["type"] == "supply" and z["bot"] > price:
            obstacles.append((z["bot"], f"supply@{z['bot']:.2f}"))
        if side == "sell" and z["type"] == "demand" and z["top"] < price:
            obstacles.append((z["top"], f"demand@{z['top']:.2f}"))

    if side == "buy":
        for lvl in liq_m10.get("eqh", []):
            if lvl > price:
                obstacles.append((lvl, f"EQH@{lvl:.2f}"))
    else:
        for lvl in liq_m10.get("eql", []):
            if lvl < price:
                obstacles.append((lvl, f"EQL@{lvl:.2f}"))

    recent_sw = sw_m10[-20:] if len(sw_m10) >= 20 else sw_m10
    for s in recent_sw:
        if side == "buy" and s.kind == "H" and s.price > price:
            obstacles.append((s.price, f"swingH@{s.price:.2f}"))
        if side == "sell" and s.kind == "L" and s.price < price:
            obstacles.append((s.price, f"swingL@{s.price:.2f}"))

    try:
        today = m1["time"].iloc[-1].date()
        m10_prev = m10[m10["time"].dt.date < today]
        if not m10_prev.empty:
            last_day = m10_prev["time"].dt.date.max()
            prev = m10_prev[m10_prev["time"].dt.date == last_day]
            pdh, pdl = prev["high"].max(), prev["low"].min()
            if side == "buy" and pdh > price:
                obstacles.append((pdh, f"PDH@{pdh:.2f}"))
            if side == "sell" and pdl < price:
                obstacles.append((pdl, f"PDL@{pdl:.2f}"))
    except Exception:
        pass

    if "ema200" in m10.columns and pd.notna(m10["ema200"].iloc[-1]):
        e200 = m10["ema200"].iloc[-1]
        if side == "buy" and e200 > price:
            obstacles.append((e200, f"EMA200@{e200:.2f}"))
        if side == "sell" and e200 < price:
            obstacles.append((e200, f"EMA200@{e200:.2f}"))

    atr_m10 = float(m10["atr"].iloc[-1]) if pd.notna(m10["atr"].iloc[-1]) else 0.0
    noise_threshold = atr_m10 * 0.18

    if side == "buy":
        valid_obstacles = [(p, s) for p, s in obstacles if p > price + noise_threshold]
        valid_obstacles.sort(key=lambda t: t[0])
        nearest = valid_obstacles[0] if valid_obstacles else None
        dist = nearest[0] - price if nearest else 5.0 * atr_m10
    else:
        valid_obstacles = [(p, s) for p, s in obstacles if p < price - noise_threshold]
        valid_obstacles.sort(key=lambda t: -t[0])
        nearest = valid_obstacles[0] if valid_obstacles else None
        dist = price - nearest[0] if nearest else 5.0 * atr_m10

    if not nearest:
        far = 5.0 * atr_m10 if atr_m10 > 0 else 1.0
        return {"obstacle_price": price + far if side == "buy" else price - far,
                "distance": far, "source": "open-sky",
                "atr_m10": atr_m10, "atr_ratio": 5.0, "all": []}

    return {
        "obstacle_price": nearest[0],
        "distance": max(dist, 0.0),
        "source": nearest[1],
        "atr_m10": atr_m10,
        "atr_ratio": (dist / atr_m10) if atr_m10 > 0 else 0.0,
        "all": valid_obstacles[:5],
    }


def headroom_score(headroom: Dict[str, Any]) -> float:
    r = headroom["atr_ratio"]
    if r <= 0.22: return -0.3
    if r <= 0.50: return  0.05
    if r <= 1.00: return  0.35
    if r <= 1.50: return  0.70
    return 1.0


def obstacle_recently_rejected(side: str, obstacle_price: Optional[float], m10: pd.DataFrame,
                               atr_m10: float, lookback_bars: int = 20, tol_frac: float = 0.10,
                               min_reject_atr_frac: float = 0.15) -> bool:
    """V3.7c, RECALIBRATED in V3.8 — has price already approached THIS SAME
    obstacle level and been turned back with a REAL, meaningful rejection?

    V3.8 BUG FIX: the V3.7 version only required a bar's high/low to drift
    within a loose 0.20xATR tolerance of the level AND close on the near
    side — a condition satisfied by almost ANY bar approaching almost ANY
    level in ordinary chop, not just genuine rejections. Live logs showed
    this firing 250-400 TIMES PER DAY (should be a rare, high-value flag),
    silently dragging headroom scores down across huge swaths of otherwise
    good candidates and — confirmed directly in the logs — breaking the
    debounce mechanism's bar-to-bar continuity, which killed a genuine
    +$16.63 winner that the baseline bot correctly caught the same day.

    Now requires the bar to have actually TESTED the level (wick reached
    within tol_frac) AND closed back away from it by a MEANINGFUL margin
    (min_reject_atr_frac), i.e. a real rejection candle, not just drift.
    Lookback also tightened from 40 to 20 M10 bars (~3.3h, more session-
    relevant than ~6.7h) to keep this a "recently and clearly" flag."""
    if obstacle_price is None or atr_m10 is None or atr_m10 <= 0:
        return False
    if len(m10) < lookback_bars + 1:
        return False
    tol = atr_m10 * tol_frac
    min_reject_dist = atr_m10 * min_reject_atr_frac
    window = m10.iloc[-(lookback_bars + 1):-1]
    if window.empty:
        return False
    if side == "buy":
        tested = window["high"] >= (obstacle_price - tol)
        rejected_hard = (obstacle_price - window["close"]) >= min_reject_dist
        hit = (tested & rejected_hard).any()
    else:
        tested = window["low"] <= (obstacle_price + tol)
        rejected_hard = (window["close"] - obstacle_price) >= min_reject_dist
        hit = (tested & rejected_hard).any()
    return bool(hit)


# ============================================================================
# V6.0 — VOLUME FLOW ENGINE  ("where is the money actually buying / selling?")
# ----------------------------------------------------------------------------
# WHY THIS EXISTS (forensic finding, week of 14-23 Oct 2026):
#   The old "orderflow" / "footprint" inputs were mathematically broken.
#   _augment_tail()/refresh_structure() only fetched the last 600 SECONDS of
#   ticks, so m1["delta"] was non-zero for ~10 of 1,500 bars and exactly 0.0
#   everywhere else. Every normaliser (m1["delta"].iloc[-50:-1].abs().mean())
#   was therefore ~5x too small, and tanh(delta / tiny) pinned the input at
#   +/-1.00 — 56% of all order-flow readings. A saturated input cannot tell a
#   good setup from a bad one, so the bot was effectively trading volume-blind.
#   Meanwhile the one volume-derived input that DID vary (the footprint
#   absorption read) was contradicting the trade in 5 of the 6 resolved losses.
#
# WHAT IT DOES NOW:
#   1. Quote-aggressor tick classification (ask lifted = buyer, bid hit =
#      seller; unchanged ticks are NEUTRAL instead of inheriting a sign).
#   2. Per-bar buy/sell volume for EVERY bar: tick-level where ticks exist,
#      close-location-value split of MT5 tick_volume elsewhere.
#   3. Zone volume: net buyer/seller volume INSIDE a price band (the region
#      the entry will be made in) over the last few bars.
#   4. A rolling volume profile (POC / high- and low-volume nodes) so targets
#      stop at real volume walls and run through volume vacuums.
#   5. vf_evaluate(): the strict confirmation the entry gate demands.
# ============================================================================
def _vf_clip(x: float, lo: float = -1.0, hi: float = 1.0) -> float:
    return float(max(lo, min(hi, x)))


# ============================================================================
# V7.0 — FLOW ENGINE  (replaces the V6 classifier / enrichment / evaluator)
# ----------------------------------------------------------------------------
# WHAT THE LOGS PROVED ABOUT V6 (26 Oct - 4 Nov 2026, 6 logs, 2,566 volume reads):
#   * "zone buy-share" had mean 49.4% and sd 5.4%: 90% of all reads sat between
#     40% and 55%. A 53% pass line on a signal that is that narrow is a coin flip,
#     and only 7% of reads passed. The gate blocked 125 setups that went on to make
#     +0.20R each on average (+25.4R in total) while the trades it PASSED averaged
#     about 0R. A filter that rejects winners as often as losers is not a filter.
#   * the "share" was close to a re-statement of price direction (corr with the
#     last-bar share = +0.59): quote ticks that rose were called "buying", so a
#     bounce that had ALREADY happened scored as buyer volume. That is lagging
#     confirmation, not order flow.
#   * "absorb=True" fired alongside "BUY-vol 48%" and rvol 2.9x: a tick-COUNT
#     spike (volatility) was being read as absorption.
#   * MT5 on this broker gives QUOTE ticks only (bid/ask, no trade prints, no real
#     volume, no buy/sell flags). True aggressor volume does not exist in this
#     feed, so every "delta" is an ESTIMATE. V7 treats it that way.
#
# WHAT V7 DOES INSTEAD
#   1. FEED PROBE   - detects real volume / buy-sell flags if the feed ever has them
#                     and says plainly which mode it is in.
#   2. ESTIMATOR    - confidence-weighted quote-aggressor ticks (ask-lift / bid-hit
#                     strongest, parallel re-quotes weaker) shrunk toward Bulk Volume
#                     Classification (Easley / Lopez de Prado / O'Hara) so sparse bars
#                     are never decided by a handful of ticks. Replaces the old
#                     close-location split.
#   3. NORMALISED   - every flow number is a robust z-score against its own recent
#                     distribution (median / MAD), not a fixed 53% line.
#   4. EFFORT v RESULT - absorption is heavy volume + little progress at an extreme,
#                     with a delta/price divergence, not "volume was high".
#   5. NODES        - volume profile with value area, POC, HVN / LVN; entries are
#                     snapped to real nodes behind price (never deeper than before).
#   6. SELF-CALIBRATING - at every refresh the engine measures, on the last ~900 bars,
#                     whether each flow feature actually predicted the next 5 bars
#                     (information coefficient). Features that do not are down-weighted
#                     to zero and the veto switches OFF with them. If the measurement
#                     is noise the bot says so and stops pretending.
#   7. VETO NOT GATE - volume now VETOES only a clear opposing push on real activity;
#                     otherwise it grades the setup (score -> grade/target/size of
#                     conviction). Pass-rate is governed to stay in a healthy band.
# ============================================================================
import math as _math

_V7: Dict[str, Any] = {
    "mode": "unknown",          # real | quote
    "probe": {},
    "calib": {"ic_cont": {}, "ic_rev": {}, "n_cont": 0, "n_rev": 0, "trust": 0.5,
              "w": {}, "t": None, "note": "not yet measured"},
    "pass_hist": [],            # recent evaluate() ok flags (pass-rate governor)
    "csv_t": None,
}
_V7_FEATS = ("vz3", "shdev3", "cvd10")


def _norm_cdf(x: np.ndarray) -> np.ndarray:
    erf = np.frompyfunc(_math.erf, 1, 1)
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=float) / _math.sqrt(2.0)).astype(float))


def v7_probe_feed(ticks: Optional[pd.DataFrame]) -> Dict[str, Any]:
    """Look at the raw tick frame once and report what the feed really contains."""
    info = {"ticks": 0, "has_volume": False, "has_real_volume": False, "has_buy_sell_flags": False,
            "has_last": False, "mode": "quote"}
    if ticks is None or len(ticks) == 0:
        return info
    info["ticks"] = int(len(ticks))
    try:
        if "volume" in ticks.columns:
            info["has_volume"] = bool((ticks["volume"].astype(float) > 0).mean() > 0.2)
        if "volume_real" in ticks.columns:
            info["has_real_volume"] = bool((ticks["volume_real"].astype(float) > 0).mean() > 0.2)
        if "last" in ticks.columns:
            info["has_last"] = bool((ticks["last"].astype(float) > 0).mean() > 0.2)
        if "flags" in ticks.columns:
            fl = ticks["flags"].astype(np.int64).values
            info["has_buy_sell_flags"] = bool((((fl & 32) > 0) | ((fl & 64) > 0)).mean() > 0.05)
    except Exception:
        pass
    if info["has_buy_sell_flags"] and (info["has_volume"] or info["has_real_volume"]):
        info["mode"] = "real"
    return info


def vf_classify_ticks(ticks: Optional[pd.DataFrame]) -> pd.DataFrame:
    """V7 aggressor classification. Returns time, mid, sgn (+1 buy / -1 sell / 0), w (confidence-weighted
    vote; real traded volume when the feed has it), and conf."""
    cols = ["time", "mid", "sgn", "w", "conf"]
    if ticks is None or len(ticks) < 3 or "bid" not in ticks.columns or "ask" not in ticks.columns:
        return pd.DataFrame(columns=cols)
    pr = v7_probe_feed(ticks)
    if _V7["probe"].get("mode") != pr["mode"] or not _V7["probe"]:
        _V7["probe"] = pr
        _V7["mode"] = pr["mode"]
        log(f"[V7FEED] ticks={pr['ticks']} real_volume={pr['has_volume'] or pr['has_real_volume']} "
            f"buy/sell_flags={pr['has_buy_sell_flags']} trade_last={pr['has_last']} -> mode={pr['mode'].upper()}"
            + ("" if pr["mode"] == "real" else
               " | QUOTE-ONLY FEED: no true aggressor volume exists on this symbol; buy/sell volume is an ESTIMATE "
               "(quote aggressor + Bulk Volume Classification). The calibrator measures whether it predicts anything."),
            C.CYAN if pr["mode"] == "real" else C.YELLOW, "V7FEED")
    bid = ticks["bid"].astype(float).values
    ask = ticks["ask"].astype(float).values
    good = (bid > 0) & (ask > 0)
    if good.sum() < 3:
        return pd.DataFrame(columns=cols)
    t = pd.to_datetime(ticks["time"]).values[good]
    if pr["mode"] == "real":
        fl = ticks["flags"].astype(np.int64).values[good]
        vol = (ticks["volume_real"].astype(float).values[good] if pr["has_real_volume"]
               else ticks["volume"].astype(float).values[good])
        vol = np.where(vol > 0, vol, 1.0)
        sgn = np.where((fl & 32) > 0, 1.0, np.where((fl & 64) > 0, -1.0, 0.0))
        keep = sgn != 0
        mid = ((bid[good] + ask[good]) / 2.0)[keep]
        return pd.DataFrame({"time": t[keep], "mid": mid, "sgn": sgn[keep], "w": vol[keep], "conf": np.ones(keep.sum())})
    bid, ask = bid[good], ask[good]
    mid = (bid + ask) / 2.0
    dbid = np.diff(bid, prepend=bid[0])
    dask = np.diff(ask, prepend=ask[0])
    dmid = np.diff(mid, prepend=mid[0])
    sgn = np.zeros(len(mid))
    conf = np.zeros(len(mid))
    lift = (dask > 0) & (dbid <= 0)          # offer lifted, bid did not follow -> buyer paid up
    hit = (dbid < 0) & (dask >= 0)           # bid hit, offer did not follow     -> seller hit down
    sgn[lift], conf[lift] = 1.0, 1.0
    sgn[hit], conf[hit] = -1.0, 1.0
    par = (sgn == 0) & (dmid != 0)           # both sides re-quoted together: ambiguous -> weaker vote
    sgn[par], conf[par] = np.sign(dmid[par]), 0.55
    # tick-rule zero-tick carry: an unchanged mid inherits the last sign, at low confidence, for a short run
    last_s, run = 0.0, 0
    for i in range(len(sgn)):
        if sgn[i] != 0:
            last_s, run = sgn[i], 0
        elif last_s != 0 and run < 3:
            sgn[i], conf[i] = last_s, 0.20
            run += 1
    return pd.DataFrame({"time": t, "mid": mid, "sgn": sgn, "w": conf.copy(), "conf": conf})


def _rolling_robust_z(x: pd.Series, win: int = 120, minp: int = 30) -> pd.Series:
    med = x.rolling(win, min_periods=minp).median().shift(1)
    mad = (x - med).abs().rolling(win, min_periods=minp).median().shift(1) * 1.4826
    sd = pd.concat([mad, x.rolling(win, min_periods=minp).std().shift(1) * 0.6], axis=1).max(axis=1)
    return ((x - med) / sd.replace(0, np.nan)).clip(-6, 6).fillna(0.0)


def vf_enrich_bars(m1: pd.DataFrame, cls: Optional[pd.DataFrame]) -> pd.DataFrame:
    """Adds vbuy / vsell / vnet / vtot / vshare / vtick / rvol / vcvd and the V7 columns vz (robust z of the
    bar's net flow), vz3, cvd z, impact (price travelled per unit of effort), tickcov."""
    n = len(m1)
    if n == 0:
        return m1
    tv = (m1["tick_volume"].astype(float).values if "tick_volume" in m1.columns else np.ones(n))
    tv = np.where(tv > 0, tv, 1.0)
    o, h, l, c = (m1[k].astype(float).values for k in ("open", "high", "low", "close"))
    dP = c - o
    sig = pd.Series(dP).rolling(60, min_periods=15).std().shift(1).bfill().replace(0, np.nan).fillna(1e-6).values
    bvc = np.clip(_norm_cdf(dP / np.maximum(sig, 1e-9)), 0.02, 0.98)      # Bulk Volume Classification share

    share = bvc.copy()
    from_tick = np.zeros(n, dtype=bool)
    nd_arr = np.zeros(n)
    if cls is not None and len(cls):
        d = cls.copy()
        d["bar"] = pd.to_datetime(d["time"]).dt.floor("1min")
        d["bw"] = np.where(d["sgn"] > 0, d["w"], 0.0)
        d["sw"] = np.where(d["sgn"] < 0, d["w"], 0.0)
        agg = d.groupby("bar")[["bw", "sw"]].sum()
        keys = m1["time"].dt.floor("1min")
        bw = np.nan_to_num(keys.map(agg["bw"]).astype(float).values)
        sw = np.nan_to_num(keys.map(agg["sw"]).astype(float).values)
        dec = bw + sw
        ok = dec >= CFG.V6_MIN_TICKS_PER_BAR
        K = CFG.V7_SHRINK_K                                                # pseudo-observations of the BVC prior
        with np.errstate(divide="ignore", invalid="ignore"):
            post = np.where(dec > 0, (bw + K * bvc) / np.maximum(dec + K, 1e-9), bvc)
        share = np.where(ok, post, bvc)
        from_tick, nd_arr = ok, dec
    m1["vtot"] = tv
    m1["vshare"] = share
    m1["vbuy"] = tv * share
    m1["vsell"] = tv * (1.0 - share)
    m1["vnet"] = m1["vbuy"] - m1["vsell"]
    m1["vtick"] = from_tick
    m1["tickdec"] = nd_arr
    med = pd.Series(tv, index=m1.index).rolling(60, min_periods=10).median().shift(1)
    m1["rvol"] = (pd.Series(tv, index=m1.index) / med.replace(0, np.nan)).fillna(1.0)
    m1["vcvd"] = m1["vnet"].cumsum()
    nrm = m1["vnet"] / med.replace(0, np.nan).fillna(float(np.median(tv)))
    m1["vz"] = _rolling_robust_z(nrm)
    m1["vz3"] = m1["vz"].rolling(3, min_periods=1).sum() / math_sqrt3
    atr_ = m1["atr"] if "atr" in m1.columns else pd.Series((h - l), index=m1.index).rolling(14, min_periods=3).mean()
    rng_atr = (pd.Series(h - l, index=m1.index) / atr_.replace(0, np.nan)).fillna(1.0)
    m1["impact"] = (rng_atr / m1["rvol"].clip(lower=0.2)).clip(0, 8)      # low impact = lots of effort, little result
    return m1


math_sqrt3 = _math.sqrt(3.0)


# ---------------------------------------------------------------------------
# V7 flow features for the evaluator
# ---------------------------------------------------------------------------
def v7_cvd_divergence(closed: pd.DataFrame, s: int, atr1: float) -> float:
    """+ strength (0..1) when price makes a new extreme (lower low for buy / higher high for sell) but the
    cumulative flow does NOT confirm it (flow low is higher / flow high is lower) = exhaustion of the pushing side."""
    if len(closed) < 26 or atr1 <= 0:
        return 0.0
    w = closed.iloc[-26:]
    px = w["low"].values if s > 0 else w["high"].values
    cv = w["vcvd"].values
    if s > 0:
        i2 = int(np.argmin(px[-9:])) + len(px) - 9
        i1 = int(np.argmin(px[:-9]))
        made = px[i2] <= px[i1] + 0.10 * atr1
        better = cv[i2] - cv[i1]
    else:
        i2 = int(np.argmax(px[-9:])) + len(px) - 9
        i1 = int(np.argmax(px[:-9]))
        made = px[i2] >= px[i1] - 0.10 * atr1
        better = cv[i1] - cv[i2]
    if not made or better <= 0:
        return 0.0
    base = float(np.median(w["vtot"].values) or 1.0)
    return float(_vf_clip(better / (3.0 * base), 0.0, 1.0))


def v7_absorption(closed: pd.DataFrame, s: int, atr1: float) -> Dict[str, float]:
    """Effort-vs-result at the extreme. Heavy effort (rvol) + low impact + the pushing side's flow dominating the
    extreme bar + price then refusing to continue. Returns strength 0..1."""
    out = {"strength": 0.0, "bar_idx": -1}
    if len(closed) < 12 or atr1 <= 0:
        return out
    lk = closed.iloc[-CFG.V7_ABSORB_LOOKBACK:]
    ix = int(np.argmin(lk["low"].values)) if s > 0 else int(np.argmax(lk["high"].values))
    ext = lk.iloc[ix]
    after = lk.iloc[ix + 1:]
    wide = closed.iloc[-40:]
    tol = max(1.0 * atr1, 0.25 * float(wide["high"].max() - wide["low"].min()))     # lowest/highest quarter of the window
    at_ext = (float(ext["low"]) <= float(wide["low"].min()) + tol) if s > 0 else \
             (float(ext["high"]) >= float(wide["high"].max()) - tol)
    effort = _vf_clip((float(ext["rvol"]) - 1.0) / 1.0, 0.0, 1.0)
    low_impact = _vf_clip((1.2 - float(ext["impact"])) / 1.0, 0.0, 1.0)
    pushing = (1.0 - float(ext["vshare"])) if s > 0 else float(ext["vshare"])     # the side that was driving price into it
    push = _vf_clip((pushing - 0.5) / 0.25, 0.0, 1.0)
    if len(after) >= 1:
        held = (float(after["low"].min()) >= float(ext["low"]) - 0.15 * atr1) if s > 0 else \
               (float(after["high"].max()) <= float(ext["high"]) + 0.15 * atr1)
        flip = _vf_clip(((float(after["vshare"].mean()) - 0.5) * s) / 0.12, 0.0, 1.0)
        rej = _vf_clip(((float(closed["close"].iloc[-1]) - float(ext["close"])) * s) / (0.8 * atr1), 0.0, 1.0)
    else:
        held, flip, rej = False, 0.0, 0.0
    if not (at_ext and held):
        return out
    st = 0.35 * effort + 0.20 * low_impact + 0.15 * push + 0.15 * flip + 0.15 * rej
    out["strength"], out["bar_idx"] = float(_vf_clip(st, 0.0, 1.0)), ix
    return out


def v7_value_area(prof: Optional[Dict[str, Any]], pct: float = 0.70) -> Optional[Dict[str, float]]:
    if not prof:
        return None
    tot = prof["tot"]
    if tot.sum() <= 0:
        return None
    i0 = int(np.argmax(tot))
    lo_i = hi_i = i0
    acc = float(tot[i0])
    goal = pct * float(tot.sum())
    n = len(tot)
    while acc < goal and (lo_i > 0 or hi_i < n - 1):
        up = float(tot[hi_i + 1]) if hi_i < n - 1 else -1.0
        dn = float(tot[lo_i - 1]) if lo_i > 0 else -1.0
        if up >= dn:
            hi_i += 1; acc += max(up, 0.0)
        else:
            lo_i -= 1; acc += max(dn, 0.0)
    st, lo = prof["step"], prof["lo"]
    return {"val": lo + lo_i * st, "vah": lo + (hi_i + 1) * st, "poc": prof["poc"]}


def v7_hvn_levels(prof: Optional[Dict[str, Any]], lo: float, hi: float) -> List[float]:
    """Centres of high-volume-node bins inside [lo, hi] (local maxima only)."""
    if not prof:
        return []
    st, p0, tot = prof["step"], prof["lo"], prof["tot"]
    thr = CFG.V6_HVN_MULT * prof["med"]
    i0 = max(0, int((lo - p0) / st))
    i1 = min(len(tot) - 1, int((hi - p0) / st))
    out = []
    for j in range(i0, i1 + 1):
        if tot[j] >= thr and (j == 0 or tot[j] >= tot[j - 1]) and (j == len(tot) - 1 or tot[j] >= tot[j + 1]):
            out.append(p0 + (j + 0.5) * st)
    return out


def v7_snap_pullback(side: str, level: float, price: float, atr1: float, cache: Dict[str, Any]) -> float:
    """Move a pullback entry level to a real volume node when one sits between the old level and price
    (so the entry gets SHALLOWER and volume-backed, never deeper: the logs showed NO_PULLBACK skipped +0.59R)."""
    prof = cache.get("vf_profile")
    if not prof or atr1 <= 0:
        return level
    lo, hi = (level, price - 0.05 * atr1) if side == "buy" else (price + 0.05 * atr1, level)
    if hi <= lo:
        return level
    nodes = v7_hvn_levels(prof, lo, hi)
    va = v7_value_area(prof)
    if va:
        for p in (va["poc"], va["val"], va["vah"]):
            if lo <= p <= hi:
                nodes.append(float(p))
    if not nodes:
        return level
    return float(max(nodes) if side == "buy" else min(nodes))


# ---------------------------------------------------------------------------
# V7 self-calibration: does the flow estimate predict anything in THIS feed, RIGHT NOW?
# ---------------------------------------------------------------------------
def _ic(a: np.ndarray, b: np.ndarray) -> Tuple[float, int]:
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    n = len(a)
    if n < 25 or a.std() < 1e-9 or b.std() < 1e-9:
        return 0.0, n
    ra = pd.Series(a).rank().values
    rb = pd.Series(b).rank().values
    return float(np.corrcoef(ra, rb)[0, 1]), n


def v7_feature_frame(m1: pd.DataFrame) -> pd.DataFrame:
    """Per-closed-bar flow features + the bar's extreme flags (used for storage and for the IC test)."""
    d = m1.iloc[:-1]
    f = pd.DataFrame({
        "time": d["time"].values, "close": d["close"].values,
        "atr": d["atr"].values if "atr" in d.columns else np.nan,
        "vz3": d["vz3"].values,
        "shdev3": (d["vshare"].rolling(3, min_periods=1).mean() - 0.5).values,
        "cvd10": ((d["vcvd"] - d["vcvd"].shift(10)) / (d["vtot"].rolling(60, min_periods=10).median() * 10)).values,
        "lo10": (d["low"] <= d["low"].rolling(10, min_periods=5).min()).astype(int).values,
        "hi10": (d["high"] >= d["high"].rolling(10, min_periods=5).max()).astype(int).values,
        "tick": d["vtick"].astype(int).values if "vtick" in d.columns else 0,
    })
    return f


def _v7_store_path() -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "v7_calib_store_SPACE.csv")


def v7_store_update(m1: pd.DataFrame):
    """Append bars that closed since the last update, with the flow features AS THEY WERE LIVE (so the stored
    sample is honest, not re-computed with hindsight). Keeps ~8,000 bars (~5.5 trading days) across restarts."""
    try:
        st = _V7.get("store")
        if st is None:
            p = _v7_store_path()
            st = pd.read_csv(p, parse_dates=["time"]) if os.path.exists(p) else pd.DataFrame()
        fr = v7_feature_frame(m1)
        if len(st):
            fr = fr[fr["time"] > st["time"].max()]
        else:
            fr = fr.iloc[-CFG.V7_CALIB_BARS:]
        if len(fr):
            st = pd.concat([st, fr], ignore_index=True).iloc[-8000:]
            _V7["store"] = st
            st.to_csv(_v7_store_path(), index=False)
        else:
            _V7["store"] = st
    except Exception as ex:
        log(f"V7 store update failed: {ex}", C.YELLOW, "WARN")


def v7_calibrate(m1: pd.DataFrame, now: Optional[datetime] = None) -> Dict[str, Any]:
    """Rank-IC of each flow feature vs the NEXT-H-BAR move (ATR units), in two contexts:
    continuation (all bars) and reversal (bars printing a fresh 10-bar extreme, feature signed toward the bounce).
    Overlapping windows are corrected for (n_eff = n / max(H, 10)); a feature only earns weight when its IC clears
    1.5 standard errors:  weight = clip((IC - 1.5*SE) / 0.10, 0, 1)."""
    cal = _V7["calib"]
    H = CFG.V7_CALIB_HORIZON
    if "vz" not in m1.columns or len(m1) < 300 or "atr" not in m1.columns:
        return cal
    st = _V7.get("store")
    d = st if (st is not None and len(st) >= 600) else v7_feature_frame(m1).iloc[-CFG.V7_CALIB_BARS:]
    d = d.reset_index(drop=True)
    atr_ = d["atr"].replace(0, np.nan).bfill()
    f = ((d["close"].shift(-H) - d["close"]) / atr_).values
    lows, highs = d["lo10"].values == 1, d["hi10"].values == 1
    ic_c, ic_r, w = {}, {}, {}
    n_c = n_r = 0
    for k in _V7_FEATS:
        x = d[k].values.astype(float)
        ic, n = _ic(x, f)
        ic_c[k], n_c = ic, max(n_c, n)
        xr = np.where(lows, x, np.where(highs, -x, np.nan))
        fr = np.where(lows, f, np.where(highs, -f, np.nan))
        both = lows & highs
        xr[both], fr[both] = np.nan, np.nan
        ir, nr = _ic(xr, fr)
        ic_r[k], n_r = ir, max(n_r, nr)
        se_c = 1.0 / math_sqrt(max(n / max(H, 10), 8))
        se_r = 1.0 / math_sqrt(max(nr / max(H, 10), 8))
        w[k + ":cont"] = float(_vf_clip((ic - 1.5 * se_c) / 0.10, 0.0, 1.0))
        w[k + ":rev"] = float(_vf_clip((ir - 1.5 * se_r) / 0.10, 0.0, 1.0))
    trust_c = max([w[k + ":cont"] for k in _V7_FEATS] + [0.0])
    trust_r = max([w[k + ":rev"] for k in _V7_FEATS] + [0.0])
    cal.update(ic_cont=ic_c, ic_rev=ic_r, n_cont=n_c, n_rev=n_r, w=w, trust_c=trust_c, trust_r=trust_r,
               trust=float(max(trust_c, trust_r)), t=now or datetime.now(),
               note="measured on %d stored bars, horizon %d" % (len(d), H))
    return cal


def math_sqrt(x: float) -> float:
    return _math.sqrt(x)


def v7_calib_text() -> str:
    c = _V7["calib"]
    if not c.get("t"):
        return "V7 CALIB: not measured yet"
    f = lambda d: " ".join(f"{k}={v:+.3f}" for k, v in d.items())
    return (f"V7 CALIB ({c['note']}): IC continuation[{f(c['ic_cont'])}] n={c['n_cont']} | "
            f"IC reversal[{f(c['ic_rev'])}] n={c['n_rev']} | trust cont={c.get('trust_c', 0):.2f} rev={c.get('trust_r', 0):.2f} "
            f"-> {'flow estimate IS predictive: weighted in' if c['trust'] >= CFG.V7_TRUST_MIN else 'flow estimate NOT predictive right now: acts as a light tie-break only, veto OFF'}")


# ============================================================================
# V7.1 — QUALITY ENTRY LAYER  (Fri 13 Nov log + the six earlier logs: 18 real trades)
# ----------------------------------------------------------------------------
# WHAT THE LEDGER SHOWS (9 W / 9 L, -$48.39; avg win 0.58R vs avg loss 1.01R, so the bot needs a 63% win rate and has 50%):
#   * 6 of Friday's 8 trades were BUYS on a day that fell from 3912 to 3889 (price below VWAP and below the day's open
#     the whole session). Four of them were stopped out and NONE of the four ever reached +0.5R: they were bought straight
#     into continuing sell pressure. H1 stayed "bullish" so the HTF gates called every buy "with the trend".
#   * Meanwhile 45+ SELL setups were rejected as "fighting strong bullish HTF" on the same day - a with-trend intraday sell.
#   * Entry trigger was one green M1 candle after a pullback tag: in a downtrend any bounce produces that candle.
#   * V7.0 regression: with the flow estimate measured as non-predictive (IC -0.02..-0.05 on 3,000-4,000 real bars all day,
#     trust 0.00), my "tie-break" release fired VOLUME_RELEASE market entries on any bar: 6 entries, -$23.29.
#   * ADX(M10)<20 trades: 6, 33% win, -$29.74.  Stops under 0.7xATR(M10): 5 trades, 40% win.
# V7.1 CHANGES
#   1. INTRADAY BIAS (IDB): VWAP side, day-open side, M10 EMA20/50 + slope, 2-hour drift -> one score in [-1,+1].
#      With a strong IDB, a counter-trend reversal needs BOTH a micro structure shift (CHoCH) AND a sweep of SIGNIFICANT
#      liquidity (M10 equal level, today's / yesterday's / 3-hour extreme, HTF POI). A with-trend reversal is no longer
#      vetoed by a slow H1 bias that disagrees with the day.
#   2. REACTION = STRUCTURE BREAK: the confirm candle must also close beyond the previous bar's extreme, not merely be green.
#   3. NO NOISE RELEASE: market-release on a missing pullback only with a MEASURED (predictive) strong flow read.
#   4. STOP FLOOR: >= 0.65 x ATR(M10) + spread (was 1.3 x ATR(M1), as little as 2.7 pts).
#   5. TELEMETRY: every trade logs MFE / MAE / hold time + entry features to v7_trades_SPACE.csv for the next review.
# ============================================================================
_V7_PATH: Dict[str, Any] = {"ticket": None, "mfe": 0.0, "mae": 0.0, "t0": None}


def _clip1(x: float, lim: float = 1.0) -> float:
    return float(max(-lim, min(lim, x)))


def v7_intraday_bias(cache: Dict[str, Any]) -> Dict[str, Any]:
    """Who owns today's tape? +1 = buyers, -1 = sellers. Uses only things a desk looks at first:
    session VWAP, the day's open, M10 EMA20/50 and slope, and the last two hours of drift."""
    out = {"score": 0.0, "parts": {}, "n": 0}
    m1, m10 = cache.get("m1"), cache.get("m10")
    if m10 is None or len(m10) < 60 or "atr" not in m10.columns:
        return out
    a10 = float(m10["atr"].iloc[-1]) if pd.notna(m10["atr"].iloc[-1]) else 0.0
    if a10 <= 0:
        return out
    price = float(m1["close"].iloc[-2]) if (m1 is not None and len(m1) > 3) else float(m10["close"].iloc[-1])
    parts: Dict[str, float] = {}
    if "vwap" in m10.columns and pd.notna(m10["vwap"].iloc[-1]):
        parts["vwap"] = _clip1((price - float(m10["vwap"].iloc[-1])) / (1.0 * a10))
    t = pd.to_datetime(m10["time"])
    idx = np.where(t.dt.date.values == t.iloc[-1].date())[0]
    if len(idx) >= 3:
        parts["day_open"] = _clip1((price - float(m10["open"].iloc[idx[0]])) / (1.5 * a10))
    cl = m10["close"].astype(float)
    e20, e50 = cl.ewm(span=20, adjust=False).mean(), cl.ewm(span=50, adjust=False).mean()
    parts["ema"] = 0.5 * _clip1(float(e20.iloc[-1] - e50.iloc[-1]) / (0.8 * a10)) + \
                   0.5 * _clip1(float(e20.iloc[-1] - e20.iloc[-7]) / (0.6 * a10))
    parts["drift2h"] = _clip1((price - float(cl.iloc[-13])) / (1.5 * a10))
    w = {"vwap": 0.30, "day_open": 0.25, "ema": 0.25, "drift2h": 0.20}
    tw = sum(w[k] for k in parts)
    if tw > 0:
        out["score"] = float(sum(parts[k] * w[k] for k in parts) / tw)
    out["parts"], out["n"] = {k: round(v, 2) for k, v in parts.items()}, len(parts)
    return out


def v7_bias_state(cache: Dict[str, Any], side: str) -> Tuple[float, bool, bool, bool]:
    """(idb, aligned_strong, opposed_strong, opposed_mild) for a trade on `side`."""
    if not CFG.V7_IDB_ENABLED:
        return 0.0, False, False, False
    idb = float((cache.get("v7_idb") or {}).get("score", 0.0))
    x = idb * (1 if side == "buy" else -1)
    return idb, x >= CFG.V7_IDB_STRONG, x <= -CFG.V7_IDB_STRONG, x <= -CFG.V7_IDB_MILD


def v7_level_significance(side: str, level: Optional[float], cache: Dict[str, Any]) -> Optional[str]:
    """Name of the SIGNIFICANT liquidity the swept `level` belongs to, else None.
    Significant = M10 equal highs/lows, today's or yesterday's extreme, the last-3-hours extreme, or a recent M10 swing."""
    if level is None:
        return None
    m10 = cache.get("m10")
    if m10 is None or len(m10) < 40 or "atr" not in m10.columns:
        return None
    a10 = float(m10["atr"].iloc[-1]) if pd.notna(m10["atr"].iloc[-1]) else 0.0
    if a10 <= 0:
        return None
    tol = CFG.V7_SIG_LEVEL_ATR * a10
    buy = side == "buy"
    cands: List[Tuple[str, float]] = []
    liq = cache.get("liq_m10") or {}
    for lv in liq.get("eql" if buy else "eqh", []) or []:
        cands.append(("M10-equal-level", float(lv)))
    t = pd.to_datetime(m10["time"])
    days = t.dt.date.values
    today = t.iloc[-1].date()
    body = m10.iloc[:-3]
    bd = days[:-3]
    col = "low" if buy else "high"
    fn = np.min if buy else np.max
    td = body[col].values[bd == today]
    if len(td) >= 3:
        cands.append(("today-extreme", float(fn(td))))
    prev = sorted({d for d in bd if d < today})
    if prev:
        pv = body[col].values[bd == prev[-1]]
        if len(pv):
            cands.append(("yesterday-extreme", float(fn(pv))))
    h3 = body[col].values[-18:]
    if len(h3):
        cands.append(("3h-extreme", float(fn(h3))))
    for sw in (cache.get("sw_m10") or [])[-8:]:
        if (buy and sw.kind == "L") or ((not buy) and sw.kind == "H"):
            cands.append(("M10-swing", float(sw.price)))
    for name, p in cands:
        if abs(level - p) <= tol or (buy and level < p and p - level <= 2 * tol) or ((not buy) and level > p and level - p <= 2 * tol):
            return name
    return None


def v7_track_path(ticket: Any, r_now: float):
    if _V7_PATH["ticket"] != ticket:
        _V7_PATH.update(ticket=ticket, mfe=0.0, mae=0.0, t0=datetime.now())
    _V7_PATH["mfe"] = max(_V7_PATH["mfe"], r_now)
    _V7_PATH["mae"] = min(_V7_PATH["mae"], r_now)


def v7_log_trade(sig: Any, pnl: float, R: float, reason: str, when: datetime):
    """One line per closed trade: how far it went for us (MFE) and against us (MAE) - the path data the logs lacked."""
    hold = (when - _V7_PATH["t0"]).total_seconds() / 60.0 if _V7_PATH.get("t0") else 0.0
    ctx = (sig.ctx or {}) if sig is not None else {}
    fl = ctx.get("flags") or {}
    log(f"[TRADEPATH] {getattr(sig, 'kind', '?')} {getattr(sig, 'side', '?')} fire={ctx.get('fire', '?')} R={R:+.2f} "
        f"MFE={_V7_PATH['mfe']:+.2f}R MAE={_V7_PATH['mae']:+.2f}R hold={hold:.0f}m idb={ctx.get('idb', 0):+.2f} "
        f"choch={fl.get('choch')} sig_liq={fl.get('sig_liq')} reason={reason}", C.BLUE, "TRADEPATH")
    if not CFG.V7_CSV_LOG:
        return
    try:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v7_trades_SPACE.csv")
        new = not os.path.exists(path)
        with open(path, "a", encoding="utf-8") as fh:
            if new:
                fh.write("ts,kind,side,trig,fire,regime,adx,idb,sig_liq,choch,decel,planned_rr,sl_dist,pnl,R,mfe,mae,hold_min,reason\n")
            fh.write(f"{when.isoformat(timespec='seconds')},{getattr(sig, 'kind', '')},{getattr(sig, 'side', '')},"
                     f"{getattr(sig, 'trig_kind', '')},{ctx.get('fire', '')},{getattr(sig, 'regime_at_signal', '')},"
                     f"{getattr(sig, 'adx_m10', 0):.1f},{ctx.get('idb', 0):.2f},{fl.get('sig_liq', '')},{fl.get('choch', '')},"
                     f"{fl.get('decel', '')},{getattr(sig, 'planned_rr', 0):.2f},{getattr(sig, 'sl_dist', 0):.2f},"
                     f"{pnl:.2f},{R:.2f},{_V7_PATH['mfe']:.2f},{_V7_PATH['mae']:.2f},{hold:.0f},{reason}\n")
    except Exception:
        pass


def vf_zone_flow(m1: pd.DataFrame, cls: Optional[pd.DataFrame], lo: float, hi: float,
                 n_bars: Optional[int] = None) -> Optional[Dict[str, Any]]:
    """Net buyer/seller volume that traded INSIDE [lo, hi] over the last n closed bars."""
    n_bars = n_bars or CFG.V6_ZONE_LOOKBACK_BARS
    if "vbuy" not in m1.columns or len(m1) < n_bars + 10:
        return None
    if hi < lo:
        lo, hi = hi, lo
    closed = m1.iloc[:-1]
    rec = closed.iloc[-n_bars:]
    base = float(closed["vtot"].iloc[-120:].median() or 1.0)
    hb, lb = rec["high"].values, rec["low"].values
    r = np.maximum(hb - lb, 1e-9)
    ov = np.clip(np.minimum(hb, hi) - np.maximum(lb, lo), 0, None) / r
    flat = (hb - lb) <= 1e-9
    if flat.any():
        cl = rec["close"].values
        ov = np.where(flat, ((cl >= lo) & (cl <= hi)).astype(float), ov)
    b_bar = float((rec["vbuy"].values * ov).sum())
    s_bar = float((rec["vsell"].values * ov).sum())
    buy, sell, src, nt = b_bar, s_bar, "bar", 0
    if cls is not None and len(cls):
        t0 = np.datetime64(rec["time"].iloc[0])
        sub = cls[(cls["time"].values >= t0) & (cls["mid"].values >= lo) & (cls["mid"].values <= hi)]
        nt = int(len(sub))
        if nt >= CFG.V6_MIN_ZONE_TICKS:
            bt = float(sub.loc[sub["sgn"] > 0, "w"].sum())
            st = float(sub.loc[sub["sgn"] < 0, "w"].sum())
            if bt + st > 0:
                sh_t = bt / (bt + st)
                sh_b = b_bar / max(b_bar + s_bar, 1e-9)
                sh = CFG.V6_TICK_WEIGHT * sh_t + (1.0 - CFG.V6_TICK_WEIGHT) * sh_b
                tot = max(b_bar + s_bar, float(nt))
                buy, sell, src = tot * sh, tot * (1.0 - sh), "tick+bar"
    tot = buy + sell
    share = buy / tot if tot > 0 else 0.5
    return {"buy": buy, "sell": sell, "net": buy - sell, "share": share, "total": tot,
            "activity": tot / max(base, 1e-9), "src": src, "ticks": nt}


def vf_profile(m1: pd.DataFrame, atr1: float, lookback: Optional[int] = None) -> Optional[Dict[str, Any]]:
    """Rolling volume-at-price profile (volume spread uniformly across each bar's range)."""
    lookback = lookback or CFG.V6_PROFILE_BARS
    if "vtot" not in m1.columns or len(m1) < 60 or not atr1 or atr1 <= 0:
        return None
    w = m1.iloc[:-1].iloc[-lookback:]
    step = max(atr1 * CFG.V6_PROFILE_STEP_ATR, 0.05)
    lo_p, hi_p = float(w["low"].min()), float(w["high"].max())
    nb = int((hi_p - lo_p) / step) + 2
    if nb > 600:
        step = (hi_p - lo_p) / 600.0
        nb = 602
    tot = np.zeros(nb)
    net = np.zeros(nb)
    lows, highs = w["low"].values, w["high"].values
    vt, vn = w["vtot"].values, w["vnet"].values
    for k in range(len(w)):
        i0 = int((lows[k] - lo_p) / step)
        i1 = int((highs[k] - lo_p) / step)
        cnt = i1 - i0 + 1
        tot[i0:i1 + 1] += vt[k] / cnt
        net[i0:i1 + 1] += vn[k] / cnt
    pos = tot[tot > 0]
    if len(pos) < 5:
        return None
    med = float(np.median(pos))
    return {"lo": lo_p, "step": step, "tot": tot, "net": net, "med": med,
            "poc": lo_p + (int(np.argmax(tot)) + 0.5) * step}


def vf_node_at(prof: Optional[Dict[str, Any]], price: float) -> str:
    if not prof:
        return "n/a"
    i = int((price - prof["lo"]) / prof["step"])
    if i < 0 or i >= len(prof["tot"]):
        return "outside"
    v = prof["tot"][i]
    if v >= CFG.V6_HVN_MULT * prof["med"]:
        return "HVN"
    if v <= CFG.V6_LVN_MULT * prof["med"]:
        return "LVN"
    return "avg"


def vf_first_wall(prof: Optional[Dict[str, Any]], side: str, price: float, max_dist: float) -> Optional[float]:
    """Nearest high-volume node AHEAD of the trade (a volume 'wall') within max_dist."""
    if not prof:
        return None
    step, lo = prof["step"], prof["lo"]
    thr = CFG.V6_HVN_MULT * prof["med"]
    n = len(prof["tot"])
    i0 = int((price - lo) / step)
    k = 1
    while k * step <= max_dist:
        j = i0 + k if side == "buy" else i0 - k
        if j < 0 or j >= n:
            break
        if prof["tot"][j] >= thr:
            return lo + (j + 0.5) * step
        k += 1
    return None


def v7_governor_offset() -> float:
    """Pass-rate governor: keeps the volume read from either silencing the bot or waving everything through.
    Looks at the last 40 evaluations (all kinds). Returns an additive change to the score threshold."""
    h = _V7["pass_hist"][-CFG.V7_GOV_WINDOW:]
    if len(h) < 20:
        return 0.0
    rate = sum(h) / len(h)
    if rate < CFG.V7_GOV_LOW:
        return -min(CFG.V7_GOV_MAX_RELAX, 0.5 * (CFG.V7_GOV_LOW - rate) / CFG.V7_GOV_LOW * CFG.V7_GOV_MAX_RELAX * 2)
    if rate > CFG.V7_GOV_HIGH:
        return min(CFG.V7_GOV_MAX_TIGHTEN, (rate - CFG.V7_GOV_HIGH) * 0.5)
    return 0.0


def v7_log_eval(side: str, kind: str, out: Dict[str, Any], price: float):
    """Append one row per evaluation so the NEXT round of logs can be analysed against outcomes."""
    if not CFG.V7_CSV_LOG:
        return
    try:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v7_evals_SPACE.csv")
        new = not os.path.exists(path)
        with open(path, "a", encoding="utf-8") as fh:
            if new:
                fh.write("ts,side,kind,price,ok,veto,score,thr,zone_share,bar_share,vz3,div,absorb,rvol3,activity,trust,mode\n")
            fh.write(f"{datetime.now().isoformat(timespec='seconds')},{side},{kind},{price:.3f},{int(out['ok'])},"
                     f"{int(out.get('veto', False))},{out['score']:.3f},{out.get('thr', 0):.3f},{out['share']:.3f},"
                     f"{out['bar_share']:.3f},{out.get('vz3', 0):.2f},{out.get('div', 0):.2f},{out.get('abs_strength', 0):.2f},"
                     f"{out['rvol']:.2f},{out['activity']:.2f},{out.get('trust', 0):.2f},{_V7['mode']}\n")
    except Exception:
        pass


def vf_evaluate(side: str, kind: str, m1: pd.DataFrame, cls: Optional[pd.DataFrame],
                zlo: float, zhi: float, atr1: float,
                min_score: Optional[float] = None) -> Dict[str, Any]:
    """V7 volume evaluation: graded score + narrow veto.
    ok  = no clear opposing push on real activity, tape not dead, and (flow score >= threshold OR the flow
          estimate has been measured as non-predictive, in which case it is only a tie-break).
    Fails CLOSED only when volume data is missing altogether."""
    s = 1 if side == "buy" else -1
    out: Dict[str, Any] = {"ok": False, "strong": False, "score": 0.0, "share": 0.5, "bar_share": 0.5,
                           "rvol": 0.0, "activity": 0.0, "absorb": False, "breakout": False,
                           "src": "none", "reasons": [], "zone": (zlo, zhi), "net": 0.0,
                           "veto": False, "vz3": 0.0, "div": 0.0, "abs_strength": 0.0, "trust": 0.0, "thr": 0.0,
                           "grade": "-"}
    if not CFG.V6_ENABLED:
        out.update(ok=True, strong=False, reasons=["volume gate disabled"])
        return out
    if "vbuy" not in m1.columns or "vz" not in m1.columns or len(m1) < 70:
        out["reasons"].append("no volume data")
        return out
    z = vf_zone_flow(m1, cls, zlo, zhi)
    if z is None:
        out["reasons"].append("zone volume unavailable")
        return out

    step = vf_idle_step()
    base_thr = (CFG.V6_MIN_SCORE if min_score is None else min_score)
    thr = max(CFG.V7_THR_FLOOR, base_thr - 0.03 * step + v7_governor_offset())
    out["thr"] = thr

    closed = m1.iloc[:-1]
    base = float(closed["vtot"].iloc[-120:].median() or 1.0)
    last = closed.iloc[-1]
    zs = z["share"] if s > 0 else 1.0 - z["share"]
    lbs = float(last["vshare"]) if s > 0 else 1.0 - float(last["vshare"])
    vz3 = s * float(last["vz3"])
    rvol3 = float(closed["vtot"].iloc[-3:].mean() / max(base, 1e-9))
    cal = _V7["calib"]
    trust = float(cal.get("trust_r" if kind == "reversal" else "trust_c", cal.get("trust", 0.5)) or 0.0)
    if not cal.get("t"):
        trust = 0.5                       # not measured yet: neutral
    m = 0.35 + 0.65 * trust               # share of the flow terms that count
    out.update(share=zs, bar_share=lbs, rvol=rvol3, activity=z["activity"], src=z["src"], net=s * z["net"],
               vz3=vz3, trust=trust)

    ab = v7_absorption(closed, s, atr1) if kind == "reversal" else {"strength": 0.0}
    dv = v7_cvd_divergence(closed, s, atr1) if kind == "reversal" else 0.0
    out["abs_strength"], out["div"] = float(ab["strength"]), float(dv)
    out["absorb"] = bool(ab["strength"] >= CFG.V7_ABSORB_MIN)
    dir_ok = (float(last["close"]) - float(last["open"])) * s > 0
    breakout = bool(kind == "expansion" and dir_ok and float(last["rvol"]) >= CFG.V6_BREAKOUT_RVOL and lbs >= CFG.V6_BREAKOUT_SHARE)
    out["breakout"] = breakout

    node = vf_node_at(_V7.get("prof_ref"), 0.5 * (zlo + zhi)) if _V7.get("prof_ref") else "n/a"
    if kind == "reversal":
        node_t = {"HVN": 0.8, "avg": 0.0, "LVN": -0.4}.get(node, 0.0)
    else:
        node_t = {"HVN": 0.0, "avg": 0.1, "LVN": 0.5}.get(node, 0.0)

    f_zone = _vf_clip((zs - 0.5) / 0.10)
    f_bar = _vf_clip((lbs - 0.5) / 0.20)
    f_mom = _vf_clip(vz3 / 2.0)
    f_rv = _vf_clip((rvol3 - 1.0) / 0.8)
    if kind == "reversal":
        score = m * (0.28 * _vf_clip(out["abs_strength"] * 2 - 0.2) + 0.20 * _vf_clip(dv * 2 - 0.2) + 0.14 * f_zone
                     + 0.12 * f_bar + 0.10 * f_mom + 0.08 * f_rv) + 0.08 * node_t
    elif kind == "surge":
        score = m * (0.30 * f_zone + 0.25 * f_bar + 0.20 * f_mom + 0.15 * f_rv) + 0.10 * node_t
    else:
        score = m * (0.26 * f_mom + 0.20 * f_zone + 0.15 * f_bar + 0.15 * f_rv + 0.12 * (1.0 if breakout else 0.0)) + 0.10 * node_t
    out["score"] = float(score)

    why: List[str] = []
    dead = (rvol3 < CFG.V7_DEAD_RVOL) or (z["activity"] < CFG.V7_DEAD_ACTIVITY and rvol3 < 0.60)
    if dead:
        why.append(f"dead tape (activity={z['activity']:.2f}x rvol3={rvol3:.2f})")
    opp = (1.0 - zs)
    heavy_push = (-vz3 >= CFG.V7_VETO_Z and lbs <= 0.40 and rvol3 >= 1.15)
    share_push = (opp >= CFG.V6_CONTRA_VETO and z["activity"] >= 0.8)
    absorbing = (kind == "reversal" and ab["strength"] >= CFG.V7_ABSORB_MIN)
    oppose_signals = bool(heavy_push or share_push or vz3 <= -0.60 or lbs <= 0.42 or zs <= 0.42)
    # Trust governs how much predictive edge we assign, but OBVIOUS opposing observed flow
    # must still block direction (quote/untrusted feeds were previously permissive -> misfires).
    veto = bool(((heavy_push or share_push) and not absorbing and trust >= CFG.V7_TRUST_MIN) or
                (oppose_signals and not absorbing and rvol3 >= 0.75))
    out["veto"] = veto
    out["oppose_signals"] = oppose_signals
    if veto:
        why.append(f"clear opposing push (opp-z={-vz3:.1f}, bar {lbs*100:.0f}%, zone opp {opp*100:.0f}%, rvol3={rvol3:.2f})")
    tie_break_only = trust < CFG.V7_TRUST_MIN
    # Unmeasured/non-predictive flow cannot CONFIRM an entry on its own. Allow only when tape is
    # clearly aligned and not opposed (prevents quote-mode trust-collapse from rubber-stamping trades).
    if tie_break_only and not dead and not oppose_signals and not veto and score >= 0.02 and lbs >= 0.50 and zs >= 0.50 and vz3 >= 0.00:
        out["reasons"] = why
        out["ok"] = True
        out["strong"] = False
        out["grade"] = "B"
        out["tie_break"] = True
    else:
        if tie_break_only and not dead and not veto and not oppose_signals:
            why.append("flow unmeasured/unpredictive (not a confirmation)")
        elif tie_break_only and oppose_signals and not veto:
            why.append("flow unmeasured/unpredictive and leaning against the trade")
        if (not tie_break_only) and score < thr:
            why.append(f"flow score {score:+.2f} < {thr:.2f}")
        out["reasons"] = why
        out["ok"] = not why
        out["strong"] = bool(out["ok"] and score >= CFG.V6_STRONG_SCORE and not tie_break_only)
        out["grade"] = "A" if out["strong"] else ("B" if out["ok"] else "-")
        out["tie_break"] = bool(tie_break_only)

    _V7["pass_hist"].append(1 if out["ok"] else 0)
    if len(_V7["pass_hist"]) > 200:
        _V7["pass_hist"] = _V7["pass_hist"][-200:]
    _VF_STATE["evals"] += 1
    if out["ok"]:
        _VF_STATE["oks"] += 1
    for w_ in why:
        vf_stat("dead-tape" if w_.startswith("dead") else "opposing-push" if w_.startswith("clear") else "score<thr")
    v7_log_eval(side, kind, out, float(0.5 * (zlo + zhi)))
    return out


_VF_STATE: Dict[str, Any] = {"last_fire": None, "hb": None, "stats": {}, "evals": 0, "oks": 0}


def vf_stat(key: str, n: int = 1):
    st = _VF_STATE["stats"]
    st[key] = st.get(key, 0) + n


def vf_idle_step(now: Optional[datetime] = None) -> int:
    """How many relaxation steps the volume thresholds have earned by sitting idle.
    Hard floors in vf_evaluate stop it from ever relaxing the safety checks (opposing-volume
    veto, latest-bars-agree, net-flow-agrees)."""
    now = now or datetime.now()
    if _VF_STATE["last_fire"] is None:
        _VF_STATE["last_fire"] = now
    idle_min = (now - _VF_STATE["last_fire"]).total_seconds() / 60.0
    return int(max(0, min(CFG.V6_IDLE_MAX_STEPS, idle_min // CFG.V6_IDLE_STEP_MIN)))


def vf_note_fire(now: Optional[datetime] = None):
    _VF_STATE["last_fire"] = now or datetime.now()


def vf_heartbeat(force: bool = False):
    """Every V6_HEARTBEAT_MIN minutes: say WHY nothing was traded (top volume-gate failure reasons)."""
    now = datetime.now()
    if _VF_STATE["hb"] is None:
        _VF_STATE["hb"] = now
        return
    if not force and (now - _VF_STATE["hb"]).total_seconds() < 60 * CFG.V6_HEARTBEAT_MIN:
        return
    st = _VF_STATE["stats"]
    top = sorted(st.items(), key=lambda kv: -kv[1])[:6]
    log(f"[HEARTBEAT] last {CFG.V6_HEARTBEAT_MIN}m: {_VF_STATE['evals']} volume evaluations, {_VF_STATE['oks']} confirmed | "
        f"idle relax step={vf_idle_step(now)}/{CFG.V6_IDLE_MAX_STEPS} | flow trust={_V7['calib'].get('trust', 0):.2f} "
        f"gov={v7_governor_offset():+.02f} mode={_V7['mode']} | top blockers: "
        + (", ".join(f"{k}x{v}" for k, v in top) if top else "none"), C.CYAN, "INFO")
    _VF_STATE["stats"], _VF_STATE["evals"], _VF_STATE["oks"], _VF_STATE["hb"] = {}, 0, 0, now


_VF_SURGES: List[Dict[str, Any]] = []      # recent big-volume zones (survives structure refreshes)


def vf_detect_surge(m1: pd.DataFrame, atr1: float) -> Optional[Dict[str, Any]]:
    """Big NET buyer/seller volume at ANY price, any time — no structure label needed.
    Looks at the last 1/2/3/5 closed bars; a surge needs (a) one side owning >= V6_SURGE_SHARE
    of the volume, (b) well above-normal volume, (c) net volume many robust-sigmas above the
    last 200 bars' distribution, and (d) price actually moving with it (a real drive)."""
    if "vnet" not in m1.columns or len(m1) < 150 or not atr1 or atr1 <= 0:
        return None
    closed = m1.iloc[:-1]
    base = float(closed["vtot"].iloc[-120:].median() or 1.0)
    best = None
    for k in CFG.V6_SURGE_WINDOWS:
        w = closed.iloc[-k:]
        tot = float(w["vtot"].sum())
        if tot <= 0:
            continue
        net = float(w["vnet"].sum())
        s = 1 if net > 0 else -1
        share = float(w["vbuy"].sum() / tot) if s > 0 else float(w["vsell"].sum() / tot)
        rv = tot / (base * k)
        hist = closed["vnet"].rolling(k).sum().iloc[-200:-k].dropna()
        if len(hist) < 50:
            continue
        mad = float((hist - hist.median()).abs().median()) * 1.4826
        sd = max(mad, float(hist.std() or 0.0) * 0.5, 1e-9)
        z = s * net / sd
        per_bar = s * net / (base * k)
        move = s * (float(w["close"].iloc[-1]) - float(w["open"].iloc[0])) / atr1
        last_dir = (float(w["close"].iloc[-1]) - float(w["open"].iloc[-1])) * s > 0
        if (share >= CFG.V6_SURGE_SHARE and rv >= CFG.V6_SURGE_RVOL and z >= CFG.V6_SURGE_Z and
                per_bar >= CFG.V6_SURGE_NET and move >= CFG.V6_SURGE_MIN_MOVE_ATR and last_dir):
            cand = {"side": "buy" if s > 0 else "sell", "k": k, "z": float(z), "share": share, "rvol": float(rv),
                    "per_bar": float(per_bar), "move_atr": float(move),
                    "lo": float(w["low"].min()), "hi": float(w["high"].max()),
                    "t": closed["time"].iloc[-1]}
            if best is None or cand["z"] > best["z"]:
                best = cand
    return best


def vf_track_surges(cache: Dict[str, Any]):
    """Called every bar: detect a big-volume surge, remember it as an important zone
    (it then also feeds the zone report / zone engine), and log it — even when no trade follows."""
    if not CFG.V6_SURGE_ENABLED:
        return
    m1 = cache.get("m1")
    if m1 is None or "vnet" not in m1.columns or len(m1) < 150:
        return
    a1 = float(m1["atr"].iloc[-2]) if pd.notna(m1["atr"].iloc[-2]) else 0.0
    cur_t = m1["time"].iloc[-2]
    horizon = cur_t - pd.Timedelta(minutes=CFG.V6_SURGE_KEEP_BARS)
    _VF_SURGES[:] = [z for z in _VF_SURGES if z["t"] >= horizon]
    sg = vf_detect_surge(m1, a1)
    cache["vf_surge_now"] = sg
    if sg and not any(z["t"] == sg["t"] and z["side"] == sg["side"] for z in _VF_SURGES):
        _VF_SURGES.append(dict(sg))
        log(f"[VOLSURGE] BIG NET {sg['side'].upper()} VOLUME over {sg['k']} bar(s): {sg['share']*100:.0f}% one-sided, "
            f"rvol={sg['rvol']:.2f}x, z={sg['z']:.1f}, price moved {sg['move_atr']:.2f}xATR, zone "
            f"[{sg['lo']:.2f}-{sg['hi']:.2f}] — tracked as a "
            f"{'support' if sg['side'] == 'buy' else 'resistance'} zone", C.MAGENTA, "VOLSURGE")


def vf_summary(v: Dict[str, Any], side: str) -> str:
    who = "BUY" if side == "buy" else "SELL"
    return (f"{who}-flow zone={v['share']*100:.0f}% bar={v['bar_share']*100:.0f}% vz3={v.get('vz3', 0):+.1f} "
            f"div={v.get('div', 0):.2f} absorb={v.get('abs_strength', 0):.2f} rvol3={v['rvol']:.2f} act={v['activity']:.2f}x "
            f"score={v['score']:+.2f}/{v.get('thr', 0):.2f} trust={v.get('trust', 0):.2f} grade={v.get('grade', '-')} "
            f"region=[{v['zone'][0]:.2f}-{v['zone'][1]:.2f}] src={v['src']}")


def vf_important_zones(cache: Dict[str, Any], price: float, atr1: float) -> List[Dict[str, Any]]:
    """Every 'important' zone near price: swings, EQH/EQL, OB, FVG, S/D, VWAP, POC."""
    reach = CFG.V6_ZONE_REACH_ATR * atr1
    zs: List[Dict[str, Any]] = []

    def add(name, lo, hi, role):
        lo, hi = float(min(lo, hi)), float(max(lo, hi))
        if hi < price - reach or lo > price + reach:
            return
        zs.append({"name": name, "lo": lo, "hi": hi, "role": role,
                   "dist": 0.0 if lo <= price <= hi else min(abs(price - lo), abs(price - hi))})

    half = CFG.V6_ZONE_HALF_ATR * atr1
    for sw in (cache.get("sw_m1") or [])[-14:]:
        add(f"swing{sw.kind}@{sw.price:.2f}", sw.price - half, sw.price + half, "support" if sw.kind == "L" else "resistance")
    for key in ("liq_m1", "liq_m10"):
        liq = cache.get(key) or {}
        for lv in liq.get("eql", []):
            add(f"EQL@{lv:.2f}", lv - half, lv + half, "support")
        for lv in liq.get("eqh", []):
            add(f"EQH@{lv:.2f}", lv - half, lv + half, "resistance")
    for key, tag in (("ob_m1", "OB1"), ("ob_m10", "OB10")):
        for ob in (cache.get(key) or [])[-6:]:
            add(f"{tag}-{ob['type']}", ob["bot"], ob["top"], "support" if ob["type"] == "bull" else "resistance")
    for key, tag in (("fvg_m1", "FVG1"), ("fvg_m10", "FVG10")):
        for fv in (cache.get(key) or [])[-6:]:
            add(f"{tag}-{fv['type']}", fv["bot"], fv["top"], "support" if fv["type"] == "bull" else "resistance")
    for sd in (cache.get("sd_m10") or [])[-6:]:
        add(f"{sd['type']}@{sd['bot']:.2f}", sd["bot"], sd["top"], "support" if sd["type"] == "demand" else "resistance")
    m1 = cache.get("m1")
    if m1 is not None and "vwap" in m1.columns and pd.notna(m1["vwap"].iloc[-2]):
        vw = float(m1["vwap"].iloc[-2])
        add(f"VWAP@{vw:.2f}", vw - half, vw + half, "support" if price > vw else "resistance")
    for sgz in _VF_SURGES[-8:]:
        add(f"SURGE-{sgz['side'].upper()}@{(sgz['lo']+sgz['hi'])/2:.2f}", sgz["lo"], sgz["hi"],
            "support" if sgz["side"] == "buy" else "resistance")
    prof = cache.get("vf_profile")
    if prof:
        add(f"POC@{prof['poc']:.2f}", prof["poc"] - half, prof["poc"] + half, "support" if price > prof["poc"] else "resistance")
    zs.sort(key=lambda z: z["dist"])
    return zs[:CFG.V6_MAX_ZONES]


def vf_zone_report(cache: Dict[str, Any], price: float, atr1: float) -> List[Dict[str, Any]]:
    """Net buy/sell volume at every important zone near price."""
    m1, cls = cache.get("m1"), cache.get("vf_cls")
    out = []
    if m1 is None or "vbuy" not in m1.columns:
        return out
    for z in vf_important_zones(cache, price, atr1):
        f = vf_zone_flow(m1, cls, z["lo"], z["hi"])
        if not f:
            continue
        dom = "BUY" if f["share"] >= CFG.V6_MIN_SHARE else ("SELL" if f["share"] <= 1 - CFG.V6_MIN_SHARE else "-")
        if f["activity"] < CFG.V6_MIN_ZONE_ACTIVITY:
            dom = "-"          # a "dominant" side with no volume behind it is not dominance
        out.append(dict(z, share=f["share"], net=f["net"], activity=f["activity"], dominant=dom,
                        node=vf_node_at(cache.get("vf_profile"), (z["lo"] + z["hi"]) / 2.0)))
    return out


def vf_zone_report_text(rep: List[Dict[str, Any]]) -> str:
    if not rep:
        return "no important zone within reach"
    return " | ".join(f"{r['name']} {r['dominant']} {r['share']*100:.0f}%buy net={r['net']:+.0f} "
                      f"act={r['activity']:.1f}x {r['node']}" for r in rep[:6])


def vf_pick_target(side: str, price: float, sl_dist: float, atr1: float,
                   obstacles: List[Tuple[float, str]], prof: Optional[Dict[str, Any]],
                   flow_score: float) -> Dict[str, Any]:
    """Volume-aware exhaustion target.
    - walks the obstacle ladder; stops short of the first obstacle that leaves
      >= V6_MIN_PLANNED_RR of clean room;
    - when volume flow is strong, 'looks through' a too-close obstacle to the
      next one instead of refusing the trade;
    - never targets beyond a high-volume wall (real resistance) once the
      minimum reward is secured;
    - the cap scales with flow strength (V6_TARGET_BASE_R .. V6_TARGET_MAX_R)."""
    s = 1 if side == "buy" else -1
    buf = atr1 * CFG.TARGET_OBSTACLE_BUFFER_ATR
    need = CFG.V6_MIN_PLANNED_RR * sl_dist
    strength = _vf_clip((flow_score - CFG.V6_MIN_SCORE) / max(CFG.V6_STRONG_SCORE + 0.15 - CFG.V6_MIN_SCORE, 1e-9), 0.0, 1.0)
    cap = (CFG.V6_TARGET_BASE_R + (CFG.V6_TARGET_MAX_R - CFG.V6_TARGET_BASE_R) * strength) * sl_dist
    obs = sorted([(abs(p - price), p, nm) for p, nm in obstacles if s * (p - price) > 0.1 * atr1])
    usable, why = None, "open-sky"
    for d, p, nm in obs:
        room = d - buf
        if room >= need:
            usable, why = room, f"{nm}"
            break
        if flow_score < CFG.V6_LOOKTHROUGH_SCORE:
            return {"ok": False, "target": None, "rr": 0.0, "why": f"{nm} leaves only {room/max(sl_dist,1e-9):.2f}R and flow too weak to look through"}
        why = f"looked-through {nm}"
    dist = cap if usable is None else min(usable, cap)
    wall = vf_first_wall(prof, side, price, dist + buf)
    if wall is not None:
        wd = abs(wall - price) - buf
        if wd >= need:
            if wd < dist:
                why += f" | volume wall@{wall:.2f}"
            dist = min(dist, wd)
    if dist < need:
        return {"ok": False, "target": None, "rr": 0.0, "why": f"only {dist/max(sl_dist,1e-9):.2f}R of room"}
    tgt = price + s * dist
    return {"ok": True, "target": float(tgt), "rr": float(dist / max(sl_dist, 1e-9)), "why": why}


def vf_attach(cache: Dict[str, Any], ticks: Optional[pd.DataFrame]):
    """Run once per bar (after m1 is refreshed): classify ticks, enrich m1 with
    volume columns, rebuild the volume profile. Stored on the structure cache."""
    m1 = cache.get("m1")
    if m1 is None or len(m1) < 70:
        return
    cls = vf_classify_ticks(ticks)
    vf_enrich_bars(m1, cls)
    cache["vf_cls"] = cls
    a1 = float(m1["atr"].iloc[-2]) if "atr" in m1.columns and pd.notna(m1["atr"].iloc[-2]) else 0.0
    cache["vf_profile"] = vf_profile(m1, a1) if a1 > 0 else None
    _V7["prof_ref"] = cache["vf_profile"]
    try:
        cache["v7_idb"] = v7_intraday_bias(cache)
    except Exception as e:
        cache["v7_idb"] = {"score": 0.0, "parts": {}, "n": 0}
        log(f"V7 intraday bias failed: {e}", C.YELLOW, "WARN")
    try:                                           # V7: measure, don't assume, that the flow estimate predicts anything
        now_ = datetime.now()
        last_ = _V7["calib"].get("t")
        if last_ is None or (now_ - last_).total_seconds() >= CFG.V7_CALIB_EVERY_SEC:
            prev_trust = _V7["calib"].get("trust")
            v7_store_update(m1)
            v7_calibrate(m1, now_)
            c_ = _V7["calib"]
            if _V7.get("calib_logged") is None or (now_ - _V7["calib_logged"]).total_seconds() >= 1800 \
                    or (prev_trust is not None and (prev_trust >= CFG.V7_TRUST_MIN) != (c_["trust"] >= CFG.V7_TRUST_MIN)):
                log("[V7CAL] " + v7_calib_text(), C.CYAN, "V7CAL")
                va = v7_value_area(cache["vf_profile"])
                if va:
                    log(f"[V7PROF] value area {va['val']:.2f}-{va['vah']:.2f} POC {va['poc']:.2f}", C.CYAN, "V7CAL")
                _V7["calib_logged"] = now_
    except Exception as e:
        log(f"V7 calibration failed: {e}", C.YELLOW, "WARN")
    vf_track_surges(cache)           # V6.1: always-on big-volume scan, every bar, in or out of a trade


def vf_brief(v: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """JSON-safe, compact copy of a vf_evaluate() result for Signal.ctx / journals."""
    if not v:
        return {"ok": False}
    out: Dict[str, Any] = {}
    for k in ("ok", "strong", "score", "share", "bar_share", "rvol", "activity", "absorb", "breakout",
              "src", "veto", "tie_break", "trust", "vz3", "thr", "grade", "net"):
        x = v.get(k)
        if isinstance(x, (float, np.floating)):
            out[k] = round(float(x), 3)
        elif isinstance(x, (bool, np.bool_)):
            out[k] = bool(x)
        else:
            out[k] = x
    out["oppose"] = bool(v.get("oppose_signals"))
    out["why"] = list(v.get("reasons") or [])[:3]
    return out


def bar_delta_from_ticks(ticks: pd.DataFrame, bars: pd.DataFrame) -> pd.Series:
    """V6.0 — signed aggressor-tick delta per bar (ask lifted = +, bid hit = -,
    unchanged ticks neutral). Replaces the V5 version whose forward-filled sign
    turned delta into a tick count, and whose 600s tick window left 99% of bars
    at exactly 0.0 (which then broke every delta normaliser downstream)."""
    if ticks is None or len(ticks) == 0 or bars is None or bars.empty:
        return pd.Series([0.0] * len(bars), index=bars.index)
    cls = vf_classify_ticks(ticks)
    if cls.empty:
        return pd.Series([0.0] * len(bars), index=bars.index)
    cls = cls.copy()
    cls["bar"] = pd.to_datetime(cls["time"]).dt.floor("1min")
    delta = (cls["sgn"] * cls["w"]).groupby(cls["bar"]).sum()
    idx_time = bars["time"].dt.floor("1min")
    return pd.Series([float(delta.get(x, 0.0)) for x in idx_time], index=bars.index)


def classify_regime(m10: pd.DataFrame) -> str:
    a  = atr(m10, CFG.ATR_LEN)
    ad = adx(m10, CFG.ADX_LEN)
    _, _, _, bw = bollinger(m10["close"], CFG.BB_LEN, CFG.BB_STD)
    atr_pct = a.rank(pct=True).iloc[-1]
    bw_pct  = bw.rank(pct=True).iloc[-1] if bw.notna().any() else 0.5
    adx_now = ad.iloc[-1] if pd.notna(ad.iloc[-1]) else 0
    atr_med = a.tail(200).median() if len(a) >= 200 else a.median()
    atr_last5 = a.tail(5).max()

    if atr_last5 > 3 * atr_med:      return "news"
    if bw_pct < 0.15 and adx_now < 22: return "squeeze"
    if adx_now > 25:                 return "trending"
    if adx_now < 18 and bw_pct < 0.40 and atr_pct < 0.60: return "range"
    return "mixed"


def classify_regime_stable(m10: pd.DataFrame, prev_regime: str) -> str:
    a = atr(m10, CFG.ATR_LEN)
    ad = adx(m10, CFG.ADX_LEN)
    _, _, _, bw = bollinger(m10["close"], CFG.BB_LEN, CFG.BB_STD)

    adx_now = ad.iloc[-1] if pd.notna(ad.iloc[-1]) else 0
    bw_pct = bw.rank(pct=True).iloc[-1] if bw.notna().any() else 0.5

    if adx_now > 30:
        return "trending"
    elif adx_now < 15 and bw_pct < 0.10:
        return "squeeze"
    elif adx_now < 15 and bw_pct < 0.35:
        return "range"

    return prev_regime


def _count_consecutive_displacement(df: pd.DataFrame, lookback: int = 8) -> int:
    """Section B — longest run of consecutive same-direction displacement bars
    in the last `lookback` CLOSED bars. 3+ in a row is a strong explosive-move
    signature (used slightly looser displacement criteria than the entry
    trigger, since this is a regime read, not an entry decision)."""
    if len(df) < lookback + 2:
        return 0
    a_series = atr(df, CFG.ATR_LEN)
    window = df.iloc[-(lookback + 1):-1]
    atrs = a_series.iloc[-(lookback + 1):-1]
    run = 0
    last_dir = None
    max_run = 0
    for (_, bar), a_val in zip(window.iterrows(), atrs):
        if pd.isna(a_val) or a_val <= 0:
            run, last_dir = 0, None
            continue
        disp = is_displacement_bar(bar, a_val, atr_mult=1.2, body_pct=0.55)
        direction = "up" if bar["close"] > bar["open"] else ("dn" if bar["close"] < bar["open"] else None)
        if disp and direction is not None:
            run = run + 1 if direction == last_dir else 1
            last_dir = direction
        else:
            run, last_dir = 0, None
        max_run = max(max_run, run)
    return max_run


def classify_volatility_regime(m10: pd.DataFrame, prev_regime: str) -> Dict[str, Any]:
    """Section B — Volatility-Regime Classifier v2. Separates a genuinely
    EXPLOSIVE, still-accelerating move from ordinary "trending" — the root
    cause of the Round-2 loss (a reversal with 3 soft confirmations that faded
    a move where ADX(M10) was still climbing, 38.6->43.9, and ATR(M10) was
    still expanding). EXPLOSIVE is a second-order flag ON TOP of the existing
    5-way regime, not a replacement for it. Computed once per structure
    refresh AND cheaply re-checked at signal time (both calls hit this same
    function — cheap because it only touches already-materialized atr/adx/bb
    series, no bar re-fetch)."""
    base_regime = classify_regime_stable(m10, prev_regime)

    ad = adx(m10, CFG.ADX_LEN)
    a = atr(m10, CFG.ATR_LEN)
    adx_now = float(ad.iloc[-1]) if pd.notna(ad.iloc[-1]) else 0.0

    slope_lb = CFG.EXPLOSIVE_ADX_SLOPE_BARS
    adx_prev = float(ad.iloc[-slope_lb - 1]) if len(ad) > slope_lb and pd.notna(ad.iloc[-slope_lb - 1]) else adx_now
    adx_slope = adx_now - adx_prev

    atr_now = float(a.iloc[-1]) if pd.notna(a.iloc[-1]) else 0.0
    atr_lb = CFG.EXPLOSIVE_ATR_LOOKBACK_BARS
    atr_ref = float(a.iloc[-atr_lb - 1]) if len(a) > atr_lb and pd.notna(a.iloc[-atr_lb - 1]) else atr_now
    atr_accel = (atr_now / atr_ref) if atr_ref > 0 else 1.0

    consec_disp = _count_consecutive_displacement(m10, lookback=CFG.EXPLOSIVE_DISP_LOOKBACK_BARS)

    tick_velocity_flag = False
    if "tick_volume" in m10.columns and len(m10) > 30:
        recent_vol = m10["tick_volume"].iloc[-5:].mean()
        base_vol = m10["tick_volume"].iloc[-30:-5].mean()
        if pd.notna(recent_vol) and pd.notna(base_vol) and base_vol > 0:
            tick_velocity_flag = recent_vol > CFG.EXPLOSIVE_TICKVEL_MULT * base_vol

    explosive = bool(
        base_regime == "trending" and
        adx_now >= CFG.EXPLOSIVE_ADX_MIN and
        adx_slope >= CFG.EXPLOSIVE_ADX_SLOPE_MIN and
        atr_accel >= CFG.EXPLOSIVE_ATR_ACCEL_MIN and
        (consec_disp >= CFG.EXPLOSIVE_CONSEC_DISP_MIN or tick_velocity_flag)
    )

    return {
        "regime": base_regime, "explosive": explosive,
        "adx_now": adx_now, "adx_slope": adx_slope,
        "atr_accel": atr_accel, "consec_disp": consec_disp,
        "tick_velocity_flag": tick_velocity_flag,
    }


def current_session(now: datetime) -> str:
    h = now.hour
    for name, (a, b) in CFG.SESSIONS.items():
        if a <= h < b:
            return name
    return "off"


def in_no_trade_window(now: datetime) -> bool:
    for a, b in CFG.NO_TRADE_WINDOWS:
        ah, am = map(int, a.split(":"))
        bh, bm = map(int, b.split(":"))
        t0 = now.replace(hour=ah, minute=am, second=0, microsecond=0)
        t1 = now.replace(hour=bh, minute=bm, second=0, microsecond=0)
        if t0 <= now <= t1:
            return True
    return False


def impulse_extension(side: str, m1: pd.DataFrame, sw_m1: List[Swing], atr_val: float) -> Dict[str, Any]:
    """Section C1 — replaces the old trigger-bar-relative "earliness"/anti-late
    reference (which reset every single bar, so a fast multi-bar impulse could
    look "early" on every bar of a move that was, in aggregate, very extended
    from where it actually began). Walks back to the most recent OPPOSING
    swing high/low that marks where the CURRENT directional run began — using
    the existing find_swings() output — and measures total displacement from
    THAT true origin, in ATR multiples. This single number now feeds BOTH the
    anti-late reject gate and the EXPLOSIVE-regime severity check."""
    if not sw_m1 or atr_val is None or atr_val <= 0 or len(m1) < 5:
        return {"origin_price": None, "origin_time": None, "extension_atr": 0.0}

    current_price = m1["close"].iloc[-2]
    lookback_closes = m1["close"].iloc[-31:-1]
    rising = bool(lookback_closes.iloc[-1] > lookback_closes.iloc[0]) if len(lookback_closes) > 1 else True
    # if price has been rising, the current impulse (up-run) began at the most
    # recent swing LOW; if falling, it began at the most recent swing HIGH.
    kind_wanted = "L" if rising else "H"
    candidates = [s for s in sw_m1 if s.kind == kind_wanted]
    if not candidates:
        return {"origin_price": None, "origin_time": None, "extension_atr": 0.0}

    origin = candidates[-1]
    extension_atr = abs(current_price - origin.price) / atr_val
    return {"origin_price": float(origin.price), "origin_time": origin.time, "extension_atr": float(extension_atr)}


def _check_momentum_decay(m1: pd.DataFrame, i: int, bars: int = 2) -> bool:
    """Section B (explosive-regime gate) — genuine proof the thrust behind an
    explosive move has actually stopped, as opposed to overextension/RSI
    divergence which only measure distance-from-mean and look identical
    whether a move is exhausted or still accelerating. Requires `bars`
    consecutive CLOSED bars (ending at the trigger bar i) where BOTH range
    and |ROC5| are shrinking versus the immediately prior bar — actual proof
    of deceleration, not just "far from the mean.\""""
    if i - bars < 0:
        return False
    for k in range(i - bars + 1, i + 1):
        if k - 1 < 0:
            return False
        rng_now = m1["high"].iloc[k] - m1["low"].iloc[k]
        rng_prev = m1["high"].iloc[k - 1] - m1["low"].iloc[k - 1]
        roc_now = abs(m1["roc5"].iloc[k]) if pd.notna(m1["roc5"].iloc[k]) else 0.0
        roc_prev = abs(m1["roc5"].iloc[k - 1]) if pd.notna(m1["roc5"].iloc[k - 1]) else 0.0
        shrinking = (rng_now < rng_prev * 0.95) and (roc_now <= roc_prev * 1.05)
        if not shrinking:
            return False
    return True


def compute_pullback_level(side: str, m1: pd.DataFrame, atr_m1: float, cache: Dict[str, Any]) -> float:
    """Section C2 — the small pullback/retest level for anti-chase entries: a
    fraction of ATR(M1) back toward the impulse origin, refined toward the
    nearest recent micro-FVG/OB if one sits closer to current price (i.e. a
    shallower, more realistic pullback) than the plain ATR fraction."""
    price = m1["close"].iloc[-2]
    if atr_m1 is None or atr_m1 <= 0:
        return price
    atr_fallback = price - atr_m1 * CFG.ANTI_CHASE_PULLBACK_ATR_FRAC if side == "buy" \
        else price + atr_m1 * CFG.ANTI_CHASE_PULLBACK_ATR_FRAC

    candidates = []
    for f in (cache.get("fvg_m1", []) or [])[-CFG.ANTI_CHASE_ZONE_LOOKBACK:]:
        mid = (f["top"] + f["bot"]) / 2.0
        if side == "buy" and mid < price:
            candidates.append(mid)
        if side == "sell" and mid > price:
            candidates.append(mid)
    for o in (cache.get("ob_m1", []) or [])[-CFG.ANTI_CHASE_ZONE_LOOKBACK:]:
        mid = (o["top"] + o["bot"]) / 2.0
        if side == "buy" and mid < price:
            candidates.append(mid)
        if side == "sell" and mid > price:
            candidates.append(mid)

    if not candidates:
        return v7_snap_pullback(side, atr_fallback, float(price), float(atr_m1), cache)
    # prefer whichever is SHALLOWER (closer to current price) between the
    # zone-based level and the plain ATR fallback — a small pullback, not a
    # deep one.
    best_zone = max(candidates) if side == "buy" else min(candidates)
    lvl = max(best_zone, atr_fallback) if side == "buy" else min(best_zone, atr_fallback)
    return v7_snap_pullback(side, float(lvl), float(price), float(atr_m1), cache)   # V7: volume-backed, never deeper


def linear_regression_channel(closes: pd.Series) -> Dict[str, float]:
    """Signal Vettor (Section D.2) — fit a simple linear regression to the
    last N closed M1 candles. Returns the slope (price units per bar), the
    fitted centerline value at the most recent bar, and the residual std
    (a channel half-width proxy)."""
    y = closes.values.astype(float)
    n = len(y)
    if n < 5:
        last = float(y[-1]) if n else 0.0
        return {"slope": 0.0, "center_last": last, "resid_std": 0.0}
    x = np.arange(n)
    slope, intercept = np.polyfit(x, y, 1)
    fitted = slope * x + intercept
    resid_std = float(np.std(y - fitted))
    return {"slope": float(slope), "center_last": float(fitted[-1]), "resid_std": resid_std}


def bootstrap_path_projection(closes: pd.Series, horizon: int, n_samples: int, seed: int = 7) -> Dict[str, float]:
    """Signal Vettor (Section D.3) — bootstrap-resample the last bar-to-bar
    returns to estimate a distribution of likely prices `horizon` bars ahead.
    Cheap, dependency-free (numpy only), reuses the same closes window as the
    regression channel above."""
    last = float(closes.iloc[-1])
    rets = closes.pct_change().dropna().values
    if len(rets) < 5:
        return {"median": last, "p25": last, "p75": last, "last": last}
    rng = np.random.default_rng(seed)
    draws = rng.choice(rets, size=(n_samples, horizon), replace=True)
    sims = last * np.prod(1.0 + draws, axis=1)
    return {"median": float(np.median(sims)), "p25": float(np.percentile(sims, 25)),
            "p75": float(np.percentile(sims, 75)), "last": last}


def footprint_absorption_score(m1: pd.DataFrame, side: str, lookback: int = 10) -> float:
    """Signal Vettor (Section D.6) — footprint-style absorption approximation
    from already-computed bar delta (no raw tick re-fetch needed): finds the
    bar that made the recent extreme in the direction being tested (lowest
    low for a BUY fade, highest high for a SELL fade) and checks whether
    delta on THAT bar fought the extreme (absorption: aggressive selling into
    a new low got bought up, or aggressive buying into a new high got sold
    into) or confirmed it (one-sided aggression, no absorption). Returns a
    value in [-1, +1]: positive = absorption detected (supports fading it),
    negative = clean one-sided aggression (argues against fading it)."""
    if len(m1) < lookback + 2 or "delta" not in m1.columns:
        return 0.0
    window = m1.iloc[-(lookback + 1):-1]
    if window.empty:
        return 0.0
    idx = window["low"].idxmin() if side == "buy" else window["high"].idxmax()
    extreme_delta = m1["delta"].loc[idx]
    if pd.isna(extreme_delta):
        return 0.0
    avg_delta = m1["delta"].iloc[-50:-1].abs().mean() if len(m1) > 50 else 50.0
    if pd.isna(avg_delta) or avg_delta == 0:
        avg_delta = 50.0
    normalized = extreme_delta / avg_delta
    # BUY fade: a new LOW made on POSITIVE delta (buyers absorbed the selling) = absorption
    # SELL fade: a new HIGH made on NEGATIVE delta (sellers absorbed the buying) = absorption
    return float(np.tanh(normalized)) if side == "buy" else float(np.tanh(-normalized))


def _recent_zone_breach(side: str, m1: pd.DataFrame, cache: Dict[str, Any], lookback: int) -> Optional[str]:
    """V3.6e — zone-breach awareness. Has price CLOSED beyond (through) a
    supply/demand zone or a fresh EQH/EQL AGAINST the trade direction in the
    last `lookback` closed bars? Previously the bot only measured headroom to
    the NEXT obstacle ahead of the trade; it had no way to see that a level
    behind it had already failed — a broken level often continues rather
    than holds, which is exactly the "gullible" pattern reported live."""
    if len(m1) < lookback + 1:
        return None
    window = m1.iloc[-(lookback + 1):-1]
    if window.empty:
        return None
    closes = window["close"]

    for z in cache.get("sd_m10", []) or []:
        if side == "buy" and z["type"] == "demand" and (closes < z["bot"]).any():
            return f"closed below demand@{z['bot']:.2f}"
        if side == "sell" and z["type"] == "supply" and (closes > z["top"]).any():
            return f"closed above supply@{z['top']:.2f}"

    liq = cache.get("liq_m10", {}) or {}
    if side == "buy":
        for lvl in liq.get("eql", []):
            if (closes < lvl).any():
                return f"closed below EQL@{lvl:.2f}"
    else:
        for lvl in liq.get("eqh", []):
            if (closes > lvl).any():
                return f"closed above EQH@{lvl:.2f}"
    return None


def zone_proximity_score(side: str, price: float, m10: pd.DataFrame, cache: Dict[str, Any]) -> Tuple[float, str]:
    """Signal Vettor (Section D.7) — condenses proximity to supply/demand,
    S/R swings, EQH/EQL liquidity, prior-day H/L, and EMA200 (all already
    aggregated by compute_headroom) plus a VWAP/EMA200 readout into one
    side-aware support value and a short human-readable summary for logging.
    V3.6e adds recent zone-BREACH awareness (see _recent_zone_breach) —
    previously this factor only looked forward (headroom), never backward at
    whether a level had already failed against the trade."""
    atr_m10 = float(m10["atr"].iloc[-1]) if pd.notna(m10["atr"].iloc[-1]) else 0.0
    if atr_m10 <= 0:
        return 0.0, "atr unavailable"

    hr = compute_headroom(side, price, cache["m1"], m10, cache["sd_m10"], cache["liq_m10"], cache["sw_m10"])
    score = headroom_score(hr)
    bits = [f"headroom={hr['source']}@{hr['atr_ratio']:.2f}xATR"]

    if obstacle_recently_rejected(side, hr.get("obstacle_price"), m10, atr_m10,
                                  CFG.OBSTACLE_RETEST_LOOKBACK_BARS, CFG.OBSTACLE_RETEST_TOL_ATR_FRAC,
                                  CFG.OBSTACLE_RETEST_MIN_REJECT_ATR_FRAC):
        score -= CFG.OBSTACLE_RETEST_PENALTY
        bits.append("OBSTACLE ALREADY REJECTED PRICE EARLIER THIS SESSION")

    breach = _recent_zone_breach(side, cache["m1"], cache, CFG.ZONE_BREACH_LOOKBACK_BARS)
    if breach:
        score -= CFG.ZONE_BREACH_PENALTY
        bits.append(f"ZONE BREACH AGAINST TRADE ({breach})")

    if "vwap" in m10.columns and pd.notna(m10["vwap"].iloc[-1]):
        dist_vwap = (price - m10["vwap"].iloc[-1]) / atr_m10
        bits.append(f"vwap_dist={dist_vwap:+.2f}xATR")
    if "ema200" in m10.columns and pd.notna(m10["ema200"].iloc[-1]):
        dist_e200 = (price - m10["ema200"].iloc[-1]) / atr_m10
        bits.append(f"ema200_dist={dist_e200:+.2f}xATR")

    return max(-1.0, min(1.0, score)), "; ".join(bits)


@dataclass
class Signal:
    side: str
    kind: str
    score: float
    subs:  Dict[str, float]
    origin_price: float
    origin_time:  pd.Timestamp
    trigger_bar_idx: int
    exhaustion_target: float
    reason: str
    sl_usd: float = CFG.SL_BASE_USD    # Section A2: volatility-adjusted stop carried on the signal
    n_confirmations: int = 0           # Section A4/E: confluence count backing a reversal (telemetry)
    vettor_note: str = ""              # Section D/E: filled in by the Signal Vettor before firing
    regime_at_signal: str = ""         # Section E: regime tag at the moment this signal formed
    explosive_flag: bool = False       # Section B/E: was the regime-level EXPLOSIVE flag set at signal time
    impulse_extension_atr: float = 0.0 # Section C1/E: true impulse-origin extension, in ATR multiples
    local_explosive: bool = False      # Section C1: this specific signal's own extension forces explosive treatment
    # --- V4.0 risk fields. sl_dist is the authoritative stop; sl_usd is now
    # --- derived telemetry rather than the thing that drives sizing. ---
    sl_dist: float = 0.0               # V4.0h: structural stop distance, in PRICE units (= 1R)
    sl_anchor_note: str = ""           # V4.0h: which swing anchored it (auditable in the log)
    lot: float = CFG.LOT               # V4.0i: size derived so a full stop costs exactly 1R
    planned_rr: float = 0.0            # V4.0j: R multiple of the accepted target
    entry_ref: float = 0.0             # price the plan was built from
    # --- V5.0 fields ---
    trig_kind: str = ""                # displacement | momentum-BOS | coiled-spring | sweep
    trig_rng_atr: float = 0.0          # trigger bar range / ATR(M1)
    trig_body_pct: float = 0.0         # trigger bar body / range (0..1)
    adx_m10: float = 0.0
    stop_price: float = 0.0            # structural stop PRICE (fixed at arm time)
    ctx: Dict[str, Any] = field(default_factory=dict)   # M1/M3/M10/HTF biases, confluence flags, v5 verdict


WEIGHTS = {
    "structure":  0.16,
    "liquidity":  0.14,
    "zone":       0.11,
    "orderflow":  0.11,
    "price_action": 0.09,
    "ema_vwap":   0.07,
    "rsi":        0.07,
    "regime":     0.04,
    "projection": 0.04,
    "headroom":   0.10,
    "momentum":   0.05,
    "earliness":  0.02,
    "ma_confluence": 0.05,
    "volatility": 0.08,
}


def adaptive_threshold_enhanced(base: float, regime: str, session: str,
                                 momentum_score: float, structure_strength: float) -> float:
    rm = CFG.REGIME_THRESH_MULT.get(regime, 1.0)
    sm = CFG.SESSION_PROFILE.get(session, {"mult": 1.0})["mult"]
    t = base * rm * sm
    if momentum_score > 0.55 and structure_strength > 0.6:
        t *= 0.90
    return t


def score_signal(subs: Dict[str, float]) -> float:
    num = sum(subs.get(k, 0.0) * w for k, w in WEIGHTS.items())
    den = sum(w for k, w in WEIGHTS.items() if k in subs)
    return num / den if den else 0.0


def side_align(value: float, side: str) -> float:
    """Positive means the sub-score supports `side`."""
    return float(value) if side == "buy" else -float(value)


def score_signal_aligned(subs: Dict[str, float], side: str) -> float:
    """Weighted mean of side-aligned subs. Fighting factors REDUCE the score
    instead of inflating it via abs() — the V3.2 leak."""
    num = den = 0.0
    for k, w in WEIGHTS.items():
        if k not in subs:
            continue
        num += side_align(subs[k], side) * w
        den += w
    return num / den if den else 0.0


def check_htf_poi_tap(side: str, m1: pd.DataFrame, cache: Dict, atr_m10: float) -> bool:
    recent_m1 = m1.iloc[-15:-1]
    tolerance = atr_m10 * 0.5

    for z in cache.get("sd_m10", []):
        if side == "buy" and z["type"] == "demand":
            if any((recent_m1["low"] <= z["top"] + tolerance) & (recent_m1["high"] >= z["bot"] - tolerance)):
                return True
        if side == "sell" and z["type"] == "supply":
            if any((recent_m1["low"] <= z["top"] + tolerance) & (recent_m1["high"] >= z["bot"] - tolerance)):
                return True

    for ob in cache.get("ob_m10", []):
        if side == "buy" and ob["type"] == "bull":
            if any((recent_m1["low"] <= ob["top"] + tolerance) & (recent_m1["high"] >= ob["bot"] - tolerance)):
                return True
        if side == "sell" and ob["type"] == "bear":
            if any((recent_m1["low"] <= ob["top"] + tolerance) & (recent_m1["high"] >= ob["bot"] - tolerance)):
                return True

    for fvg in cache.get("fvg_m10", []):
        if side == "buy" and fvg["type"] == "bull":
            if any((recent_m1["low"] <= fvg["top"] + tolerance) & (recent_m1["high"] >= fvg["bot"] - tolerance)):
                return True
        if side == "sell" and fvg["type"] == "bear":
            if any((recent_m1["low"] <= fvg["top"] + tolerance) & (recent_m1["high"] >= fvg["bot"] - tolerance)):
                return True

    return False


class Analyzer:
    def __init__(self, mt5c: MT5Client):
        self.mt5c = mt5c
        self.structure_cache: Dict[str, Any] = {}
        self.last_refresh: Optional[datetime] = None
        self.prev_regime = "mixed"
        self._last_eval: Dict[str, Dict[str, Any]] = {}   # V4.0 Priority 8: debounce state per kind
        # V4.3 — persistent-HTF-bias tracking (see CFG.REVERSAL_MIN_CONFLUENCE_
        # PERSISTENT_BIAS for why). Survives across refresh_structure() calls
        # because the cache dict itself is rebuilt fresh every refresh.
        self.htf_bias_streak_dir: Optional[str] = None
        self.htf_bias_streak_count: int = 0

    def refresh_structure(self):
        banner("STRUCTURE REFRESH", C.YELLOW)
        m1 = self.mt5c.get_bars(CFG.TF_ENTRY,  CFG.BARS_M1)
        m10 = self.mt5c.get_bars(CFG.TF_STRUCT, CFG.BARS_M10)
        htf = {tf: self.mt5c.get_bars(tf, CFG.BARS_HTF) for tf in CFG.TF_BIAS}
        ticks = self.mt5c.get_ticks(CFG.V6_TICK_SECONDS)

        if m1 is None or m10 is None:
            log("Structure refresh aborted: missing bars", C.RED, "ERROR")
            return

        log(f"Fetched  M1={len(m1)}  M10={len(m10)}  ticks={0 if ticks is None else len(ticks)}",
            C.WHITE, "DEBUG")

        m1["atr"]  = atr(m1, CFG.ATR_LEN)
        m10["atr"]  = atr(m10, CFG.ATR_LEN)
        for n in CFG.EMAS:
            m1[f"ema{n}"] = ema(m1["close"], n)
            m10[f"ema{n}"] = ema(m10["close"], n)

        m1["ma85"] = m1["close"].rolling(window=CFG.MA_85).mean()
        m1["ma160"] = m1["close"].rolling(window=CFG.MA_160).mean()
        m10["ma85"] = m10["close"].rolling(window=CFG.MA_85).mean()
        m10["ma160"] = m10["close"].rolling(window=CFG.MA_160).mean()

        m1["rsi"]  = rsi(m1["close"], CFG.RSI_LEN)
        m10["rsi"]  = rsi(m10["close"], CFG.RSI_LEN)
        m10["adx"]  = adx(m10, CFG.ADX_LEN)
        m10["vwap"] = session_vwap(m10)
        m1["vwap"] = session_vwap(m1)
        bb_ma, bb_up, bb_dn, bb_bw = bollinger(m10["close"], CFG.BB_LEN, CFG.BB_STD)
        m10["bb_bw"] = bb_bw
        m1["roc5"] = roc(m1["close"], 5)
        m10["roc5"] = roc(m10["close"], 5)
        m1["slope21"] = slope(m1["close"], 21)

        m1["delta"] = bar_delta_from_ticks(ticks, m1)
        m1["cvd"]   = m1["delta"].cumsum()
        m1["cvd_roc"] = roc(m1["cvd"].replace(0, np.nan).ffill().fillna(1.0), 5)

        m3 = resample_ohlc(m1, 3)
        if m3 is not None and not m3.empty:
            m3["atr"] = atr(m3, CFG.ATR_LEN)
            for n in CFG.EMAS:
                m3[f"ema{n}"] = ema(m3["close"], n)
            m3["rsi"] = rsi(m3["close"], CFG.RSI_LEN)
            sw_m3 = find_swings(m3, CFG.FRACTAL_LEFT, CFG.FRACTAL_RIGHT)
            st_m3 = structure_state(sw_m3)
        else:
            sw_m3, st_m3 = [], {"bias": "neutral"}

        sw_m1 = find_swings(m1, CFG.FRACTAL_LEFT, CFG.FRACTAL_RIGHT)
        sw_m10 = find_swings(m10, CFG.FRACTAL_LEFT, CFG.FRACTAL_RIGHT)
        st_m1 = structure_state(sw_m1)
        st_m10 = structure_state(sw_m10)

        htf_bias = {}
        for tf, d in htf.items():
            if d is None: continue
            sw = find_swings(d, 2, 2)
            htf_bias[tf] = structure_state(sw)["bias"]
            d["ema50"] = ema(d["close"], 50)
            d["ema200"] = ema(d["close"], 200)
            d["adx"] = adx(d, CFG.ADX_LEN)
            debug(f"HTF {tf} Bias: {htf_bias[tf]} | Close vs EMA200: {'Above' if d['close'].iloc[-1] > d['ema200'].iloc[-1] else 'Below'}", C.CYAN)

        # V4.3 — root cause: FADING A PERSISTENT HTF BIAS THAT NEVER SHOWED UP
        # AS "STRONG" ON ADX. The 24-Sep 10:54 REVERSAL BUY is the textbook
        # case: HTF bias on BOTH the 15m and higher timeframe had been
        # bearish for at least 30 straight minutes (STRUCT lines at 10:26,
        # 10:36, 10:46 all show HTF={15: 'bearish', 16385: 'bearish'}), yet
        # ADX(M10) was only ~12 ("range" regime) — well under the ADX hard-
        # block (28) that V4.2's strong-trend gate uses. A reversal BUY fired
        # on the bare-minimum 2/6 confluence, a "trap" that was 2-of-3 on its
        # own weakest possible pass, and a 0.53R target. It was run over by
        # the SAME bearish grind within two bars for a full loss. This is
        # what "taken out by a fake sweep before price proceeded in its
        # original direction" looks like in the log: the sweep/trap read a
        # reversal into a move that was never actually exhausted — it just
        # hadn't been volatile enough to register as a "strong trend" by ADX.
        # ADX measures TREND STRENGTH (how fast); this measures TREND
        # PERSISTENCE (how long, regardless of speed) — a slow, grinding
        # trend can out-persist a fast one and is just as dangerous to fade.
        unanimous_dir = None
        vals = list(htf_bias.values())
        if vals and all(v == vals[0] for v in vals) and vals[0] in ("bullish", "bearish"):
            unanimous_dir = vals[0]
        if unanimous_dir is not None and unanimous_dir == self.htf_bias_streak_dir:
            self.htf_bias_streak_count += 1
        else:
            self.htf_bias_streak_dir = unanimous_dir
            self.htf_bias_streak_count = 1 if unanimous_dir is not None else 0
        htf_bias_streak_minutes = self.htf_bias_streak_count * CFG.STRUCTURE_REFRESH_MIN
        if self.htf_bias_streak_count >= CFG.HTF_BIAS_PERSISTENCE_REFRESHES:
            debug(f"HTF bias PERSISTENCE: unanimous '{self.htf_bias_streak_dir}' for "
                  f"{self.htf_bias_streak_count} refreshes (~{htf_bias_streak_minutes}min) — "
                  f"a reversal fading this now needs the strong-trend confluence bar "
                  f"regardless of ADX.", C.YELLOW)

        tol = CFG.EQ_LEVEL_TOL_ATR * (m10["atr"].iloc[-1] if pd.notna(m10["atr"].iloc[-1]) else 1.0)
        liq_m10 = equal_levels(sw_m10, tol)
        liq_m1 = equal_levels(sw_m1, tol * 0.5)

        fvg_m1 = find_fvgs(m1)
        fvg_m10 = find_fvgs(m10)
        ob_m1  = find_order_blocks(m1, m1["atr"])
        ob_m10  = find_order_blocks(m10, m10["atr"])
        sd_m10  = supply_demand_zones(m10, m10["atr"])

        vr = classify_volatility_regime(m10, self.prev_regime)
        regime = vr["regime"]
        self.prev_regime = regime

        self.structure_cache = {
            "m1": m1, "m3": m3, "m10": m10, "htf": htf,
            "sw_m1": sw_m1, "sw_m3": sw_m3, "sw_m10": sw_m10,
            "st_m1": st_m1, "st_m3": st_m3, "st_m10": st_m10,
            "htf_bias": htf_bias,
            "htf_bias_streak_dir": self.htf_bias_streak_dir,
            "htf_bias_streak_count": self.htf_bias_streak_count,
            "liq_m1": liq_m1, "liq_m10": liq_m10,
            "fvg_m1": fvg_m1, "fvg_m10": fvg_m10,
            "ob_m1":  ob_m1,  "ob_m10":  ob_m10,
            "sd_m10":  sd_m10,
            "regime": regime,
            "explosive": vr["explosive"],
            "vol_regime_detail": vr,
        }
        self.last_refresh = datetime.now()
        try:
            vf_attach(self.structure_cache, ticks)   # V6.0: volume columns + profile for every bar
        except Exception as e:
            log(f"V6 volume attach failed at refresh: {e}", C.YELLOW, "WARN")

        log(f"M1 bias={st_m1['bias']}   M3 bias={st_m3['bias']}   M10 bias={st_m10['bias']}   HTF={htf_bias}",
            C.YELLOW, "STRUCT")
        log(f"Regime={regime}   EXPLOSIVE={vr['explosive']}   Session={current_session(datetime.now())}   "
            f"ATR(M10)={m10['atr'].iloc[-1]:.3f}   ADX(M10)={m10['adx'].iloc[-1]:.1f} (slope={vr['adx_slope']:+.1f}/"
            f"{CFG.EXPLOSIVE_ADX_SLOPE_BARS}bars)   ATR_accel={vr['atr_accel']:.2f}x   "
            f"consec_disp={vr['consec_disp']}", C.CYAN, "REGIME")
        log(f"Liquidity M10 EQH={len(liq_m10['eqh'])} EQL={len(liq_m10['eql'])}  "
            f"FVG(M1/M10)={len(fvg_m1)}/{len(fvg_m10)}  OB(M1/M10)={len(ob_m1)}/{len(ob_m10)}  "
            f"S/D(M10)={len(sd_m10)}", C.WHITE, "DEBUG")

    # ------------------------------------------------------------------
    # V6.0 helpers
    # ------------------------------------------------------------------
    def vf_region(self, side: str, m1: pd.DataFrame, cache: Dict[str, Any], a1: float,
                  anchor: Optional[float] = None) -> Tuple[float, float]:
        """The REGION an entry will be made in: current price, the pullback level
        the entry is waiting for, and (if any) the swept/anchor level — padded and
        clamped to +/-2.5 ATR(M1) around price. Volume is judged inside this band."""
        px = float(m1["close"].iloc[-2])
        pts = [px]
        try:
            pb = compute_pullback_level(side, m1, a1, cache)
            if pb:
                pts.append(float(pb))
        except Exception:
            pass
        if anchor:
            pts.append(float(anchor))
        lo = min(pts) - 0.2 * a1
        hi = max(pts) + 0.2 * a1
        return max(lo, px - 2.5 * a1), min(hi, px + 2.5 * a1)

    def _try_volume_zone(self, m1, m10, st_m1, st_m10, htf_bias, regime, cache):
        """V6.0 third engine — VOLUME REACTION AT AN IMPORTANT ZONE.
        Price taps a zone (swing, EQH/EQL, OB, FVG, S/D, VWAP, POC) within the last
        3 bars, a reaction bar closes away from it in the zone's direction, and the
        zone's OWN net volume is dominated by that side. This is how the bot uses
        every good setup the structure engines do not label as 'sweep' or 'BOS'."""
        if not (CFG.V6_ENABLED and CFG.V6_ZONE_ENGINE) or "vbuy" not in m1.columns or len(m1) < 90:
            return None
        i = len(m1) - 2
        bar = m1.iloc[i]
        a1 = m1["atr"].iloc[i]
        if pd.isna(a1) or a1 <= 0:
            return None
        a1 = float(a1)
        o_, h_, l_, c_ = (float(bar[k]) for k in ("open", "high", "low", "close"))
        rng = h_ - l_
        if rng <= 0 or abs(c_ - o_) < CFG.V6_ZONE_MIN_BODY * rng:
            return None
        side = "buy" if c_ > o_ else "sell"
        s = 1 if side == "buy" else -1
        rep_ = vf_zone_report(cache, c_, a1)
        debug("[VOLZONE] " + vf_zone_report_text(rep_), C.CYAN)
        tol = CFG.V6_ZONE_TOUCH_ATR * a1
        ext = float(m1["low"].iloc[i - 2:i + 1].min()) if s > 0 else float(m1["high"].iloc[i - 2:i + 1].max())
        want_role = "support" if s > 0 else "resistance"
        want_dom = "BUY" if s > 0 else "SELL"
        cands = []
        for z in rep_:
            if z["role"] != want_role or z["dominant"] != want_dom:
                continue
            mid = (z["lo"] + z["hi"]) / 2.0
            touched = (ext <= z["hi"] + tol) if s > 0 else (ext >= z["lo"] - tol)
            reacted = (c_ >= mid) if s > 0 else (c_ <= mid)
            if touched and reacted:
                cands.append(z)
        if not cands:
            return None
        z = max(cands, key=lambda q: (q["share"] if s > 0 else 1.0 - q["share"]) * min(q["activity"], 3.0))
        lo_r = min(z["lo"], ext, c_)
        hi_r = max(z["hi"], ext, c_)
        if hi_r - lo_r > 3.0 * a1:
            lo_r, hi_r = c_ - 1.5 * a1, c_ + 1.5 * a1
        vfr = vf_evaluate(side, "reversal", m1, cache.get("vf_cls"), lo_r, hi_r, a1)
        if (not vfr["ok"]) or vfr.get("tie_break"):    # V7: volume-IS-the-setup engines run only on a MEASURED (predictive) flow read
            debug(f"vol-zone {side} @ {z['name']}: volume not confirmed — {'; '.join(vfr['reasons'][:2])}", C.GREY)
            return None
        log(f"Volume reaction at {z['name']} -> {side.upper()}  {vf_summary(vfr, side)}", C.MAGENTA, "SIGNAL")

        htf_up = sum(1 for v in htf_bias.values() if v == "bullish")
        htf_dn = sum(1 for v in htf_bias.values() if v == "bearish")
        fading = (side == "buy" and htf_dn > htf_up) or (side == "sell" and htf_up > htf_dn)
        if fading and not vfr["strong"]:
            log(f"Reject: vol-zone {side} fades HTF majority {htf_bias} and volume is only 'ok', not strong "
                f"(score {vfr['score']:+.2f} < {CFG.V6_STRONG_SCORE})", C.YELLOW, "WARN")
            return None
        m3b = str((cache.get("st_m3") or {}).get("bias", "neutral"))
        m10b = str((st_m10 or {}).get("bias", "neutral"))
        against = lambda b: (b == "bearish" and s > 0) or (b == "bullish" and s < 0)
        if against(m3b) and against(m10b) and not vfr["strong"]:
            log(f"Reject: vol-zone {side} against both M3({m3b}) and M10({m10b}) structure without strong volume",
                C.YELLOW, "WARN")
            return None

        atr_m10 = float(m10["atr"].iloc[-1])
        spread_dist = self.mt5c.spread_points() * self.mt5c.point
        px_now = self.mt5c.current_price(side)
        raw = abs(c_ - ext) + a1 * CFG.STRUCT_SL_ATR_BUFFER + spread_dist
        floor_d = max(a1 * CFG.SL_MIN_ATR_M1_MULT, atr_m10 * CFG.V7_SL_MIN_ATR_M10) + spread_dist
        ceil_d = max(floor_d + 1e-9, atr_m10 * CFG.SL_MAX_ATR_M10_MULT + spread_dist)
        sl_dist = float(min(max(raw, floor_d), ceil_d))
        lot = position_size_for_risk(self.mt5c, risk_target_now(self.mt5c), sl_dist)
        sl_usd_dyn = price_distance_to_usd(self.mt5c, sl_dist, lot)

        hr = compute_headroom(side, px_now, m1, m10, cache["sd_m10"], cache["liq_m10"], cache["sw_m10"])
        plan = vf_pick_target(side, px_now, sl_dist, a1, list(hr.get("all") or []),
                              cache.get("vf_profile"), vfr["score"])
        if not plan["ok"]:
            log(f"Reject: vol-zone {side} target — {plan['why']}", C.YELLOW, "WARN")
            return None
        impulse = impulse_extension(side, m1, cache.get("sw_m1", []), atr_m10)
        if impulse["extension_atr"] > CFG.MAX_IMPULSE_EXTENSION_ATR:
            log(f"Reject: vol-zone anti-late (impulse extension {impulse['extension_atr']:.2f}xATR)", C.YELLOW, "WARN")
            return None
        debug(f"Target(V6 vol-zone): {plan['target']:.3f} planned={plan['rr']:.2f}R via {plan['why']}", C.CYAN)
        return Signal(side=side, kind="reversal", score=float(vfr["score"]), subs={},
                      origin_price=float(ext), origin_time=bar["time"], trigger_bar_idx=i,
                      exhaustion_target=float(plan["target"]),
                      reason=f"vol-zone:{z['name']}+{plan['rr']:.1f}R",
                      sl_dist=sl_dist, sl_anchor_note=f"zone-extreme@{ext:.3f}",
                      lot=lot, planned_rr=float(plan["rr"]), entry_ref=px_now, sl_usd=sl_usd_dyn,
                      n_confirmations=2, regime_at_signal=regime,
                      explosive_flag=bool(cache.get("explosive", False)),
                      impulse_extension_atr=float(impulse["extension_atr"]),
                      trig_kind="vol-zone", trig_rng_atr=float(rng / a1),
                      trig_body_pct=float(abs(c_ - o_) / rng),
                      adx_m10=float(m10["adx"].iloc[-1]) if pd.notna(m10["adx"].iloc[-1]) else 0.0,
                      ctx=dict(v5_capture_ctx(cache, st_m1, st_m10, htf_bias),
                               flags={"vol": True, "zone": z["name"]}, vf=vf_brief(vfr)))

    def _try_volume_surge(self, m1, m10, st_m1, st_m10, htf_bias, regime, cache):
        """V6.1 — VOLUME-FIRST ENGINE. No structure label required: if big net buyer/seller
        volume has just printed (vf_detect_surge) the bot arms an entry INSIDE that surge zone —
        a retest of the zone where the dominant side stepped in — with the stop beyond the
        zone's origin. The normal retest-confirm + fresh-volume re-check + volume-release
        machinery then decides the exact entry bar."""
        if not (CFG.V6_ENABLED and CFG.V6_SURGE_ENABLED):
            return None
        sg = cache.get("vf_surge_now")
        if not sg:
            return None
        i = len(m1) - 2
        if sg["t"] != m1["time"].iloc[i]:
            return None                               # surge must end on the bar that just closed
        key = (sg["side"], str(sg["t"]))
        last = getattr(self, "_last_surge", None)
        if last and (last[0] == sg["side"]) and (sg["t"] - last[1]).total_seconds() < 60 * CFG.V6_SURGE_REARM_BARS:
            return None
        a1 = float(m1["atr"].iloc[i])
        side = sg["side"]
        s = 1 if side == "buy" else -1
        lo, hi = sg["lo"], sg["hi"]
        rng_z = max(hi - lo, 0.5 * a1)
        c_ = float(m1["close"].iloc[i])
        # entry zone = retest of the surge zone: CFG.V6_SURGE_RETRACE back from its far extreme
        pull = (hi - CFG.V6_SURGE_RETRACE * rng_z) if s > 0 else (lo + CFG.V6_SURGE_RETRACE * rng_z)
        origin = lo if s > 0 else hi
        reg_lo, reg_hi = min(lo, c_), max(hi, c_)
        if reg_hi - reg_lo > 3.0 * a1:
            reg_lo, reg_hi = c_ - 1.5 * a1, c_ + 1.5 * a1
        vfr = vf_evaluate(side, "surge", m1, cache.get("vf_cls"), reg_lo, reg_hi, a1)
        log(f"Big-volume surge {side.upper()} -> candidate entry zone [{min(pull, c_):.2f}-{max(pull, c_):.2f}]  "
            f"{vf_summary(vfr, side)}", C.MAGENTA, "SIGNAL")
        if (not vfr["ok"]) or vfr.get("tie_break"):    # V7: volume-IS-the-setup engines run only on a MEASURED (predictive) flow read
            debug(f"vol-surge {side}: not confirmed — {'; '.join(vfr['reasons'][:2])}", C.GREY)
            return None
        htf_up = sum(1 for v in htf_bias.values() if v == "bullish")
        htf_dn = sum(1 for v in htf_bias.values() if v == "bearish")
        fading = (side == "buy" and htf_dn > htf_up) or (side == "sell" and htf_up > htf_dn)
        if fading and not vfr["strong"]:
            log(f"Reject: vol-surge {side} against HTF majority {htf_bias} and flow only 'ok' (score {vfr['score']:+.2f})",
                C.YELLOW, "WARN")
            return None
        atr_m10 = float(m10["atr"].iloc[-1])
        spread_dist = self.mt5c.spread_points() * self.mt5c.point
        px_now = self.mt5c.current_price(side)
        raw = abs(c_ - origin) + a1 * CFG.STRUCT_SL_ATR_BUFFER + spread_dist
        floor_d = max(a1 * CFG.SL_MIN_ATR_M1_MULT, atr_m10 * CFG.V7_SL_MIN_ATR_M10) + spread_dist
        ceil_d = max(floor_d + 1e-9, atr_m10 * CFG.SL_MAX_ATR_M10_MULT + spread_dist)
        sl_dist = float(min(max(raw, floor_d), ceil_d))
        lot = position_size_for_risk(self.mt5c, risk_target_now(self.mt5c), sl_dist)
        sl_usd_dyn = price_distance_to_usd(self.mt5c, sl_dist, lot)
        hr = compute_headroom(side, px_now, m1, m10, cache["sd_m10"], cache["liq_m10"], cache["sw_m10"])
        plan = vf_pick_target(side, px_now, sl_dist, a1, list(hr.get("all") or []), cache.get("vf_profile"),
                              max(vfr["score"], 0.0))
        if not plan["ok"]:
            log(f"Reject: vol-surge {side} target — {plan['why']}", C.YELLOW, "WARN")
            return None
        impulse = impulse_extension(side, m1, cache.get("sw_m1", []), atr_m10)
        late_cap = CFG.MAX_IMPULSE_EXTENSION_ATR * (1.6 if vfr["strong"] else 1.0)   # entry is a RETEST, not a chase
        if impulse["extension_atr"] > late_cap:
            log(f"Reject: vol-surge anti-late (impulse extension {impulse['extension_atr']:.2f}xATR)", C.YELLOW, "WARN")
            return None
        self._last_surge = (side, sg["t"])
        return Signal(side=side, kind="expansion", score=float(vfr["score"]), subs={},
                      origin_price=float(origin), origin_time=m1["time"].iloc[i], trigger_bar_idx=i,
                      exhaustion_target=float(plan["target"]),
                      reason=f"vol-surge:{sg['k']}bar z={sg['z']:.1f}+{plan['rr']:.1f}R",
                      sl_dist=sl_dist, sl_anchor_note=f"surge-origin@{origin:.3f}",
                      lot=lot, planned_rr=float(plan["rr"]), entry_ref=px_now, sl_usd=sl_usd_dyn,
                      n_confirmations=2, regime_at_signal=regime,
                      explosive_flag=bool(cache.get("explosive", False)),
                      impulse_extension_atr=float(impulse["extension_atr"]),
                      trig_kind="vol-surge", trig_rng_atr=float(sg["move_atr"]), trig_body_pct=float(sg["share"]),
                      adx_m10=float(m10["adx"].iloc[-1]) if pd.notna(m10["adx"].iloc[-1]) else 0.0,
                      ctx=dict(v5_capture_ctx(cache, st_m1, st_m10, htf_bias),
                               flags={"vol": True, "surge": True}, vf=vf_brief(vfr), pullback=float(pull)))

    def detect(self) -> Optional[Signal]:
        if not self.structure_cache:
            return None
        cache = self.structure_cache
        m1: pd.DataFrame = cache["m1"]
        m10: pd.DataFrame = cache["m10"]
        st_m1, st_m10 = cache["st_m1"], cache["st_m10"]
        htf_bias = cache["htf_bias"]

        # Section B: cheap re-check of the explosive flag at signal time using
        # whatever the main loop's per-bar _augment_tail() just refreshed on
        # m10 (atr/adx are already recomputed there) — no bar re-fetch here.
        vr = classify_volatility_regime(m10, self.prev_regime)
        regime = vr["regime"]
        cache["regime"] = regime
        cache["explosive"] = vr["explosive"]
        cache["vol_regime_detail"] = vr
        self.prev_regime = regime

        now = datetime.now()
        if in_no_trade_window(now):
            log("In no-trade window (rollover). Skipping.", C.YELLOW, "WARN")
            return None
        if regime == "news":
            log("Regime=news (volatility spike). Skipping.", C.YELLOW, "WARN")
            return None

        # V3.6f note (expansion side): a displacement bar's direction is
        # mechanically fixed by its own open/close — a bullish displacement
        # candle cannot become a bearish trigger, so there is no same-bar
        # "flip" possible for expansion the way there is for reversal (see
        # _try_reversal's internal flip, above). The correct analog here is
        # already this fallback: if expansion finds nothing usable on this
        # bar (rejected by any gate, including the V3.6d alt-trigger momentum
        # floor), the reversal engine — which has its OWN independent sweep/
        # POI-tap trigger detection and commonly reads the opposite direction
        # of a failed continuation attempt — gets a full, independent try on
        # the same bar before the bar is given up on.
        sig = self._try_expansion(m1, m10, st_m1, st_m10, htf_bias, regime, cache)
        if sig: return sig
        sig = self._try_reversal(m1, m10, st_m1, st_m10, htf_bias, regime, cache)
        if sig: return sig
        sig = self._try_volume_zone(m1, m10, st_m1, st_m10, htf_bias, regime, cache)
        if sig: return sig
        return self._try_volume_surge(m1, m10, st_m1, st_m10, htf_bias, regime, cache)

    def _quality_gate(self, kind: str, side: str, subs: Dict[str, float],
                      htf_bias: Dict, regime: str) -> Optional[str]:
        of_a = side_align(subs.get("orderflow", 0.0), side)
        st_a = side_align(subs.get("structure", 0.0), side)
        mo_a = side_align(subs.get("momentum", 0.0), side)
        if of_a < CFG.MIN_OF_ALIGN:
            return f"orderflow fights {side} (align={of_a:+.2f})"
        if kind == "expansion" and st_a < CFG.MIN_STRUCT_ALIGN_EXP:
            return f"expansion structure too weak/against (align={st_a:+.2f})"
        if of_a < 0.0 and mo_a < CFG.MIN_MOM_ALIGN_IF_OF_FIGHTS:
            return f"tape+momentum both fail (of={of_a:+.2f} mom={mo_a:+.2f})"
        htf_up = sum(1 for v in htf_bias.values() if v == "bullish")
        htf_dn = sum(1 for v in htf_bias.values() if v == "bearish")
        if kind == "expansion" and not CFG.ALLOW_COUNTER_TREND:
            if side == "buy" and htf_dn > htf_up:
                return f"expansion BUY vs HTF majority bearish {htf_bias}"
            if side == "sell" and htf_up > htf_dn:
                return f"expansion SELL vs HTF majority bullish {htf_bias}"
        if kind == "reversal" and regime == "trending" and CFG.TREND_REVERSAL_NEEDS_CONFIRM:
            # caller also checks stretch/div/CHoCH; this is a backstop on structure
            if st_a < 0.20:
                return f"trending-reversal needs structure (align={st_a:+.2f})"
        return None

    def _try_expansion(self, m1, m10, st_m1, st_m10, htf_bias, regime, cache):
        if len(m1) < 20: return None
        i = len(m1) - 2
        bar   = m1.iloc[i]
        a1    = m1["atr"].iloc[i]
        if pd.isna(a1) or a1 == 0: return None

        rng  = bar["high"] - bar["low"]
        body = abs(bar["close"] - bar["open"])

        disp_mult = CFG.DISPLACEMENT_ATR_MULT
        # V3.7a: "range" no longer gets the easier displacement bar — only
        # "squeeze" (genuine pre-breakout coiling) does. A plain range/chop
        # regime is inherently lower-probability for a breakout continuation;
        # lowering the bar there was backwards.
        if regime in CFG.EXPANSION_DISP_MULT_REDUCED_REGIMES:
            disp_mult *= 0.75
        elif regime == "trending":
            disp_mult *= 0.90

        is_bull_disp = (bar["close"] > bar["open"] and
                        rng >= disp_mult * a1 and
                        body >= CFG.DISPLACEMENT_BODY_PCT * rng)
        is_bear_disp = (bar["close"] < bar["open"] and
                        rng >= disp_mult * a1 and
                        body >= CFG.DISPLACEMENT_BODY_PCT * rng)

        alt_trigger = False
        coiled_trigger = False
        coiled_strength = 0.0
        if not (is_bull_disp or is_bear_disp):
            roc5 = m1["roc5"].iloc[i] if pd.notna(m1["roc5"].iloc[i]) else 0.0
            atr_pct = (a1 / m1["close"].iloc[i]) * 100
            if abs(roc5) > 1.0 * atr_pct:
                bos_probe = detect_bos_choch(m1, cache["sw_m1"], lookback_bars=4)
                if bos_probe:
                    if roc5 > 0 and "up" in bos_probe["type"]:
                        is_bull_disp = True; alt_trigger = True
                    elif roc5 < 0 and "dn" in bos_probe["type"]:
                        is_bear_disp = True; alt_trigger = True

        # V3.8 Advanced Intelligence — third trigger path: a genuine
        # coiled-spring breakout, tried only after both the primary
        # displacement bar AND the momentum-BOS alt-trigger have failed to
        # find anything. This is what lets the bot catch a real move on the
        # FIRST break out of a sustained squeeze, a bar or two earlier than
        # waiting for a full-size displacement candle would allow.
        if not (is_bull_disp or is_bear_disp):
            cs = detect_coiled_spring_breakout(m1, i, m1["atr"],
                                               CFG.COILED_SPRING_COMPRESSION_BARS,
                                               CFG.COILED_SPRING_COMPRESSION_ATR_MULT,
                                               CFG.COILED_SPRING_MIN_RANGE_ATR_MULT,
                                               CFG.COILED_SPRING_MIN_BODY_PCT)
            if cs["is_coiled_spring"]:
                if cs["direction"] == "buy":
                    is_bull_disp = True; coiled_trigger = True
                else:
                    is_bear_disp = True; coiled_trigger = True
                coiled_strength = cs["compression_strength"]

        if not (is_bull_disp or is_bear_disp):
            return None

        side = "buy" if is_bull_disp else "sell"

        atr_m10 = m10["atr"].iloc[-1]
        adx_m10 = m10["adx"].iloc[-1] if pd.notna(m10["adx"].iloc[-1]) else 0

        bos = detect_bos_choch(m1, cache["sw_m1"], lookback_bars=4)
        is_poi_tap = check_htf_poi_tap(side, m1, cache, atr_m10)
        is_strong_trend = (adx_m10 > 22 and st_m10["bias"] == ("bullish" if side == "buy" else "bearish"))

        if not is_poi_tap and not is_strong_trend and not bos:
            # V3.2: still allow clean displacement in mixed/squeeze
            if regime not in ("squeeze", "mixed", "trending"):
                return None

        bb_bw_series = m10["bb_bw"].dropna()
        was_consolidating = False
        if len(bb_bw_series) > 50:
            bb_bw_current = bb_bw_series.iloc[-2]
            bb_bw_20pct = bb_bw_series.iloc[-50:].quantile(0.20)
            was_consolidating = bb_bw_current <= bb_bw_20pct * 1.2

        atr_20ma = m1["atr"].rolling(20).mean().iloc[i]
        is_atr_expansion = rng > 1.5 * atr_20ma if pd.notna(atr_20ma) else False

        debug(f"--- EXPANSION ANALYSIS ({side.upper()}) ---", C.CYAN)
        debug(f"Displacement: Range={rng:.2f} (Req>{disp_mult*a1:.2f}), Body={body/rng*100:.0f}%", C.CYAN)
        debug(f"Consolidation Prior: {'YES (Squeeze)' if was_consolidating else 'NO'}", C.CYAN)
        debug(f"ATR Expansion: {'YES (Breakout)' if is_atr_expansion else 'NO'}", C.CYAN)

        r1 = m1["rsi"].iloc[i]
        close_price = bar["close"]
        ema200 = m10["ema200"].iloc[-1] if "ema200" in m10.columns and pd.notna(m10["ema200"].iloc[-1]) else close_price

        if side == "buy":
            if r1 > 88:
                log("Reject: Expansion BUY blocked by extreme overbought RSI (>88)", C.YELLOW, "WARN")
                return None
            if close_price > ema200 + (CFG.OVEREXTEND_EMA200_ATR * atr_m10):
                log("Reject: Expansion BUY blocked by extreme overextended price above EMA200", C.YELLOW, "WARN")
                return None
        else:
            if r1 < 12:
                log("Reject: Expansion SELL blocked by extreme oversold RSI (<12)", C.YELLOW, "WARN")
                return None
            if close_price < ema200 - (CFG.OVEREXTEND_EMA200_ATR * atr_m10):
                log("Reject: Expansion SELL blocked by extreme overextended price below EMA200", C.YELLOW, "WARN")
                return None

        # Only veto on a FRESH opposing sweep (lookback 2), not a lingering cluster
        sweep = detect_sweep(m1, cache["liq_m1"], lookback=CFG.SWEEP_BLOCK_LOOKBACK)
        if sweep:
            if side == "sell" and sweep["side"] == "buy":
                log("Reject: Expansion SELL blocked by recent bullish liquidity sweep (potential reversal)", C.YELLOW, "WARN")
                return None
            if side == "buy" and sweep["side"] == "sell":
                log("Reject: Expansion BUY blocked by recent bearish liquidity sweep (potential reversal)", C.YELLOW, "WARN")
                return None

        trig_label = "momentum-BOS" if alt_trigger else ("coiled-spring" if coiled_trigger else "displacement")
        if coiled_trigger:
            debug(f"Coiled-spring breakout: compression_strength={coiled_strength:.2f}  "
                  f"(sustained {CFG.COILED_SPRING_COMPRESSION_BARS}-bar squeeze, early-expansion trigger)", C.CYAN)
        log(f"{trig_label} trigger -> {side.upper()}  rng={rng:.3f}  body%={body/rng*100:.0f}  "
            f"ATR(M1)={a1:.3f}  disp_mult={disp_mult:.2f}", C.MAGENTA, "SIGNAL")

        subs: Dict[str, float] = {}
        subs["price_action"] = (1.0 if side == "buy" else -1.0) * (0.7 if alt_trigger else 1.0)

        base_struct = 0.0
        if bos:
            if side == "buy" and "up" in bos["type"]:  base_struct = 1.0
            elif side == "sell" and "dn" in bos["type"]: base_struct = -1.0
        else:
            base_struct = 0.3 if side == "buy" else -0.3

        st_m3 = cache.get("st_m3", {"bias": "neutral"})
        if st_m3["bias"] == "bullish" and side == "buy":  base_struct += 0.15
        elif st_m3["bias"] == "bearish" and side == "sell": base_struct -= 0.15
        elif st_m3["bias"] not in ("neutral",):
            base_struct += (-0.10 if side == "buy" else 0.10)

        if st_m10["bias"] == "bullish" and side == "buy":  base_struct += 0.15
        elif st_m10["bias"] == "bearish" and side == "sell": base_struct -= 0.15

        htf_up = sum(1 for v in htf_bias.values() if v == "bullish")
        htf_dn = sum(1 for v in htf_bias.values() if v == "bearish")
        if side == "buy":
            base_struct += 0.20 * (htf_up - htf_dn) / max(len(htf_bias), 1)
        else:
            base_struct -= 0.20 * (htf_dn - htf_up) / max(len(htf_bias), 1)
        subs["structure"] = max(-1.0, min(1.0, base_struct))

        fvgs = [f for f in cache["fvg_m1"] if f["idx"] >= i - 1]
        obs  = [o for o in cache["ob_m1"]  if o["idx"] >= i - 2]
        has_fvg_ob = any((side == "buy"  and z["type"] == "bull") or
                         (side == "sell" and z["type"] == "bear")
                         for z in fvgs + obs)
        subs["liquidity"] = (1.0 if side == "buy" else -1.0) * (1.0 if has_fvg_ob else 0.4)

        zones = cache["sd_m10"]
        zone_hit = 0.0
        px = bar["close"]
        for z in zones:
            if z["bot"] <= px <= z["top"]:
                if side == "buy"  and z["type"] == "demand": zone_hit = 1.0
                if side == "sell" and z["type"] == "supply": zone_hit = -1.0
        subs["zone"] = zone_hit if zone_hit != 0 else (0.4 if side == "buy" else -0.4)

        d3 = m1["delta"].iloc[i-2:i+1].sum()
        avg_delta = m1["delta"].iloc[-50:-1].abs().mean() if len(m1) > 50 else 50.0
        if pd.isna(avg_delta) or avg_delta == 0: avg_delta = 50.0
        # V4.0a — SIGN FIX. d3 is a SIGNED net delta (positive = buying
        # pressure), i.e. it is already in market-direction space. Multiplying
        # it by the side sign here and then letting score_signal_aligned()
        # flip it again cancelled both flips, so every sell was scored as if
        # bullish delta supported it. Store it raw.
        subs["orderflow"] = float(np.tanh(d3 / avg_delta))

        m10_last = m10.iloc[-1]
        ema_stack_up = m10_last["ema9"] > m10_last["ema21"] > m10_last["ema50"]
        ema_stack_dn = m10_last["ema9"] < m10_last["ema21"] < m10_last["ema50"]
        above_vwap = m10_last["close"] > m10_last["vwap"] if pd.notna(m10_last["vwap"]) else False
        if side == "buy":
            subs["ema_vwap"] = 0.6 * (1 if ema_stack_up else -0.3) + 0.4 * (1 if above_vwap else -0.3)
        else:
            subs["ema_vwap"] = -(0.6 * (1 if ema_stack_dn else -0.3) + 0.4 * (1 if not above_vwap else -0.3))

        if side == "buy":
            subs["rsi"] = 0.7 if 50 <= r1 <= 78 else (-0.5 if r1 > 85 else 0.2)
        else:
            subs["rsi"] = -0.7 if 22 <= r1 <= 50 else (0.5 if r1 < 15 else -0.2)

        rf = {"trending": 0.9, "squeeze": 0.8, "mixed": 0.3, "range": -0.5, "news": -1.0}.get(regime, 0.0)
        subs["regime"] = rf if side == "buy" else -rf

        proj_target = self._projection_target(m1, side)
        subs["projection"] = 0.5 * (1 if side == "buy" else -1)

        roc5 = m1["roc5"].iloc[i] if pd.notna(m1["roc5"].iloc[i]) else 0.0
        cvd_roc = m1["cvd_roc"].iloc[i] if pd.notna(m1["cvd_roc"].iloc[i]) else 0.0
        mom_raw = np.tanh(roc5 / 0.3) + 0.3 * np.tanh(cvd_roc / 5.0)
        # V4.0a — SIGN FIX. roc5 and cvd_roc are signed/directional, so
        # mom_raw is already market-direction space. The old
        # `mom_raw if buy else -mom_raw` was a second flip that cancelled
        # score_signal_aligned()'s, which inverted every momentum floor below:
        # a SELL expansion needed BULLISH momentum to pass. Log evidence at
        # 07:56:02 — "[EXP SELL] ... momentum=-0.16" fired while raw momentum
        # was +0.16, i.e. against the trade.
        subs["momentum"] = float(mom_raw)

        # V3.6d: momentum floor on the WEAKER "momentum-BOS" alt-trigger path
        # (no real displacement candle, just an ROC-based proxy). Tue 09:43
        # (momentum=+0.06, fired right after two reversal attempts were
        # hard-vetoed for fighting momentum on the prior two bars) and Tue
        # 16:15 (momentum=-0.02, actually negative) both slipped through on
        # this trigger and lost. A genuine displacement-bar trigger is exempt.
        if alt_trigger:
            mom_align = side_align(subs["momentum"], side)
            if mom_align < CFG.EXPANSION_ALT_TRIGGER_MOM_MIN:
                log(f"Reject: momentum-BOS alt-trigger needs momentum align >= "
                    f"{CFG.EXPANSION_ALT_TRIGGER_MOM_MIN:+.2f} (has {mom_align:+.2f}) — no real displacement "
                    f"candle backing this trigger, so weak/negative momentum is not trustworthy enough.",
                    C.YELLOW, "WARN")
                return None
        elif coiled_trigger:
            # V3.8: same discipline as the alt-trigger path — a coiled-spring
            # break doesn't meet the full displacement-size bar either, so it
            # needs real momentum backing before being trusted.
            mom_align = side_align(subs["momentum"], side)
            if mom_align < CFG.COILED_SPRING_MOM_MIN:
                log(f"Reject: coiled-spring breakout needs momentum align >= "
                    f"{CFG.COILED_SPRING_MOM_MIN:+.2f} (has {mom_align:+.2f}) — compression was genuine, "
                    f"but the break lacks real momentum behind it.", C.YELLOW, "WARN")
                return None
        else:
            # V3.7b: a much more lenient floor for the GENUINE displacement
            # path, which previously had no momentum check at all. Thu 13:14
            # fired on a real displacement bar with momentum=-0.29 and lost.
            # Deliberately loose (only rejects clearly negative momentum, not
            # merely "not positive enough") so it doesn't touch mildly-
            # negative winners like Wed 13:20 (momentum=-0.08).
            mom_align = side_align(subs["momentum"], side)
            if mom_align < CFG.EXPANSION_DISPLACEMENT_MOM_FLOOR:
                log(f"Reject: displacement expansion needs momentum align >= "
                    f"{CFG.EXPANSION_DISPLACEMENT_MOM_FLOOR:+.2f} (has {mom_align:+.2f}) — the trigger bar "
                    f"displaced, but the immediate momentum context is clearly against it.", C.YELLOW, "WARN")
                return None

        px_now = self.mt5c.current_price(side)
        hr = compute_headroom(side, px_now, m1, m10, cache["sd_m10"],
                              cache["liq_m10"], cache["sw_m10"])
        hr_score_raw = headroom_score(hr)
        # V3.7c: has this SAME obstacle already turned price back this
        # session? If so, treat it as a weaker breakout target.
        if obstacle_recently_rejected(side, hr.get("obstacle_price"), m10, atr_m10,
                                      CFG.OBSTACLE_RETEST_LOOKBACK_BARS, CFG.OBSTACLE_RETEST_TOL_ATR_FRAC,
                                      CFG.OBSTACLE_RETEST_MIN_REJECT_ATR_FRAC):
            log(f"Obstacle-retest: {hr['source']} already rejected price earlier this session — "
                f"treating as a weaker breakout target (headroom score {hr_score_raw:.2f} -> "
                f"{hr_score_raw - CFG.OBSTACLE_RETEST_PENALTY:.2f}).", C.CYAN, "DEBUG")
            hr_score_raw -= CFG.OBSTACLE_RETEST_PENALTY
        subs["headroom"] = hr_score_raw * (1 if side == "buy" else -1)

        origin = bar["close"]
        travelled = abs(px_now - origin)
        earliness_ratio = 1.0 - min(travelled / max(atr_m10, 1e-9), 1.0)
        subs["earliness"] = earliness_ratio * (1 if side == "buy" else -1)

        ma_score = 0.0
        if "ma85" in m10.columns and "ma160" in m10.columns:
            ma85 = m10["ma85"].iloc[-1]
            ma160 = m10["ma160"].iloc[-1]
            close = m10["close"].iloc[-1]
            if pd.notna(ma85) and pd.notna(ma160):
                if side == "buy":
                    if close > ma85 and ma85 > ma160:
                        ma_score = 0.15
                    elif close > ma160:
                        ma_score = 0.05
                else:
                    if close < ma85 and ma85 < ma160:
                        ma_score = 0.15
                    elif close < ma160:
                        ma_score = 0.05
        subs["ma_confluence"] = ma_score

        vol_score = 0.0
        if was_consolidating: vol_score += 0.5
        if is_atr_expansion: vol_score += 0.5
        subs["volatility"] = vol_score if side == "buy" else -vol_score

        score = score_signal_aligned(subs, side)
        signed_sum = sum(subs.values())
        directional_ok = (signed_sum > 0 and side == "buy") or (signed_sum < 0 and side == "sell")

        session_name = current_session(datetime.now())
        # V4.0g — abs() granted the easier threshold even when momentum and
        # structure were pointing the other way. Use the side-aligned values.
        momentum_score = side_align(subs.get("momentum", 0.0), side)
        structure_strength = side_align(subs.get("structure", 0.0), side)
        threshold = adaptive_threshold_enhanced(CFG.SCORE_THRESHOLD_TREND, regime,
                                                 session_name, momentum_score, structure_strength)

        log(f"[EXP {side.upper()}] " +
            "  ".join(f"{k}={v:+.2f}" for k, v in subs.items()) +
            f"   -> score={score:.2f}  thresh={threshold:.2f}  dir_ok={directional_ok}  "
            f"regime={regime}  sess={session_name}", C.MAGENTA, "SCORE")
        log(f"       Headroom: {hr['source']}  dist={hr['distance']:.3f}  "
            f"ratio={hr['atr_ratio']:.2f}xATR(M10)  travelled={travelled:.3f}",
            C.CYAN, "DEBUG")

        # V4.1: reverted to the exact V3.8 accept/reject boundary. V4.0 added
        # a margin requirement above the threshold; that changes how many
        # signals get through, and per instruction entry frequency is left
        # untouched. Only the SUB-SCORES feeding `score` itself were fixed
        # (Class 1 sign corrections) — this comparison is unchanged from V3.8.
        if not directional_ok or score < threshold:
            return None

        qfail = self._quality_gate("expansion", side, subs, htf_bias, regime)
        if qfail:
            log(f"Reject: quality gate — {qfail}", C.YELLOW, "WARN")
            return None

        if CFG.HTF_FILTER_ENABLED:
            htf_df = list(cache["htf"].values())[0] if cache["htf"] else None
            if htf_df is not None and "ema50" in htf_df.columns and "adx" in htf_df.columns:
                htf_close = htf_df["close"].iloc[-1]
                htf_ema50 = htf_df["ema50"].iloc[-1]
                htf_adx = htf_df["adx"].iloc[-1]
                if pd.notna(htf_ema50) and pd.notna(htf_adx) and htf_adx > CFG.HTF_ADX_HARD_BLOCK:
                    if side == "buy" and htf_close < htf_ema50:
                        log("Trade against STRONG HTF trend, skipping", C.YELLOW, "WARN")
                        return None
                    if side == "sell" and htf_close > htf_ema50:
                        log("Trade against STRONG HTF trend, skipping", C.YELLOW, "WARN")
                        return None

        # ---- V4.0h/i: structural stop, then size derived from it ----
        px_ref = self.mt5c.current_price(side)
        spread_dist = self.mt5c.spread_points() * self.mt5c.point
        # V4.1: the V4.0 ATR-relative spread gate is removed — it was a new
        # reject path not present in V3.8. Spread is still measured above and
        # folded into the stop below; CFG.SPREAD_MAX_POINTS remains the only
        # spread ceiling, exactly as in V3.8.
        sstop = structural_stop_distance(side, px_ref, m1, a1, atr_m10, spread_dist)
        sl_dist = sstop["distance"]
        lot = position_size_for_risk(self.mt5c, risk_target_now(self.mt5c), sl_dist)
        sl_usd_dyn = price_distance_to_usd(self.mt5c, sl_dist, lot)
        debug(f"Stop(V4.0h): {sstop['source']}@{sstop['anchor']:.3f} -> dist={sl_dist:.3f} "
              f"{sstop['clamp']} lot={lot} risk=${sl_usd_dyn:.2f}", C.CYAN)
        min_safe_distance = max(sl_dist * CFG.MIN_SAFE_SL_FRAC, spread_dist + atr_m10 * CFG.MIN_SAFE_ATR_FRAC)

        if hr["distance"] < min_safe_distance:
            log(f"Reject: obstacle too close (dist={hr['distance']:.2f} < min_safe={min_safe_distance:.2f})", C.YELLOW, "WARN")
            return None

        # Section C1: anti-late gate now measured from the TRUE origin of the
        # current impulse (most recent opposing swing), not the trigger bar's
        # own close, which used to reset every bar and let the bot "look
        # early" throughout an already very-extended fast move.
        impulse = impulse_extension(side, m1, cache.get("sw_m1", []), atr_m10)
        if impulse["extension_atr"] > CFG.MAX_IMPULSE_EXTENSION_ATR:
            log(f"Reject: anti-late (true impulse extension {impulse['extension_atr']:.2f}xATR from "
                f"origin={impulse['origin_price']} > {CFG.MAX_IMPULSE_EXTENSION_ATR}xATR)", C.YELLOW, "WARN")
            return None
        local_explosive = impulse["extension_atr"] >= CFG.EXPLOSIVE_IMPULSE_EXT_MIN

        # ---- V4.0j: R-ANCHORED TARGET. This gate replaces the 0.22R rule ----
        rr = hr["distance"] / max(sl_dist, 1e-9)
        if hr["atr_ratio"] < CFG.HEADROOM_ATR_FLOOR:
            log(f"Reject: headroom too shallow vs volatility  atr_ratio={hr['atr_ratio']:.2f} "
                f"(need {CFG.HEADROOM_ATR_FLOOR})  obstacle={hr['source']}", C.YELLOW, "WARN")
            return None
        plan = r_anchored_target(side, px_ref, proj_target, sl_dist, hr["distance"], a1,
                                 CFG.MIN_RR_EXPANSION)
        if not plan["ok"]:
            log(f"Reject: R-anchored target unreachable — only {plan['usable_rr']:.2f}R of clean room "
                f"to {hr['source']} after buffer, need {plan['need_rr']:.2f}R. "
                f"(V3.8 would have taken this at 0.22R and needed an ~82% strike rate to break even.)",
                C.YELLOW, "WARN")
            return None
        proj_target = plan["target"]
        debug(f"Target(V4.0j): {proj_target:.3f}  planned={plan['rr']:.2f}R  "
              f"room={plan['usable_rr']:.2f}R  obstacle={hr['source']}", C.CYAN)

        # Priority 8: debounce marginal single-bar threshold crossings (same
        # mechanism as the reversal scorer, applied symmetrically).
        if CFG.DEBOUNCE_ENABLED:
            margin = score - threshold
            prev = self._last_eval.get("expansion")
            marker = {"side": side, "score": score, "threshold": threshold, "bar_idx": i}
            if margin < CFG.DEBOUNCE_MARGIN_STRONG:
                confirmed_by_prev = bool(prev and prev["side"] == side and (i - prev["bar_idx"]) <= CFG.DEBOUNCE_MAX_BAR_GAP
                                         and prev["score"] >= prev["threshold"] * CFG.DEBOUNCE_PREV_MIN_FRAC)
                self._last_eval["expansion"] = marker
                if not confirmed_by_prev:
                    log(f"Reject: debounce — marginal pass (margin={margin:+.2f}) not echoed on prior bar", C.YELLOW, "WARN")
                    return None
            else:
                self._last_eval["expansion"] = marker

        return Signal(side=side, kind="expansion", score=score, subs=subs,
                      origin_price=origin, origin_time=bar["time"],
                      trigger_bar_idx=i, exhaustion_target=proj_target,
                      reason=f"{trig_label}+BOS+{plan['rr']:.1f}R",
                      sl_dist=sl_dist, sl_anchor_note=f"{sstop['source']}@{sstop['anchor']:.3f}{sstop['clamp']}",
                      lot=lot, planned_rr=plan["rr"], entry_ref=px_ref,
                      sl_usd=sl_usd_dyn, regime_at_signal=regime,
                      explosive_flag=bool(cache.get("explosive", False)),
                      impulse_extension_atr=impulse["extension_atr"], local_explosive=local_explosive,
                      trig_kind=trig_label, trig_rng_atr=float(rng / a1), trig_body_pct=float(body / rng) if rng > 0 else 0.0,
                      adx_m10=float(adx_m10), ctx=v5_capture_ctx(cache, st_m1, st_m10, htf_bias))


    def _try_reversal(self, m1, m10, st_m1, st_m10, htf_bias, regime, cache):
        """Cheap trigger check (Priority 2/3 unchanged entry gate): is there ANY
        evidence — a liquidity sweep or an HTF POI tap — for a reversal at all?
        The real work (confluence, graduated sub-scores, gates) lives in
        _score_reversal(), which is parametrized by `side` so the SignalVettor
        (Section D) can also call it directly to test the OPPOSITE side when
        live price action no longer supports the original read (FLIP path).

        V3.6f — internal analyzer-level flip. Previously, if the preliminarily-
        detected side failed one of _score_reversal's own gates (confluence
        count, hard momentum veto, HTF-fight, headroom, sweep follow-through,
        etc.), this simply returned None and the bar was skipped — even when
        the OPPOSITE side had its own independent trigger evidence (a sweep of
        the other liquidity pool, or an HTF POI tap) sitting right there on
        the same bar. Now, before giving up, the opposite side is tried once
        via the exact same _score_reversal() gate-set — it must independently
        clear EVERY check (confluence, momentum, headroom, the lot) on its own
        merits; this is never a blind mechanical flip, only a check for
        genuine, already-existing evidence the bot was about to ignore."""
        if len(m1) < 20: return None
        sweep = detect_sweep(m1, cache["liq_m1"]) or detect_sweep(m10, cache["liq_m10"])
        atr_m10 = m10["atr"].iloc[-1]
        prelim_side = sweep["side"] if sweep else ("buy" if m1["close"].iloc[-2] > m1["open"].iloc[-2] else "sell")
        is_poi_tap = check_htf_poi_tap(prelim_side, m1, cache, atr_m10)
        if not sweep and not is_poi_tap:
            return None

        sig = self._score_reversal(prelim_side, m1, m10, st_m1, st_m10, htf_bias, regime, cache)
        if sig:
            return sig

        opp_side = "sell" if prelim_side == "buy" else "buy"
        flipped = self._score_reversal(opp_side, m1, m10, st_m1, st_m10, htf_bias, regime, cache)
        if flipped:
            log(f"Internal flip: {prelim_side.upper()} reversal did not clear its own gate on this bar, "
                f"but {opp_side.upper()} has independent trigger evidence here and cleared every gate on "
                f"its own merits -> firing {opp_side.upper()} instead of skipping the bar.", C.YELLOW, "SIGNAL")
        return flipped

    def _reversal_liquidity_quality(self, side: str, sweep: Optional[Dict[str, Any]],
                                    sweep_supports_side: bool, is_poi_tap: bool,
                                    m1: pd.DataFrame, i: int, a1: float) -> float:
        """Priority 4 — graduated replacement for the old hardcoded ±1.0
        liquidity sub-score. Scales with (a) how far price wicked beyond the
        swept level relative to ATR(M1) — a deeper grab is more convincing,
        (b) how fresh the level is (fewer prior taps = stronger signal; a
        level that's been tapped repeatedly is weak, over-used liquidity),
        and (c) whether delta actually spiked on the sweep bar."""
        sign = 1.0 if side == "buy" else -1.0
        if not sweep_supports_side or sweep is None:
            # POI-tap-only evidence (no confirmed sweep for this side): honest,
            # modest, fixed floor — real but weaker than a confirmed sweep.
            return 0.45 * sign

        level = sweep["level"]
        if side == "buy":
            extent = level - sweep.get("bar_low", level)
        else:
            extent = sweep.get("bar_high", level) - level
        extent_score = min(1.0, max(0.0, extent / max(a1, 1e-9)))

        lookback_start = max(0, i - CFG.LIQ_TAP_LOOKBACK_BARS)
        window = m1.iloc[lookback_start:i]
        tol = a1 * 0.15
        if side == "buy":
            taps = int((window["low"] <= level + tol).sum()) if not window.empty else 0
        else:
            taps = int((window["high"] >= level - tol).sum()) if not window.empty else 0
        freshness_score = max(0.0, 1.0 - taps / max(CFG.LIQ_TAP_MAX_PENALTY_TAPS, 1))

        avg_delta = m1["delta"].iloc[-50:-1].abs().mean() if len(m1) > 50 else 50.0
        if pd.isna(avg_delta) or avg_delta == 0: avg_delta = 50.0
        delta_spike_score = 0.5
        match = m1.index[m1["time"] == sweep["time"]]
        if len(match):
            d = abs(m1["delta"].iloc[int(match[0])])
            delta_spike_score = min(1.0, d / max(avg_delta * 1.5, 1e-9))

        quality = 0.45 * extent_score + 0.35 * freshness_score + 0.20 * delta_spike_score
        quality = max(0.15, min(1.0, quality))
        return quality * sign

    def _score_reversal(self, side: str, m1, m10, st_m1, st_m10, htf_bias, regime, cache):
        """The full reversal scorer, parametrized by `side`. Called by
        _try_reversal() for the normally-detected side, and by the SignalVettor
        (Section D) to independently test the opposite side when a FLIP is
        being considered — it must clear every one of its own gates exactly
        like a normal signal, no shortcuts."""
        if len(m1) < 20: return None
        i = len(m1) - 2
        bar = m1.iloc[i]
        a1 = m1["atr"].iloc[i]
        if pd.isna(a1) or a1 == 0: return None
        atr_m10 = m10["atr"].iloc[-1]

        sweep = detect_sweep(m1, cache["liq_m1"]) or detect_sweep(m10, cache["liq_m10"])
        sweep_supports_side = bool(sweep and sweep["side"] == side)
        is_poi_tap = check_htf_poi_tap(side, m1, cache, atr_m10)
        if not sweep_supports_side and not is_poi_tap:
            return None

        # V4.5 — liquidity hierarchy (see bigger_pool_beyond's docstring).
        # Computed here, used down in the confluence gate alongside the
        # existing ADX/persistence/HTF-majority strong-trend triggers.
        bigger_pool_exists, bigger_pool_level = (False, None)
        if sweep_supports_side and sweep:
            bigger_pool_exists, bigger_pool_level = bigger_pool_beyond(
                side, sweep["level"], cache, a1, CFG.LIQUIDITY_HIERARCHY_MAX_ATR)
            if bigger_pool_exists:
                debug(f"Liquidity hierarchy: swept {sweep['level']:.3f} but a BIGGER untapped pool "
                      f"sits at {bigger_pool_level:.3f} ({abs(bigger_pool_level - sweep['level']):.2f} pts "
                      f"beyond) — treating this as a minor sweep, not necessarily the real one", C.YELLOW)

        # Priority 3: post-sweep follow-through — a sweep that keeps running in
        # its own direction afterwards is continuation, not exhaustion. Only
        # fall back to POI-tap-only evidence (weaker liquidity score below) if
        # a POI tap independently exists; otherwise the whole read is invalid.
        if sweep_supports_side and not sweep_has_follow_through(m1, sweep, i, CFG.SWEEP_FOLLOWTHROUGH_LOOKBACK):
            if not is_poi_tap:
                log(f"Reject: sweep for {side.upper()} failed follow-through check "
                    f"(price kept running past the sweep extreme)", C.YELLOW, "WARN")
                return None
            sweep_supports_side = False

        log(f"Liquidity sweep / POI Tap -> {side.upper()}", C.MAGENTA, "SIGNAL")
        v7_idb, v7_aligned, v7_opp_strong, v7_opp_mild = v7_bias_state(cache, side)
        if abs(v7_idb) >= CFG.V7_IDB_MILD:
            debug(f"V7 intraday bias {v7_idb:+.2f} {(cache.get('v7_idb') or {}).get('parts')} -> "
                  f"{'ALIGNED' if v7_aligned else 'OPPOSED' if v7_opp_mild else 'mild'} for {side.upper()}", C.CYAN)

        if CFG.HTF_FILTER_ENABLED and not CFG.ALLOW_COUNTER_TREND:
            htf_df = list(cache["htf"].values())[0] if cache["htf"] else None
            if htf_df is not None and "ema50" in htf_df.columns and "adx" in htf_df.columns:
                htf_close = htf_df["close"].iloc[-1]
                htf_ema50 = htf_df["ema50"].iloc[-1]
                htf_adx = htf_df["adx"].iloc[-1]
                if pd.notna(htf_ema50) and pd.notna(htf_adx):
                    dist_ema21 = abs(bar["close"] - m10["ema21"].iloc[-1])
                    is_overextended_htf = dist_ema21 > 1.2 * atr_m10
                    if side == "sell" and htf_close > htf_ema50 and htf_adx > CFG.HTF_ADX_HARD_BLOCK and not is_overextended_htf and not v7_aligned:
                        log("Reject: Reversal SELL fighting strong bullish HTF trend without overextension", C.YELLOW, "WARN")
                        return None
                    if side == "buy" and htf_close < htf_ema50 and htf_adx > CFG.HTF_ADX_HARD_BLOCK and not is_overextended_htf and not v7_aligned:
                        log("Reject: Reversal BUY fighting strong bearish HTF trend without overextension", C.YELLOW, "WARN")
                        return None

        rng  = bar["high"] - bar["low"]
        body = abs(bar["close"] - bar["open"])
        upper_wick = bar["high"] - max(bar["close"], bar["open"])
        lower_wick = min(bar["close"], bar["open"]) - bar["low"]

        rejection = False
        if side == "buy"  and lower_wick >= 0.5 * rng and body <= 0.45 * rng: rejection = True
        if side == "sell" and upper_wick >= 0.5 * rng and body <= 0.45 * rng: rejection = True

        is_displacement = is_displacement_bar(bar, a1, atr_mult=1.1, body_pct=0.65) and (
            (bar["close"] > bar["open"]) if side == "buy" else (bar["close"] < bar["open"]))

        subs: Dict[str, float] = {}
        if rejection or is_displacement:
            subs["price_action"] = 1.0 if side == "buy" else -1.0
        else:
            subs["price_action"] = 0.4 if side == "buy" else -0.4

        bos = detect_bos_choch(m1, cache["sw_m1"], lookback_bars=4)
        base_struct = 0.0
        if bos and "CHoCH" in bos["type"]:
            if side == "buy" and "up" in bos["type"]:  base_struct = 1.0
            elif side == "sell" and "dn" in bos["type"]: base_struct = -1.0
        elif bos:
            if side == "buy" and "up" in bos["type"]:  base_struct = 0.55
            elif side == "sell" and "dn" in bos["type"]: base_struct = -0.55
        else:
            base_struct = 0.25 if side == "buy" else -0.25

        st_m3 = cache.get("st_m3", {"bias": "neutral"})
        if st_m3["bias"] == "neutral":
            base_struct += (0.10 if side == "buy" else -0.10)
        elif (st_m3["bias"] == "bullish" and side == "buy") or (st_m3["bias"] == "bearish" and side == "sell"):
            base_struct += (0.15 if side == "buy" else -0.15)
        subs["structure"] = max(-1.0, min(1.0, base_struct))

        zones = cache["sd_m10"]
        zhit = 0.0
        px = bar["close"]
        for z in zones:
            if z["bot"] - 0.5*a1 <= px <= z["top"] + 0.5*a1:
                if side == "buy"  and z["type"] == "demand": zhit = 1.0
                if side == "sell" and z["type"] == "supply": zhit = -1.0
        subs["zone"] = zhit if zhit != 0 else (0.3 if side == "buy" else -0.3)

        # Priority 4: graduated liquidity sub-score (was hardcoded +/-1.0)
        subs["liquidity"] = self._reversal_liquidity_quality(side, sweep, sweep_supports_side,
                                                              is_poi_tap, m1, i, a1)

        cvd = m1["cvd"]
        if side == "buy":
            if m1["low"].iloc[i] <= m1["low"].iloc[i-5:i].min() and cvd.iloc[i] > cvd.iloc[i-5:i].min():
                d_score = 1.0
            else:
                d_score = 0.4
        else:
            if m1["high"].iloc[i] >= m1["high"].iloc[i-5:i].max() and cvd.iloc[i] < cvd.iloc[i-5:i].max():
                d_score = -1.0
            else:
                d_score = -0.4

        avg_delta = m1["delta"].iloc[-50:-1].abs().mean() if len(m1) > 50 else 50.0
        if pd.isna(avg_delta) or avg_delta == 0: avg_delta = 50.0
        # V4.0e — d_score above is hardcoded by side (+1.0/+0.4 for buy,
        # -1.0/-0.4 for sell), so after alignment subs["orderflow"] was
        # ALWAYS positive: free points on every reversal, and the
        # MIN_OF_ALIGN quality gate could never once fire on this path.
        # The CVD-divergence read is genuine evidence, so it is kept — but it
        # is now blended with the REAL signed tape over the last three bars,
        # so order flow can actually disagree with a reversal and say so.
        real_delta = float(m1["delta"].iloc[max(0, i-2):i+1].sum())
        tape = float(np.tanh(real_delta / avg_delta))
        subs["orderflow"] = float(0.6 * d_score + 0.4 * tape)

        r1 = m1["rsi"].iloc[i]
        r10 = m10["rsi"].iloc[-1] if pd.notna(m10["rsi"].iloc[-1]) else 50.0
        if side == "buy":
            subs["rsi"] = 1.0 if r1 < 25 or r10 < 30 else (0.5 if r1 < 38 else -0.2)
        else:
            subs["rsi"] = -1.0 if r1 > 75 or r10 > 70 else (-0.5 if r1 > 62 else 0.2)

        m10_last = m10.iloc[-1]
        stretch = (m10_last["close"] - m10_last["ema21"]) / (m10["atr"].iloc[-1] + 1e-9)
        if side == "buy":
            subs["ema_vwap"] = min(1.0, max(-1.0, -stretch * 0.5))
        else:
            subs["ema_vwap"] = min(1.0, max(-1.0,  stretch * 0.5)) * -1

        rf = {"range": 0.8, "trending": 0.5, "squeeze": 0.2, "mixed": 0.3, "news": -1.0}.get(regime, 0.0)
        subs["regime"] = rf if side == "buy" else -rf

        proj_target = self._projection_target(m1, side, reversal=True)
        subs["projection"] = 0.5 * (1 if side == "buy" else -1)

        # V4.0b — the most consequential correction in this release.
        # V3.8 computed ONE quantity here:
        #     decel   = abs(prev_roc) - abs(roc5)
        #     mom_raw = tanh(decel / 0.2)
        # That is a DECELERATION MAGNITUDE. It contains no directional
        # information whatsoever — yet it was stored as subs["momentum"] and
        # fed a gate that logged itself as "momentum fighting the trade".
        # Because it was also pre-flipped by side, the hard veto evaluated to
        # the identical number for buy and for sell on the same bar, which is
        # exactly what the log shows on all 73 vetoes, e.g. 15:39:02:
        #     HARD VETO - momentum fighting buy  (align=-0.34 < -0.25)
        #     HARD VETO - momentum fighting sell (align=-0.34 < -0.25)
        # In practice the bot blocked BOTH directions whenever the market was
        # accelerating and blocked NEITHER when it was decelerating — the
        # opposite of a directional filter, and the reason it would happily
        # buy into an exhausted rally.
        # Fixed by separating the two ideas that were conflated:
        #   mom_dir   — signed momentum, market-direction space. Drives the
        #               hard veto, which now means what its name says.
        #   mom_decay — is the thrust actually slowing? Drives the
        #               decel-momentum confluence vote, which is what that
        #               vote was always supposed to measure.
        roc5 = m1["roc5"].iloc[i] if pd.notna(m1["roc5"].iloc[i]) else 0.0
        prev_roc = m1["roc5"].iloc[i-3] if pd.notna(m1["roc5"].iloc[i-3]) else roc5
        mom_dir = float(np.tanh(roc5 / 0.3))
        mom_decay = float(np.tanh((abs(prev_roc) - abs(roc5)) / 0.2))
        subs["momentum"] = mom_dir

        px_now = self.mt5c.current_price(side)
        hr = compute_headroom(side, px_now, m1, m10, cache["sd_m10"],
                              cache["liq_m10"], cache["sw_m10"])
        hr_score_raw = headroom_score(hr)
        # V3.7c: same obstacle-retest awareness applied to reversal exhaustion
        # targets too — a level that already held once is a weaker target for
        # this trade to be aiming at.
        if obstacle_recently_rejected(side, hr.get("obstacle_price"), m10, atr_m10,
                                      CFG.OBSTACLE_RETEST_LOOKBACK_BARS, CFG.OBSTACLE_RETEST_TOL_ATR_FRAC,
                                      CFG.OBSTACLE_RETEST_MIN_REJECT_ATR_FRAC):
            log(f"Obstacle-retest: {hr['source']} already rejected price earlier this session — "
                f"treating as a weaker target (headroom score {hr_score_raw:.2f} -> "
                f"{hr_score_raw - CFG.OBSTACLE_RETEST_PENALTY:.2f}).", C.CYAN, "DEBUG")
            hr_score_raw -= CFG.OBSTACLE_RETEST_PENALTY
        subs["headroom"] = hr_score_raw * (1 if side == "buy" else -1)

        origin = bar["close"]
        travelled = abs(px_now - origin)

        # Section C1: earliness now measured from the TRUE origin of the
        # current impulse (most recent opposing swing), not the trigger bar's
        # own close, which reset every single bar and let a fast multi-bar
        # move look "early" throughout — the mechanical root of the bot
        # "chasing price" during high volatility found in Round 2.
        impulse = impulse_extension(side, m1, cache.get("sw_m1", []), atr_m10)
        earliness_ratio = max(0.0, 1.0 - min(impulse["extension_atr"] / max(CFG.MAX_IMPULSE_EXTENSION_ATR, 1e-9), 1.0))
        subs["earliness"] = earliness_ratio * (1 if side == "buy" else -1)
        local_explosive = impulse["extension_atr"] >= CFG.EXPLOSIVE_IMPULSE_EXT_MIN

        ma_score = 0.0
        if "ma85" in m10.columns and "ma160" in m10.columns:
            ma85 = m10["ma85"].iloc[-1]
            ma160 = m10["ma160"].iloc[-1]
            close = m10["close"].iloc[-1]
            if pd.notna(ma85) and pd.notna(ma160):
                if side == "buy":
                    if close > ma160:
                        ma_score = 0.10
                    elif close > ma85:
                        ma_score = 0.05
                else:
                    if close < ma160:
                        ma_score = 0.10
                    elif close < ma85:
                        ma_score = 0.05
        subs["ma_confluence"] = ma_score

        ema21_m10 = m10["ema21"].iloc[-1]
        # V4.0c — SIGN FIX. V3.8 used abs(close - ema21), so "overextended"
        # was true whichever side of the mean price sat on, and it counted as
        # a confluence FOR a reversal buy while price was stretched far ABOVE
        # the mean. That is precisely the 14:52 loser in the 21-Sep log:
        #   "--- REVERSAL ANALYSIS (BUY) --- Overextended: Dist=13.07 vs
        #    1.5*ATR=9.11 -> YES"  with rsi(M1)=76.7, vwap_dist=+1.37xATR.
        # The bot read "far from the mean" as "cheap" without checking which
        # way. A BUY may only count overextension when price is stretched
        # BELOW the mean, and a SELL only when it is stretched above.
        signed_stretch = float(bar["close"] - ema21_m10)
        dist_ema21 = abs(signed_stretch)
        stretch_favours_side = (signed_stretch < 0) if side == "buy" else (signed_stretch > 0)
        is_overextended = bool(dist_ema21 > 1.5 * atr_m10 and stretch_favours_side)
        # V3.6c: flag an EXTREME stretch (materially beyond the ordinary
        # "overextended" trigger) so the stop can be widened downstream —
        # more confluences don't reduce snap-back risk when the underlying
        # phenomenon (distance from mean) is already this extreme.
        extreme_stretch = bool(dist_ema21 > CFG.EXTREME_STRETCH_MULT * 1.5 * atr_m10
                               and stretch_favours_side)

        avg_range_10 = (m1["high"] - m1["low"]).iloc[max(0, i - 10):i].mean()
        has_divergence = simple_divergence(m1, side, lookback=20)
        is_climactic = rng > 1.5 * avg_range_10 if pd.notna(avg_range_10) else False
        choch_ok = bool(bos and "CHoCH" in bos.get("type", ""))
        # V4.0b — the decel vote now reads the deceleration quantity, and
        # additionally requires the thrust being faded to be moving AGAINST
        # the proposed trade. A decelerating move that is still running in the
        # trade's own direction is continuation, not exhaustion.
        thrust_is_opposed = (roc5 < 0) if side == "buy" else (roc5 > 0)
        decel_mom_ok = bool(mom_decay >= CFG.REVERSAL_DECEL_MOM_MIN_ALIGN and thrust_is_opposed)

        # V3.8 Advanced Intelligence — explicit liquidity-trap recognition.
        # A genuine trap (velocity + real rejection + order-flow absorption,
        # see detect_liquidity_trap) is materially stronger evidence than the
        # plain sweep+rejection check already gating entry into this
        # function, so it earns its own confluence vote AND a direct boost
        # to price_action/liquidity (the two subs it most directly confirms).
        trap = detect_liquidity_trap(side, m1, sweep if sweep_supports_side else None, a1,
                                     CFG.LIQUIDITY_TRAP_LOOKBACK_BARS)
        if trap["is_trap"]:
            subs["price_action"] = 1.0 if side == "buy" else -1.0
            subs["liquidity"] = max(subs["liquidity"], 0.85) if side == "buy" else min(subs["liquidity"], -0.85)

        # V6.0 — volume is now evidence, not decoration. A measured, aligned absorption /
        # volume read at the entry region can count as a 7th confluence vote and support a
        # real structure shift. Unmeasured/tie-break or opposing flow must never count.
        vol_absorb = False
        vol_support = False
        vf_rev = None
        if CFG.V6_ENABLED and "vbuy" in m1.columns:
            try:
                lo_r, hi_r = self.vf_region(side, m1, cache, a1,
                                            anchor=(sweep["level"] if (sweep_supports_side and sweep) else None))
                vf_rev = vf_evaluate(side, "reversal", m1, cache.get("vf_cls"), lo_r, hi_r, a1)
                vol_absorb = bool(vf_rev.get("absorb") and vf_rev.get("ok") and not vf_rev.get("tie_break"))
                vol_support = bool(vf_rev.get("ok") and not vf_rev.get("tie_break") and float(vf_rev.get("score", 0.0)) >= 0.02)
                debug(f"VolumeFlow(reversal {side}): ok={vf_rev['ok']} tb={vf_rev.get('tie_break')} "
                      f"veto={vf_rev.get('veto')} {vf_summary(vf_rev, side)}"
                      + ("" if vf_rev["ok"] else " | " + "; ".join(vf_rev["reasons"][:2])), C.CYAN)
                # Directional safety: never fade when measured/observed flow is clearly against the reversal.
                if vf_rev.get("veto") or vf_rev.get("oppose_signals") or float(vf_rev.get("score", 0.0)) <= -0.08:
                    log(f"Reject: reversal {side.upper()} opposed by net volume flow at entry "
                        f"({vf_summary(vf_rev, side)}; {'; '.join(vf_rev.get('reasons')[:2])})", C.YELLOW, "WARN")
                    return None
            except Exception as e:
                debug(f"VolumeFlow(reversal) failed: {e}", C.YELLOW)
        n_confluence = sum([is_overextended, has_divergence, choch_ok, is_climactic, decel_mom_ok, trap["is_trap"], (vol_absorb or vol_support)])

        debug(f"--- REVERSAL ANALYSIS ({side.upper()}) ---", C.CYAN)
        debug(f"Overextended: Dist={dist_ema21:.2f} vs 1.5*ATR={1.5*atr_m10:.2f} -> {'YES' if is_overextended else 'NO'}", C.CYAN)
        debug(f"RSI Divergence: {'YES' if has_divergence else 'NO'}", C.CYAN)
        debug(f"Climactic Range: {'YES' if is_climactic else 'NO'}", C.CYAN)
        debug(f"Liquidity trap: {'YES (' + trap['reason'] + ')' if trap['is_trap'] else 'NO (' + trap['reason'] + ')'}", C.CYAN)
        debug(f"Decelerating momentum: {'YES' if decel_mom_ok else 'NO'}  |  CHoCH: {'YES' if choch_ok else 'NO'}  "
              f"|  VolAbsorb: {'YES' if vol_absorb else 'NO'}  VolSupport: {'YES' if vol_support else 'NO'}  "
              f"|  Confluence count = {n_confluence}/7 (need >= {CFG.REVERSAL_MIN_CONFLUENCE} if trending/mixed)", C.CYAN)

        # V4.0d — SIGN FIX. V3.8 forced +0.8 (a BULLISH value in
        # market-direction space) on BOTH sides whenever overextension fired,
        # so it rewarded every buy and penalised every sell. Log proof on two
        # consecutive bars: 14:51 "[REV SELL] ... ema_vwap=+0.80" and 14:52
        # "[REV BUY] ... ema_vwap=+0.80". The override is now signed by which
        # way the snap-back would have to go.
        if is_overextended:
            snapback = 0.8 if signed_stretch < 0 else -0.8
            cur = subs.get("ema_vwap", 0.0)
            subs["ema_vwap"] = max(cur, snapback) if snapback > 0 else min(cur, snapback)
        if has_divergence: subs["rsi"] = 1.0 if side == "buy" else -1.0
        if is_climactic: subs["price_action"] = 1.0 if side == "buy" else -1.0

        # Priority 3: HARD veto on momentum fighting the trade, independent of
        # orderflow — this was previously only checked when orderflow ALSO
        # fought, and only soft-scored at weight 0.05. Now it's an outright
        # block, matching the recurring "faded into real thrust" loss pattern.
        mom_align = side_align(subs["momentum"], side)
        if mom_align < CFG.REVERSAL_MOMENTUM_HARD_VETO:
            log(f"Reject: HARD VETO — momentum fighting {side} "
                f"(align={mom_align:+.2f} < {CFG.REVERSAL_MOMENTUM_HARD_VETO})", C.YELLOW, "WARN")
            return None

        # Priority 3: required confluence, not "any one of". Overextension
        # from EMA21 is deliberately the weakest signal here and is NEVER
        # sufficient alone — being >=2 confluences automatically enforces that.
        if not (rejection or is_displacement or choch_ok or vol_absorb):
            log("Reject: reversal lacks rejection / displacement / CHoCH / measured volume absorption", C.YELLOW, "WARN")
            return None
        # V3.6b: broadened from "trending"-only to also cover "mixed" — Tue
        # 08:57 fired with n_confirmations=1 only because "mixed" was exempt.
        # "range"/"squeeze" stay exempt (genuinely mean-reverting contexts).
        # V4.4 — root cause found from the 29-Sep parallel V4.2/V4.3 run: THE
        # SAME REVERSAL FADED A CLEAR HTF MAJORITY THREE TIMES TODAY, and each
        # time it lost. Look at what happens one signal earlier in the SAME
        # bar at 15:24:03: "Reject: quality gate — expansion SELL vs HTF
        # majority bullish {15: 'bullish', 16385: 'neutral'}" — the EXPANSION
        # engine correctly refuses to sell into a bullish HTF majority. Then,
        # on the very same bar, the REVERSAL engine fires a SELL fading that
        # exact same bullish majority, because _quality_gate's HTF-majority
        # check is written `if kind == "expansion" ...` only — reversal never
        # gets it at all, and the separate ADX-based HTF-fight veto in
        # _try_reversal only trips at ADX>28, which this bar didn't clear.
        # The trade lost -$13.57 (V4.2) / matched in V4.3. The 16:27 SELL
        # (HTF unanimous bullish, confluence=3) and 21:28 SELL (HTF 1-0
        # bullish, confluence=1) repeated the identical pattern — a
        # continuation trade would have been blocked at the door; the
        # reversal sailed through because the two engines apply different
        # standards to the same higher-timeframe evidence. All three were
        # "squeeze"-regime, which (see below) was ALSO completely exempt from
        # any confluence floor, compounding the gap. This is what "the bot
        # doesn't know the correct direction" and "gets taken out by
        # manipulation" look like mechanically: the reversal is allowed to
        # bet against the higher timeframe on weaker evidence than the
        # engine that trades WITH the higher timeframe requires to agree.
        # A reversal is a fade by definition — it should face AT LEAST the
        # same HTF scrutiny as a continuation trade, not less. This does not
        # block fades outright (a real reversal with enough evidence should
        # still fire, same as the ADX/persistence checks below already
        # allow) — it just puts fading a clear HTF lean in the same
        # strong-trend confluence bracket as fading a fast (ADX) or a
        # long-lived (persistence) one.
        htf_up = sum(1 for v in htf_bias.values() if v == "bullish")
        htf_dn = sum(1 for v in htf_bias.values() if v == "bearish")
        fading_htf_majority = ((side == "buy" and htf_dn > htf_up) or
                                (side == "sell" and htf_up > htf_dn))

        streak_dir = cache.get("htf_bias_streak_dir")
        streak_n = cache.get("htf_bias_streak_count", 0)
        fading_persistent_bias = (
            streak_dir is not None and streak_n >= CFG.HTF_BIAS_PERSISTENCE_REFRESHES and
            ((side == "buy" and streak_dir == "bearish") or
             (side == "sell" and streak_dir == "bullish"))
        )
        v7_sigl = ("HTF-POI" if is_poi_tap else
                   v7_level_significance(side, sweep["level"] if (sweep_supports_side and sweep) else None, cache))
        if v7_aligned and (fading_htf_majority or fading_persistent_bias):
            log(f"V7: {side.upper()} reversal is WITH the intraday trend (bias {v7_idb:+.2f}); the slower HTF disagreement "
                f"{htf_bias} no longer vetoes it", C.CYAN, "SIGNAL")
            fading_htf_majority = False
            fading_persistent_bias = False
        if v7_opp_strong and not (choch_ok and v7_sigl):
            log(f"Reject: V7 counter-intraday-trend {side} reversal (bias {v7_idb:+.2f}) needs BOTH a micro structure shift "
                f"(CHoCH={choch_ok}) AND a sweep of significant liquidity (sweep={v7_sigl})", C.YELLOW, "WARN")
            return None
        if v7_opp_strong and (vf_rev is not None) and (not vol_support or vf_rev.get("tie_break") or vf_rev.get("veto") or vf_rev.get("oppose_signals")):
            log(f"Reject: V7 counter-intraday-trend {side} reversal (bias {v7_idb:+.2f}) lacks measured supportive volume flow "
                f"({vf_summary(vf_rev, side) if vf_rev else 'no read'})", C.YELLOW, "WARN")
            return None
        if v7_opp_mild and not v7_opp_strong and not (choch_ok or v7_sigl):
            log(f"Reject: V7 {side} reversal leans against the intraday bias ({v7_idb:+.2f}) with neither CHoCH nor a "
                f"significant-liquidity sweep", C.YELLOW, "WARN")
            return None
        if v7_opp_mild and not v7_opp_strong and (vf_rev is not None) and (vf_rev.get("veto") or vf_rev.get("oppose_signals") or float(vf_rev.get("score", 0.0)) < -0.05):
            log(f"Reject: V7 {side} reversal leans against intraday bias ({v7_idb:+.2f}) while volume flow opposes "
                f"({vf_summary(vf_rev, side)})", C.YELLOW, "WARN")
            return None
        if fading_persistent_bias and n_confluence < CFG.REVERSAL_MIN_CONFLUENCE_STRONG_TREND:
            log(f"Reject: reversal {side} fades a PERSISTENT {streak_dir.upper()} HTF bias "
                f"(unanimous for {streak_n} refreshes, ~{streak_n * CFG.STRUCTURE_REFRESH_MIN}min) "
                f"— needs >= {CFG.REVERSAL_MIN_CONFLUENCE_STRONG_TREND} confluences regardless of "
                f"regime={regime}/ADX (has {n_confluence}: overext={is_overextended} div={has_divergence} "
                f"choch={choch_ok} climactic={is_climactic} decel_mom={decel_mom_ok} trap={trap['is_trap']})",
                C.YELLOW, "WARN")
            return None
        if fading_htf_majority and n_confluence < CFG.REVERSAL_MIN_CONFLUENCE_STRONG_TREND:
            log(f"Reject: reversal {side} fades HTF majority {htf_bias} — needs >= "
                f"{CFG.REVERSAL_MIN_CONFLUENCE_STRONG_TREND} confluences to fight the same higher-"
                f"timeframe evidence a continuation trade would be blocked by (has {n_confluence}: "
                f"overext={is_overextended} div={has_divergence} choch={choch_ok} climactic={is_climactic} "
                f"decel_mom={decel_mom_ok} trap={trap['is_trap']})", C.YELLOW, "WARN")
            return None
        if bigger_pool_exists and n_confluence < CFG.REVERSAL_MIN_CONFLUENCE_STRONG_TREND:
            log(f"Reject: reversal {side} swept {sweep['level']:.3f} but a bigger untapped pool sits "
                f"at {bigger_pool_level:.3f} — this may be a minor sweep on the way to the real one, "
                f"needs >= {CFG.REVERSAL_MIN_CONFLUENCE_STRONG_TREND} confluences (has {n_confluence}: "
                f"overext={is_overextended} div={has_divergence} choch={choch_ok} climactic={is_climactic} "
                f"decel_mom={decel_mom_ok} trap={trap['is_trap']})", C.YELLOW, "WARN")
            return None

        # V4.4 — "squeeze" was completely exempt from any confluence floor,
        # same as "range". All three fades above were regime="squeeze" with
        # confluence as low as 1/6. A coiling M10 range can still sit inside
        # a clear, tradeable HTF lean — that is a different situation from a
        # genuine two-sided chop, and it does not deserve the same free pass.
        # "range" is left exempt: nothing in either log implicated it.
        if regime in CFG.REVERSAL_CONFLUENCE_REGIMES and CFG.TREND_REVERSAL_NEEDS_CONFIRM:
            # V4.2 — scale the bar with trend strength (ADX).
            adx_m10_now = float(m10["adx"].iloc[-1]) if pd.notna(m10["adx"].iloc[-1]) else 0.0
            strong_by_adx = adx_m10_now > CFG.REVERSAL_STRONG_TREND_ADX
            strong_trend = strong_by_adx or fading_persistent_bias or fading_htf_majority or bigger_pool_exists
            need = (CFG.REVERSAL_MIN_CONFLUENCE_STRONG_TREND if strong_trend
                    else CFG.REVERSAL_MIN_CONFLUENCE)
            if n_confluence < need:
                why = (f"STRONG TREND, ADX={adx_m10_now:.1f}" if strong_by_adx else
                       f"PERSISTENT {streak_dir.upper()} HTF BIAS x{streak_n} refreshes" if fading_persistent_bias
                       else f"HTF MAJORITY {htf_bias}" if fading_htf_majority else
                       f"BIGGER POOL AHEAD @{bigger_pool_level:.3f}" if bigger_pool_exists else "")
                log(f"Reject: {regime} reversal needs >= {need} confluences "
                    f"{'(' + why + ') ' if why else ''}"
                    f"(has {n_confluence}: overext={is_overextended} div={has_divergence} choch={choch_ok} "
                    f"climactic={is_climactic} decel_mom={decel_mom_ok} trap={trap['is_trap']})", C.YELLOW, "WARN")
                return None

        # Section B — EXPLOSIVE regime gate. Root cause it fixes: a reversal
        # with THREE soft confirmations (overextension, RSI divergence, wick
        # rejection) still lost heavily fading a genuinely explosive, still-
        # accelerating move (ADX(M10) 38.6->43.9 and climbing, ATR(M10)
        # rising). Overextension/divergence measure DISTANCE FROM MEAN, not
        # whether the thrust has stopped, and look identical either way during
        # a real volatility spike. Confluence-counting more of the same kind
        # of evidence does not fix that — this requires a DIFFERENT kind of
        # evidence (genuine multi-bar proof of momentum decay) whenever EITHER
        # the regime-level explosive flag is set OR this specific signal's own
        # true-impulse-extension (Section C1) is already very large.
        explosive_now = bool(cache.get("explosive", False)) or local_explosive
        if explosive_now:
            decay_ok = _check_momentum_decay(m1, i, bars=CFG.EXPLOSIVE_MOMENTUM_DECAY_BARS)
            vrd = cache.get("vol_regime_detail", {})
            debug(f"EXPLOSIVE active (regime_flag={cache.get('explosive', False)} "
                  f"local_impulse_ext={impulse['extension_atr']:.2f}xATR)  "
                  f"adx={vrd.get('adx_now', 0):.1f} (slope={vrd.get('adx_slope', 0):+.1f})  "
                  f"atr_accel={vrd.get('atr_accel', 1):.2f}x  -> momentum-decay evidence: "
                  f"{'YES' if decay_ok else 'NO'}", C.CYAN)
            if not decay_ok:
                log(f"Reject: EXPLOSIVE regime — reversal needs >= {CFG.EXPLOSIVE_MOMENTUM_DECAY_BARS} "
                    f"consecutive bars of genuine momentum decay (shrinking range+ROC); overextension/"
                    f"divergence/confluence-count alone is NOT sufficient during a still-accelerating move.",
                    C.YELLOW, "WARN")
                return None

        score = score_signal_aligned(subs, side)
        signed_sum = sum(subs.values())
        directional_ok = (signed_sum > 0 and side == "buy") or (signed_sum < 0 and side == "sell")

        session_name = current_session(datetime.now())
        # V4.0g — see the expansion scorer: side-aligned, not abs().
        momentum_score = side_align(subs.get("momentum", 0.0), side)
        structure_strength = side_align(subs.get("structure", 0.0), side)
        threshold = adaptive_threshold_enhanced(CFG.SCORE_THRESHOLD_REVERSAL, regime,
                                                 session_name, momentum_score, structure_strength)

        log(f"[REV {side.upper()}] " +
            "  ".join(f"{k}={v:+.2f}" for k, v in subs.items()) +
            f"   -> score={score:.2f}  thresh={threshold:.2f}  dir_ok={directional_ok}  "
            f"regime={regime}  sess={session_name}  confluence={n_confluence}", C.MAGENTA, "SCORE")
        log(f"       Headroom: {hr['source']}  dist={hr['distance']:.3f}  "
            f"ratio={hr['atr_ratio']:.2f}xATR(M10)  travelled={travelled:.3f}  "
            f"rejection={rejection}", C.CYAN, "DEBUG")

        # V4.1: reverted to the exact V3.8 accept/reject boundary (see the
        # expansion scorer above for why). Entry frequency is unchanged.
        if not directional_ok or score < threshold:
            return None

        qfail = self._quality_gate("reversal", side, subs, htf_bias, regime)
        if qfail:
            log(f"Reject: quality gate — {qfail}", C.YELLOW, "WARN")
            return None

        # ---- V4.0h/i: structural stop, then size derived from it ----
        # V3.6c's extreme-stretch widening is preserved, but it now widens a
        # structural distance and the LOT shrinks to match, so a wider stop no
        # longer silently means a bigger loss.
        spread_dist = self.mt5c.spread_points() * self.mt5c.point
        # V4.1: the ATR-relative spread gate from V4.0 was a NEW reject path
        # that did not exist in V3.8 — removed per instruction (no frequency
        # changes). Spread is still measured and folded into the stop below.
        sstop = structural_stop_distance(side, px_now, m1, a1, atr_m10, spread_dist)
        sl_dist = sstop["distance"]
        if extreme_stretch:
            widened = sl_dist * CFG.EXTREME_STRETCH_SL_WIDEN_MULT
            log(f"EXTREME STRETCH: dist_ema21={dist_ema21:.2f} > {CFG.EXTREME_STRETCH_MULT}x normal overextended "
                f"trigger ({CFG.EXTREME_STRETCH_MULT * 1.5 * atr_m10:.2f}) — widening structural SL "
                f"{sl_dist:.3f} -> {widened:.3f} to survive a violent snap-back (lot shrinks to match).",
                C.CYAN, "DEBUG")
            sl_dist = widened
        lot = position_size_for_risk(self.mt5c, risk_target_now(self.mt5c), sl_dist)
        sl_usd_dyn = price_distance_to_usd(self.mt5c, sl_dist, lot)
        debug(f"Stop(V4.0h): {sstop['source']}@{sstop['anchor']:.3f} -> dist={sl_dist:.3f} "
              f"{sstop['clamp']} lot={lot} risk=${sl_usd_dyn:.2f}", C.CYAN)
        min_safe_distance = max(sl_dist * CFG.MIN_SAFE_SL_FRAC, spread_dist + atr_m10 * CFG.MIN_SAFE_ATR_FRAC)

        if hr["distance"] < min_safe_distance:
            log(f"Reject: obstacle too close (dist={hr['distance']:.2f} < min_safe={min_safe_distance:.2f})", C.YELLOW, "WARN")
            return None

        # Section C1: anti-late gate uses the TRUE impulse-origin extension
        # (computed above), not distance from the trigger bar's own close.
        if impulse["extension_atr"] > CFG.MAX_IMPULSE_EXTENSION_ATR:
            log(f"Reject: anti-late reversal (true impulse extension {impulse['extension_atr']:.2f}xATR from "
                f"origin={impulse['origin_price']} > {CFG.MAX_IMPULSE_EXTENSION_ATR}xATR)", C.YELLOW, "WARN")
            return None

        # ---- V4.0j: R-ANCHORED TARGET (see the expansion scorer) ----
        rr = hr["distance"] / max(sl_dist, 1e-9)
        if hr["atr_ratio"] < CFG.HEADROOM_ATR_FLOOR:
            log(f"Reject: reversal headroom too shallow vs volatility  atr_ratio={hr['atr_ratio']:.2f} "
                f"(need {CFG.HEADROOM_ATR_FLOOR})  obstacle={hr['source']}", C.YELLOW, "WARN")
            return None
        plan = r_anchored_target(side, px_now, proj_target, sl_dist, hr["distance"], a1,
                                 CFG.MIN_RR_REVERSAL)
        if not plan["ok"]:
            log(f"Reject: R-anchored reversal target unreachable — only {plan['usable_rr']:.2f}R of clean "
                f"room to {hr['source']} after buffer, need {plan['need_rr']:.2f}R.", C.YELLOW, "WARN")
            return None
        proj_target = plan["target"]
        debug(f"Target(V4.0j): {proj_target:.3f}  planned={plan['rr']:.2f}R  "
              f"room={plan['usable_rr']:.2f}R  obstacle={hr['source']}", C.CYAN)

        # Priority 8: debounce marginal single-bar threshold crossings. A
        # STRONG pass (clears threshold by a wide margin) fires immediately —
        # only a marginal pass needs to have shown up as a plausible candidate
        # on the immediately preceding bar too. Adds at most 1 bar of latency,
        # and only for borderline reads, not strong ones.
        if CFG.DEBOUNCE_ENABLED:
            margin = score - threshold
            prev = self._last_eval.get("reversal")
            marker = {"side": side, "score": score, "threshold": threshold, "bar_idx": i}
            if margin < CFG.DEBOUNCE_MARGIN_STRONG:
                confirmed_by_prev = bool(prev and prev["side"] == side and (i - prev["bar_idx"]) <= CFG.DEBOUNCE_MAX_BAR_GAP
                                         and prev["score"] >= prev["threshold"] * CFG.DEBOUNCE_PREV_MIN_FRAC)
                self._last_eval["reversal"] = marker
                if not confirmed_by_prev:
                    log(f"Reject: debounce — marginal pass (margin={margin:+.2f}) not echoed on prior bar", C.YELLOW, "WARN")
                    return None
            else:
                self._last_eval["reversal"] = marker

        return Signal(side=side, kind="reversal", score=score, subs=subs,
                      origin_price=origin, origin_time=bar["time"],
                      trigger_bar_idx=i, exhaustion_target=proj_target,
                      reason=f"sweep+rejection+{plan['rr']:.1f}R",
                      sl_dist=sl_dist, sl_anchor_note=f"{sstop['source']}@{sstop['anchor']:.3f}{sstop['clamp']}",
                      lot=lot, planned_rr=plan["rr"], entry_ref=px_now,
                      sl_usd=sl_usd_dyn, n_confirmations=n_confluence,
                      regime_at_signal=regime, explosive_flag=explosive_now,
                      impulse_extension_atr=impulse["extension_atr"], local_explosive=local_explosive,
                      trig_kind="sweep", trig_rng_atr=float(rng / a1) if a1 else 0.0,
                      trig_body_pct=float(abs(bar["close"] - bar["open"]) / rng) if rng > 0 else 0.0,
                      adx_m10=float(m10["adx"].iloc[-1]) if pd.notna(m10["adx"].iloc[-1]) else 0.0,
                      ctx=dict(v5_capture_ctx(cache, st_m1, st_m10, htf_bias),
                               flags={"sig_liq": bool(v7_sigl), "overext": bool(is_overextended), "div": bool(has_divergence),
                                      "choch": bool(choch_ok), "climactic": bool(is_climactic),
                                      "decel": bool(decel_mom_ok), "trap": bool(trap["is_trap"]),
                                      "vol": bool(vol_absorb)},
                               vf=vf_brief(vf_rev)))

    def _projection_target(self, m1: pd.DataFrame, side: str, reversal: bool = False) -> float:
        n = len(m1)
        window = m1.iloc[max(0, n-60):n]
        hi = window["high"].max()
        lo = window["low"].min()
        rng = hi - lo
        px = m1["close"].iloc[-2]
        atr_m10 = self.structure_cache["m10"]["atr"].iloc[-1]
        cone   = atr_m10 * math.sqrt(15)
        if side == "buy":
            tgt_fib  = px + rng * 0.618
            tgt_cone = px + cone
            return min(tgt_fib, tgt_cone) if not reversal else px + 0.5*rng
        else:
            tgt_fib  = px - rng * 0.618
            tgt_cone = px - cone
            return max(tgt_fib, tgt_cone) if not reversal else px - 0.5*rng


class SignalVettor:
    """Section D — the Signal Vettor: ONE thorough, rich pre-send vetting
    pass, replacing the lighter V4.0 Arbiter entirely. Sits between
    analyzer.detect() and executor.place_batch() — the last checkpoint before
    money is committed, so it is deliberately the richest single piece of
    analysis in the bot. Reuses structure_cache throughout; nothing here
    re-fetches bars or ticks. Debounce (Section A5) is handled upstream inside
    the Analyzer's scorers and is NOT duplicated here — this class only reads
    the resulting Signal.

    Evaluates, per side (D.1-D.8): recent price-action shape + spread
    stability, a 20-candle regression channel, a bootstrap future-path
    projection, multi-timeframe RSI + its rate of change, fresh order-flow,
    a footprint-style absorption proxy, structural-zone proximity, and
    ADX/BB-bandwidth/ATR-expansion context — combined into one side-aligned
    "support" score. The EXPLOSIVE flag / true-impulse-extension (D.9) raise
    how much support is required rather than adding a separate gate.

    CONFIRM if support clears the (possibly explosive-raised) bar. FLIP only
    if the OPPOSITE side beats the original by a real margin AND
    independently re-clears its own full scorer (never a single-factor flip).
    DROP only if neither side is genuinely supported.
    """

    def __init__(self, mt5c: MT5Client):
        self.mt5c = mt5c

    # ---- D.1-D.8: one side's full evidence report -------------------------
    def _score_side(self, side: str, sig: Signal, cache: Dict[str, Any]) -> Dict[str, Any]:
        m1, m10 = cache["m1"], cache["m10"]
        price = self.mt5c.current_price(side)
        atr_m1 = float(m1["atr"].iloc[-1]) if pd.notna(m1["atr"].iloc[-1]) else 0.0

        subs: Dict[str, float] = {}

        # D.1 — price action at the signal (last 1-3 closed bars) + spread stability
        last_bars = m1.iloc[-4:-1]
        if not last_bars.empty and atr_m1 > 0:
            avg_body = (last_bars["close"] - last_bars["open"]).mean()
            subs["price_action"] = float(np.tanh(avg_body / atr_m1)) * (1 if side == "buy" else -1)
        else:
            subs["price_action"] = 0.0
        sp = self.mt5c.spread_points()
        confidence_mult = CFG.VETTOR_SPREAD_CONF_PENALTY if sp > CFG.SPREAD_MAX_POINTS * 0.6 else 1.0

        # D.2 — last N closed M1 candles: linear-regression channel
        closes = m1["close"].iloc[-(CFG.VETTOR_REGRESSION_LOOKBACK + 1):-1]
        chan = linear_regression_channel(closes)
        slope_atr = (chan["slope"] / atr_m1) if atr_m1 > 0 else 0.0
        dist_center_atr = ((price - chan["center_last"]) / atr_m1) if atr_m1 > 0 else 0.0
        # V4.0s — the channel sub-score is built from a TREND term (slope) and
        # a MEAN-REVERSION term (distance from the channel centre). V3.8
        # weighted them 0.6/0.4 for every signal, so the trend term dominated
        # and the Vettor structurally opposed the reversal engine it was
        # supposed to be vetting. The 21-Sep log shows the consequence
        # directly: at 14:51 a REVERSAL SELL with 4/6 confluences and
        # score 0.45 was DROPPED at support=+0.03 (channel=-0.59,
        # projection=-0.90), and one bar later a REVERSAL BUY with only 2/6
        # confluences and a LOWER score of 0.43 was CONFIRMED at support=+0.41
        # — and lost the full stop. The sell was the correct read.
        # Weighting is now kind-aware: an expansion is judged mostly on slope,
        # a reversal mostly on how stretched price is from the centre.
        slope_w = (CFG.VETTOR_CHANNEL_SLOPE_W_EXPANSION if sig.kind == "expansion"
                   else CFG.VETTOR_CHANNEL_SLOPE_W_REVERSAL)
        rev_w = 1.0 - slope_w
        subs["channel"] = (float(np.tanh(slope_atr * 3.0)) * (1 if side == "buy" else -1) * slope_w +
                          float(np.tanh(-dist_center_atr * 0.5)) * (1 if side == "buy" else -1) * rev_w)

        # D.3 — bootstrap future-path projection over the same window
        proj = bootstrap_path_projection(closes, CFG.VETTOR_BOOTSTRAP_HORIZON, CFG.VETTOR_BOOTSTRAP_SAMPLES)
        proj_dir = proj["median"] - proj["last"]
        # V4.0s — the bootstrap projection is a straight extrapolation of
        # recent drift, so it is trend-following too and will always disagree
        # with a fade. For a reversal its weight is halved: it remains a real
        # warning when the projection is violently opposed, but it can no
        # longer outvote genuine exhaustion evidence on its own.
        proj_score = float(np.tanh(proj_dir / max(atr_m1, 1e-9))) * (1 if side == "buy" else -1)
        subs["projection"] = proj_score * (1.0 if sig.kind == "expansion" else 0.5)

        # D.4 — RSI on M1 and M10, plus RSI's own rate of change
        r1 = m1["rsi"].iloc[-2] if pd.notna(m1["rsi"].iloc[-2]) else 50.0
        r1_prev = m1["rsi"].iloc[-6] if len(m1) > 6 and pd.notna(m1["rsi"].iloc[-6]) else r1
        r10 = m10["rsi"].iloc[-1] if pd.notna(m10["rsi"].iloc[-1]) else 50.0
        rsi_roc = r1 - r1_prev
        if side == "buy":
            rsi_score = (np.tanh((50 - r1) / 25.0) * 0.5 + np.tanh((50 - r10) / 25.0) * 0.3 +
                        np.tanh(rsi_roc / 10.0) * 0.2)
        else:
            rsi_score = (np.tanh((r1 - 50) / 25.0) * 0.5 + np.tanh((r10 - 50) / 25.0) * 0.3 +
                        np.tanh(-rsi_roc / 10.0) * 0.2)
        subs["rsi_mtf"] = float(rsi_score)

        # D.5 — order-flow over the freshest closed bars
        lb = CFG.VETTOR_OF_LOOKBACK_BARS
        recent = m1.iloc[max(0, len(m1) - 1 - lb):len(m1) - 1] if "delta" in m1.columns else m1.iloc[0:0]
        of_sum = float(recent["delta"].sum()) if not recent.empty else 0.0
        avg_delta = m1["delta"].iloc[-50:-1].abs().mean() if len(m1) > 50 and "delta" in m1.columns else 50.0
        if pd.isna(avg_delta) or avg_delta == 0: avg_delta = 50.0
        subs["orderflow"] = float(np.tanh(of_sum / avg_delta)) * (1 if side == "buy" else -1)

        # D.6 — footprint-style absorption proxy
        fp = footprint_absorption_score(m1, side, lookback=10)
        subs["footprint"] = fp if sig.kind == "reversal" else -fp

        # D.7 — structural zone proximity (supply/demand, EQH/EQL, PDH/PDL,
        # EMA200, VWAP — all already aggregated via compute_headroom)
        zscore, zsummary = zone_proximity_score(side, price, m10, cache)
        subs["zone"] = zscore

        # D.8 — other already-computed indicators: ADX, BB bandwidth, ATR expansion
        adx_now = m10["adx"].iloc[-1] if "adx" in m10.columns and pd.notna(m10["adx"].iloc[-1]) else 0.0
        bw_series = m10["bb_bw"].dropna() if "bb_bw" in m10.columns else pd.Series(dtype=float)
        bw_pct = float(bw_series.rank(pct=True).iloc[-1]) if len(bw_series) > 20 else 0.5
        if sig.kind == "expansion":
            other = np.tanh((adx_now - 20) / 15.0) * 0.6 + np.tanh((bw_pct - 0.5) * 2) * 0.4
            # V4.0f — SIGN FIX. ADX and bandwidth are NON-directional: high
            # ADX means "a trend exists", not "price is going up". V3.8
            # multiplied this magnitude by the side sign inside the Vettor,
            # whose sub-scores are already in supports-side space, so trend
            # strength counted AGAINST every sell expansion and FOR every buy
            # expansion. A structural buy bias, entirely artificial.
            subs["other"] = float(other)
        else:
            other = np.tanh((20 - adx_now) / 15.0) * 0.4 + np.tanh((0.5 - bw_pct) * 2) * 0.6
            subs["other"] = float(other)

        support = sum(subs.get(k, 0.0) * w for k, w in CFG.VETTOR_WEIGHTS.items()) * confidence_mult

        return {
            "subs": subs, "support": float(support), "confidence_mult": confidence_mult,
            "channel_slope_atr": slope_atr, "dist_center_atr": dist_center_atr,
            "proj_median": proj["median"], "proj_p25": proj["p25"], "proj_p75": proj["p75"],
            "rsi_m1": r1, "rsi_m10": r10, "rsi_roc": rsi_roc,
            "zone_summary": zsummary, "adx_now": adx_now, "bw_pct": bw_pct,
        }

    # ---- D.9 + DECISION ----------------------------------------------------
    def evaluate(self, sig: Signal, analyzer: "Analyzer") -> Tuple[str, Optional[Signal], str, Dict[str, Any]]:
        cache = analyzer.structure_cache
        if not cache or "m1" not in cache or "m10" not in cache:
            return "CONFIRMED", sig, "vettor: no fresh structure cache, firing as originally scored", {}
        m1, m10 = cache["m1"], cache["m10"]
        if m1 is None or m10 is None or len(m1) < CFG.VETTOR_REGRESSION_LOOKBACK + 5:
            return "CONFIRMED", sig, "vettor: not enough M1 history for a full vet, firing as originally scored", {}

        side = sig.side
        # D.9 — explosive-regime / true-impulse-extension severity: raises the
        # bar rather than adding a separate gate.
        explosive_now = bool(cache.get("explosive", False)) or bool(getattr(sig, "local_explosive", False))
        base_confirm_min = CFG.VETTOR_CONFIRM_MIN + (CFG.VETTOR_EXPLOSIVE_EXTRA_STRICT if explosive_now else 0.0)

        report = self._score_side(side, sig, cache)
        support = report["support"]

        # V3.6a: severe trajectory-conflict tripwire. Deliberately narrow —
        # BOTH the 20-bar regression channel AND the bootstrap projection
        # must be SEVERELY against the trade (not just mildly, which is
        # normal noise seen even in winning setups) before this adds anything.
        conflict_penalty = 0.0
        ch = report["subs"].get("channel", 0.0)
        pj = report["subs"].get("projection", 0.0)
        if ch <= CFG.VETTOR_SEVERE_CONFLICT_THRESH and pj <= CFG.VETTOR_SEVERE_CONFLICT_THRESH:
            conflict_penalty = CFG.VETTOR_SEVERE_CONFLICT_PENALTY
        confirm_min = base_confirm_min + conflict_penalty

        factors_str = "  ".join(f"{k}={v:+.2f}" for k, v in report["subs"].items())
        log(f"Vettor[{sig.kind.upper()} {side.upper()}]: {factors_str}  -> support={support:+.2f} "
            f"(need >= {confirm_min:+.2f}{' [EXPLOSIVE]' if explosive_now else ''}"
            f"{' [SEVERE CHANNEL/PROJECTION CONFLICT +' + f'{conflict_penalty:.2f}]' if conflict_penalty else ''})  "
            f"conf_mult={report['confidence_mult']:.2f}", C.CYAN, "DEBUG")
        log(f"       channel_slope={report['channel_slope_atr']:+.2f}xATR/bar  "
            f"dist_center={report['dist_center_atr']:+.2f}xATR  "
            f"proj(median/p25/p75)={report['proj_median']:.3f}/{report['proj_p25']:.3f}/{report['proj_p75']:.3f}  "
            f"rsi(M1/M10/roc)={report['rsi_m1']:.1f}/{report['rsi_m10']:.1f}/{report['rsi_roc']:+.1f}  "
            f"zones: {report['zone_summary']}", C.CYAN, "DEBUG")

        if support >= confirm_min:
            note = f"vettor CONFIRMED {sig.kind} {side}: support={support:+.2f} >= {confirm_min:+.2f}"
            return "CONFIRMED", sig, note, report

        # Thesis under question. Weigh the OPPOSITE side using the SAME rich
        # report (D.1-D.8) before ever considering a flip -- never on a
        # single noisy factor.
        opp_side = "sell" if side == "buy" else "buy"
        opp_report = self._score_side(opp_side, sig, cache)
        opp_support = opp_report["support"]
        opp_ch = opp_report["subs"].get("channel", 0.0)
        opp_pj = opp_report["subs"].get("projection", 0.0)
        opp_conflict_penalty = CFG.VETTOR_SEVERE_CONFLICT_PENALTY if (
            opp_ch <= CFG.VETTOR_SEVERE_CONFLICT_THRESH and opp_pj <= CFG.VETTOR_SEVERE_CONFLICT_THRESH) else 0.0
        # V4.0t: the flip surcharge is applied BEFORE logging so the bar the
        # opposite side actually has to clear is the one printed.
        opp_confirm_min = base_confirm_min + opp_conflict_penalty + CFG.VETTOR_FLIP_EXTRA_STRICT
        log(f"Vettor[opp-check {opp_side.upper()}]: support={opp_support:+.2f} (need >= {opp_confirm_min:+.2f}, "
            f"margin needed over original >= {CFG.VETTOR_FLIP_MARGIN:+.2f})", C.CYAN, "DEBUG")

        # V4.0t — a flip is the bot overruling its own primary read, so it is
        # held to a strictly higher bar than a plain confirm. In the 21-Sep
        # log the flip machinery is exactly how a 2/6-confluence counter-idea
        # reached the market one bar after the 4/6-confluence original was
        # dropped.
        if (opp_support - support) >= CFG.VETTOR_FLIP_MARGIN and opp_support >= opp_confirm_min:
            if sig.kind == "reversal":
                flipped = analyzer._score_reversal(opp_side, m1, m10, cache.get("st_m1"), cache.get("st_m10"),
                                                   cache.get("htf_bias", {}), cache.get("regime"), cache)
            else:
                fresh = analyzer._try_expansion(m1, m10, cache.get("st_m1"), cache.get("st_m10"),
                                                cache.get("htf_bias", {}), cache.get("regime"), cache)
                flipped = fresh if (fresh is not None and fresh.side == opp_side) else None
            if flipped is not None:
                note = (f"vettor FLIPPED {side}->{opp_side}: support {support:+.2f}->{opp_support:+.2f} "
                        f"(margin {opp_support - support:+.2f} >= {CFG.VETTOR_FLIP_MARGIN:+.2f}); "
                        f"opposite side independently cleared its own gate (score={flipped.score:.2f})")
                log(f"Vettor: FLIPPED {sig.kind.upper()} {side.upper()} -> {opp_side.upper()} — {note}",
                    C.YELLOW, "SIGNAL")
                flipped.vettor_note = note
                return "FLIPPED", flipped, note, report

        note = (f"vettor DROPPED {sig.kind} {side}: support={support:+.2f} < {confirm_min:+.2f}"
                f"{' (EXPLOSIVE — held to a stricter bar)' if explosive_now else ''}; "
                f"opposite side ({opp_side}, support={opp_support:+.2f}) did not independently qualify either")
        log(f"Vettor: DROPPED {sig.kind.upper()} {side.upper()} — {note}", C.YELLOW, "WARN")
        return "DROPPED", None, note, report


# ============================================================================
# V5.0 — SENTINEL LAYER
# ----------------------------------------------------------------------------
# Everything below is NEW in V5.0. Design rules for this layer:
#   * Entry-side only. Nothing here ever closes, modifies or second-guesses an
#     open trade — "closed only by SL or target" (V4.1 instruction) still holds.
#   * Every decision is a pure function of explicit inputs, so it can be unit
#     tested offline (python <this file> --selftest) and replayed against logs.
#   * Every block carries a CODE. Every blocked/cancelled setup is followed by a
#     SHADOW tracker that records what it WOULD have done, so each gate is
#     audited by its own counterfactual instead of by 2-3 anecdotes.
# ============================================================================
def v5_vote(bias: Optional[str]) -> int:
    return 1 if bias == "bullish" else (-1 if bias == "bearish" else 0)


def v5_capture_ctx(cache: Dict[str, Any], st_m1: Optional[Dict[str, Any]],
                   st_m10: Optional[Dict[str, Any]], htf_bias: Optional[Dict[Any, str]]) -> Dict[str, Any]:
    """Snapshot the multi-timeframe structure at signal time (strings only, so
    it is JSON-safe and can be journaled / replayed)."""
    st_m3 = (cache or {}).get("st_m3") or {}
    return {
        "m1":  str((st_m1 or {}).get("bias", "neutral")),
        "m3":  str(st_m3.get("bias", "neutral")),
        "m10": str((st_m10 or {}).get("bias", "neutral")),
        "htf": {str(k): str(v) for k, v in (htf_bias or {}).items()},
        "idb": round(float(((cache or {}).get("v7_idb") or {}).get("score", 0.0)), 3),
    }


def risk_target_now(mt5c: "MT5Client") -> float:
    """V5.0 — risk target as a fraction of live equity, clamped. A fixed $13 on
    a ~$100 account was 13% per trade; the 0.01-lot floor then pushed several
    realised losses to $13-16. This keeps the target proportional to equity."""
    try:
        eq = mt5c.get_equity() if hasattr(mt5c, "get_equity") else mt5c.get_balance()
    except Exception:
        eq = 0.0
    if not eq or eq <= 0:
        return CFG.RISK_PER_TRADE_USD
    tgt = eq * CFG.V5_RISK_PCT_EQUITY / 100.0
    return float(max(CFG.V5_RISK_MIN_USD, min(CFG.RISK_PER_TRADE_USD, tgt)))


@dataclass
class V5Decision:
    ok: bool = True
    codes: List[str] = field(default_factory=list)
    detail: List[str] = field(default_factory=list)
    grade: str = "B"
    points: int = 0
    net_rr: float = 0.0
    cost_r: float = 0.0

    def summary(self) -> str:
        return ("PASS" if self.ok else "BLOCK[" + ",".join(self.codes) + "]") + \
               f" grade={self.grade} pts={self.points} net_rr={self.net_rr:+.2f} cost={self.cost_r:.2f}R" + \
               ((" | " + "; ".join(self.detail)) if self.detail else "")


def v5_grade(f: Dict[str, Any]) -> Tuple[str, int]:
    """Transparent A/B grade from NON-saturated features only. (The V4.5 score
    had a win/loss AUC of ~0.55 on the Mon-Thu logs: winners averaged 0.578,
    losers 0.581. Its inputs saturate at +/-1.00, so it cannot rank setups.)
    Grade A is only *required* in elevated-caution states (after losses)."""
    side = 1 if f.get("side") == "buy" else -1
    pts = 0
    adx = float(f.get("adx") or 0.0)
    pts += 2 if adx >= CFG.V5_GRADE_ADX_STRONG else (1 if adx >= CFG.V5_GRADE_ADX_OK else 0)
    ctx = f.get("ctx") or {}
    m3, m10 = v5_vote(ctx.get("m3")), v5_vote(ctx.get("m10"))
    htf = ctx.get("htf") or {}
    htf_net = sum(v5_vote(v) for v in htf.values())
    htf_sign = (htf_net > 0) - (htf_net < 0)
    pts += 1 if m10 * side > 0 else (-1 if m10 * side < 0 else 0)
    pts += -1 if m3 * side < 0 else 0
    pts += 1 if htf_sign * side > 0 else (-1 if htf_sign * side < 0 else 0)
    if f.get("kind") == "expansion":
        pts += 1 if f.get("trig_kind") in ("displacement", "coiled-spring") else 0
    else:
        fl = f.get("flags") or {}
        pts += 1 if (fl.get("choch") and (fl.get("trap") or fl.get("decel"))) else 0
        pts += 1 if fl.get("vol") else 0
    pts += 1 if float(f.get("net_rr", 0.0)) >= CFG.V5_GRADE_NET_RR else 0
    pts -= 1 if float(f.get("ext_atr", 0.0)) > CFG.V5_GRADE_MAX_EXT_ATR else 0
    return ("A" if pts >= CFG.V5_GRADE_A_MIN_POINTS else "B"), pts


def v5_evaluate_features(f: Dict[str, Any]) -> V5Decision:
    """Pure STATIC gate set. `f` keys: kind, side, trig_kind, rng_atr, body,
    regime, adx, ctx{m1,m3,m10,htf}, flags{choch,decel,...}, planned_rr,
    sl_dist, spread_px, risk_usd, equity, ext_atr.

    Each gate maps to a loss class evidenced in the 05-08 Oct V4.5 logs; the
    evidence for each is in the V5.0 header. All can be switched off in CFG."""
    d = V5Decision()
    side = 1 if f.get("side") == "buy" else -1
    kind = f.get("kind")
    ctx = f.get("ctx") or {}

    # --- cost-aware net R:R (also re-run at fire time by the confirm manager)
    sl_dist = max(float(f.get("sl_dist") or 0.0), 1e-9)
    cost_px = float(f.get("spread_px") or 0.0) + CFG.V5_SLIPPAGE_ALLOW_PX
    d.cost_r = cost_px / sl_dist
    d.net_rr = float(f.get("planned_rr") or 0.0) - d.cost_r
    vfx = f.get("vf")
    vol_raw_ok = bool(vfx and vfx.get("ok"))
    vol_measured_ok = bool(vol_raw_ok and not vfx.get("tie_break"))
    vol_tie_ok = bool(vol_raw_ok and vfx.get("tie_break"))   # aligned but unmeasured/trust-poor flow
    vol_ok = vol_measured_ok                                  # "measured" for waivers/releases/quality shortcuts
    vol_strong = bool(vfx and vfx.get("strong") and not vfx.get("tie_break"))
    vol_primary = bool(vol_ok and f.get("trig_kind") in ("vol-surge", "vol-zone"))   # volume IS the setup
    vol_strong = vol_strong or vol_primary
    min_net = ((CFG.V6_MIN_NET_RR_STRONG if vol_strong else CFG.V6_MIN_NET_RR)
               if CFG.V6_ENABLED else CFG.V5_MIN_NET_RR)

    # V6/V7 — require directional volume evidence in the entry region.
    # Missing/opposed/unusable flow blocks; aligned-but-unmeasured flow (quote/trust-poor but
    # clearly on-side and not opposing, as determined by vf_evaluate) may pass as weak evidence,
    # but never counts as strong/measured for waivers or VOLUME_RELEASE.
    if CFG.V6_ENABLED and vfx is not None and (not vol_raw_ok) and not vfx.get("veto"):
        d.codes.append("VOL_NO_CONFIRM")
        d.detail.append("no supportive volume confirmation in the entry region: " +
                        ("; ".join(vfx.get("reasons") or []) or "n/a"))
    if CFG.V6_ENABLED and vfx is not None and vfx.get("veto"):
        d.codes.append("VOL_OPPOSED")
        d.detail.append("net buyer/seller flow opposes the trade: " + ("; ".join(vfx.get("reasons") or []) or "opposing push"))

    if CFG.V5_GATE_TRIGGER_QUALITY and kind == "expansion" and f.get("trig_kind") == "momentum-BOS" and not vol_ok:
        rng_atr = float(f.get("rng_atr") or 0.0)
        body = float(f.get("body") or 0.0)
        if rng_atr < CFG.V5_ALT_TRIG_MIN_RNG_ATR or body < CFG.V5_ALT_TRIG_MIN_BODY:
            d.codes.append("TRIGGER_QUALITY")
            d.detail.append(f"momentum-BOS trigger bar is not displacement (range={rng_atr:.2f}xATR "
                            f"need>={CFG.V5_ALT_TRIG_MIN_RNG_ATR:.2f}, body={body*100:.0f}% "
                            f"need>={CFG.V5_ALT_TRIG_MIN_BODY*100:.0f}%)")

    if CFG.V5_GATE_RANGE_BREAKOUT and kind == "expansion" and f.get("regime") == "range" and not vol_ok:
        d.codes.append("RANGE_BREAKOUT")
        d.detail.append("expansion/breakout in a 'range' regime — breakouts in chop are fake-outs")

    if CFG.V5_GATE_LTF_OPPOSITION and kind == "expansion" and not vol_strong:
        if v5_vote(ctx.get("m1")) * side < 0 and v5_vote(ctx.get("m3")) * side < 0:
            d.codes.append("LTF_OPPOSITION")
            d.detail.append(f"continuation entry while BOTH M1({ctx.get('m1')}) and M3({ctx.get('m3')}) "
                            f"structure point the other way")

    if CFG.V5_GATE_REV_NEEDS_SHIFT and kind == "reversal":
        fl = f.get("flags") or {}
        if not (fl.get("choch") or fl.get("decel") or fl.get("vol") or vol_ok):
            d.codes.append("REV_NO_STRUCTURE_SHIFT")
            d.detail.append("reversal has neither an M1 CHoCH nor measured deceleration — "
                            "overextension/divergence/climax/trap only measure distance from the mean")

    if CFG.V5_GATE_NET_RR and d.net_rr < min_net:
        d.codes.append("NET_RR")
        d.detail.append(f"planned {float(f.get('planned_rr') or 0):.2f}R - cost {d.cost_r:.2f}R = "
                        f"{d.net_rr:+.2f}R net < {min_net:.2f}R")

    eq = float(f.get("equity") or 0.0)
    risk_usd = float(f.get("risk_usd") or 0.0)
    if CFG.V5_GATE_RISK_CAP and eq > 0 and risk_usd > eq * CFG.V5_MAX_RISK_PCT_EQUITY / 100.0:
        d.codes.append("RISK_CAP")
        d.detail.append(f"realised risk ${risk_usd:.2f} > {CFG.V5_MAX_RISK_PCT_EQUITY:.0f}% of equity "
                        f"${eq:.2f} (0.01-lot floor binding on a wide stop)")

    if CFG.V7_IDB_ENABLED:
        x = side * float(f.get("idb") or 0.0)
        fl_ = f.get("flags") or {}
        if x <= -CFG.V7_IDB_STRONG:
            if kind == "expansion":
                d.codes.append("COUNTER_BIAS")
                d.detail.append(f"continuation entry fights a strong intraday bias ({float(f.get('idb') or 0):+.2f})")
            elif not (fl_.get("choch") and fl_.get("sig_liq")):
                d.codes.append("COUNTER_BIAS")
                d.detail.append(f"counter-trend reversal fights a strong intraday bias ({float(f.get('idb') or 0):+.2f}) "
                                "without CHoCH AND a significant-liquidity sweep")
            elif CFG.V6_ENABLED and vfx is not None and (vfx.get("tie_break") or (not vfx.get("ok")) or vfx.get("veto") or (float(vfx.get("score") or 0.0) < 0.0)):
                d.codes.append("COUNTER_BIAS")
                d.detail.append(f"counter-trend reversal against strong intraday bias ({float(f.get('idb') or 0):+.2f}) "
                                "lacks measured supportive flow")
        elif x <= -CFG.V7_IDB_MILD and kind == "reversal":
            if CFG.V6_ENABLED and vfx is not None and (vfx.get("veto") or float(vfx.get("score") or 0.0) < -0.05):
                d.codes.append("COUNTER_FLOW")
                d.detail.append(f"reversal leans against intraday bias ({float(f.get('idb') or 0):+.2f}) while flow opposes")
            elif CFG.V6_ENABLED and vfx is not None and vfx.get("tie_break") and not (fl_.get("choch") or fl_.get("decel") or fl_.get("sig_liq")):
                d.codes.append("COUNTER_FLOW")
                d.detail.append(f"reversal leans against intraday bias ({float(f.get('idb') or 0):+.2f}) without measured flow or structural confirmation")
            elif CFG.V6_ENABLED and vfx is not None and (not vfx.get("ok")) and not (fl_.get("choch") or fl_.get("decel")):
                d.codes.append("COUNTER_FLOW")
                d.detail.append(f"reversal leans against intraday bias ({float(f.get('idb') or 0):+.2f}) without supportive flow or CHoCH/deceleration confirmation")
    d.grade, d.points = v5_grade(dict(f, net_rr=d.net_rr))
    d.ok = not d.codes
    return d


class V5Guard:
    """Loss-memory / tilt guard. ENTRY-SIDE ONLY (reintroduces, as an explicit
    switchable option, the loss-streak caution V4.1 removed — see header).
    State machine:
      * a loss on side X  -> for SAMESIDE_MIN minutes, a new X entry must be Grade A
      * 2 consecutive losses -> LOCK for LOCK_MIN minutes (3+ -> LOCK_MIN_3PLUS)
      * after a lock expires, Grade A only until the next WIN (probation)
      * day P&L <= -DAILY_HALT_PCT of day-start equity -> halt for the day
    """
    def __init__(self):
        self.consec_losses = 0
        self.lock_until: Optional[datetime] = None
        self.probation = False
        self.last_loss: Dict[str, datetime] = {}

    def on_close(self, side: str, pnl: float, when: datetime):
        if pnl < 0:
            self.consec_losses += 1
            self.last_loss[side] = when
            if self.consec_losses >= CFG.V5_LOCK_AFTER_LOSSES:
                mins = CFG.V5_LOCK_MIN if self.consec_losses == CFG.V5_LOCK_AFTER_LOSSES else CFG.V5_LOCK_MIN_3PLUS
                self.lock_until = when + timedelta(minutes=mins)
                self.probation = True
        elif pnl > 0:
            self.consec_losses = 0
            self.lock_until = None
            self.probation = False

    def escalation(self, side: str, now: datetime) -> float:
        """V6.0 — loss memory WITHOUT lock-outs: every consecutive loss raises the
        volume score the next entry must clear (and a same-side repeat raises it a
        little more). The bot never stops trading; it just asks for better volume."""
        if not CFG.V6_ENABLED:
            return 0.0
        # V6.2: loss memory EXPIRES. A bot that is not trading cannot win, so a streak that only a
        # win could clear kept the volume bar raised all day. Only losses in the last
        # V6_ESCALATE_DECAY_MIN minutes count.
        last_any = max(self.last_loss.values()) if self.last_loss else None
        if last_any is None or (now - last_any) > timedelta(minutes=CFG.V6_ESCALATE_DECAY_MIN):
            return 0.0
        add = min(CFG.V6_ESCALATE_MAX, CFG.V6_ESCALATE_PER_LOSS * self.consec_losses)
        ll = self.last_loss.get(side)
        if ll is not None and (now - ll) < timedelta(minutes=CFG.V5_SAMESIDE_MIN):
            add += CFG.V6_ESCALATE_SAMESIDE
        return float(add)

    def check(self, side: str, grade: str, now: datetime) -> Optional[str]:
        if not CFG.V5_GUARD_ENABLED or CFG.V6_ENABLED:
            return None      # V6.0: no lock-outs of any kind (see escalation())
        if self.lock_until is not None and now < self.lock_until:
            left = (self.lock_until - now).total_seconds() / 60.0
            return f"TILT_LOCK: {self.consec_losses} consecutive losses, {left:.0f} min of lock left"
        ll = self.last_loss.get(side)
        if ll is not None and (now - ll) < timedelta(minutes=CFG.V5_SAMESIDE_MIN) and grade != "A":
            return (f"SAME_SIDE_AFTER_LOSS: last {side} loss {(now - ll).total_seconds()/60:.0f} min ago "
                    f"— a repeat attempt must be Grade A (this is {grade})")
        if CFG.V5_PROBATION and self.probation and grade != "A":
            return f"PROBATION: after a loss streak only Grade A until the next win (this is {grade})"
        return None

    @staticmethod
    def daily_halt(balance: float, day_start: float) -> bool:
        if not CFG.V5_GUARD_ENABLED or day_start <= 0 or CFG.V6_ENABLED or CFG.V5_DAILY_HALT_PCT is None:
            return False     # V6.0: the daily halt no longer exists
        return (balance - day_start) <= -day_start * CFG.V5_DAILY_HALT_PCT / 100.0


# ----------------------------------------------------------------------------
# Retest-Confirm entry (the V5 evolution of V4.5 Arm & Watch)
# ----------------------------------------------------------------------------
@dataclass
class V5Armed:
    sig: Any
    side: str
    origin: float
    pullback: float
    stop_price: float
    target: float
    entry_ref: float
    bars: int = 0
    touched: bool = False
    armed_bar_time: Any = None
    last_bar_time: Any = None
    risk_target: float = 13.0


def v5_revalidate(st: V5Armed, price_now: float, atr_m1: float, spread_px: float,
                  sl_value_per_price_per_lot: float, equity: float, lot_fn) -> Tuple[str, str, Dict[str, Any]]:
    """Re-validate stop / target / risk at the REAL fire price (shared by the
    normal reaction-bar fire and the V6 volume-release fire)."""
    s = 1 if st.side == "buy" else -1
    sl_dist = s * (price_now - st.stop_price)
    if sl_dist <= max(atr_m1 * 0.5, 1e-9):
        return "CANCEL", "STOP_TOO_CLOSE", {"sl_dist": sl_dist}
    reward = s * (st.target - price_now)
    cost_px = spread_px + CFG.V5_SLIPPAGE_ALLOW_PX
    net_rr = (reward - cost_px) / sl_dist
    floor = CFG.V6_MIN_NET_RR_STRONG if CFG.V6_ENABLED else CFG.V5_MIN_NET_RR
    if net_rr < floor:
        return "CANCEL", "STALE_RR", {"net_rr": net_rr, "reward": reward, "sl_dist": sl_dist}
    lot = lot_fn(st.risk_target, sl_dist)
    risk_usd = sl_dist * sl_value_per_price_per_lot * lot
    if CFG.V5_GATE_RISK_CAP and equity > 0 and risk_usd > equity * CFG.V5_MAX_RISK_PCT_EQUITY / 100.0:
        return "CANCEL", "RISK_CAP", {"risk_usd": risk_usd, "equity": equity}
    return "FIRE", "CONFIRMED", {"sl_dist": sl_dist, "lot": lot, "risk_usd": risk_usd,
                                  "net_rr": net_rr, "price": price_now}


def v5_confirm_step(st: V5Armed, bar: Dict[str, float], prev_close: float, atr_m1: float,
                    price_now: float, spread_px: float, sl_value_per_price_per_lot: float,
                    equity: float, lot_fn, prev_high: Optional[float] = None,
                    prev_low: Optional[float] = None) -> Tuple[str, str, Dict[str, Any]]:
    """One closed-bar step of the Arm->Watch->Confirm->Fire state machine.
    Returns (action, code, info) with action in {WAIT, FIRE, CANCEL}.

    Why this replaces the resting pullback-limit as the default:
      * 17 of the 30 V4.5 limit fills happened on the very NEXT bar (median
        1.0 min) — the 'watch' window almost never watched anything.
      * A limit fills precisely when price is moving against the idea; the 30
        limit fills went 18W/12L for -$34.83.
      * 3 timeout market-releases kept the OLD target after price had already
        run toward it (0.10R-0.13R of reward left against a 1R stop).
    Here nothing rests at the broker. We wait for price to tag the pullback
    and then require a real reaction bar closing back in the trade direction,
    re-validate the stop/target/risk at the actual fire price, and otherwise
    cancel (never chase)."""
    s = 1 if st.side == "buy" else -1
    st.bars += 1
    o, h, l, c = bar["open"], bar["high"], bar["low"], bar["close"]
    rng = max(h - l, 1e-9)
    body = abs(c - o)

    # 1. hard invalidation: the structural stop level was closed through
    if s * (c - st.stop_price) <= 0:
        return "CANCEL", "STOP_BREACHED", {"close": c, "stop": st.stop_price}

    # 2. V4.5 origin-loss invalidation (real displacement bar back through origin)
    opp_disp = (s * (c - o) < 0) and rng >= CFG.DISPLACEMENT_ATR_MULT * atr_m1 and \
               body >= CFG.DISPLACEMENT_BODY_PCT * rng
    if opp_disp and s * (st.origin - c) > CFG.ARM_WATCH_INVALIDATION_ATR * atr_m1:
        return "CANCEL", "ORIGIN_LOST", {"close": c, "origin": st.origin}

    # 3. did price tag the pullback zone?
    tol = CFG.V5_PULLBACK_TOL_ATR * atr_m1
    tagged = (l <= st.pullback + tol) if s > 0 else (h >= st.pullback - tol)
    if tagged:
        st.touched = True

    # 4. reaction bar (only meaningful once the pullback has been tagged)
    brk = True
    if CFG.V7_CONFIRM_BREAK_PREV and prev_high is not None and prev_low is not None:
        brk = (c > prev_high) if s > 0 else (c < prev_low)      # V7.1: a real structure break, not just a green candle
    reaction = (st.touched and s * (c - o) > 0 and body >= CFG.V5_CONFIRM_MIN_BODY * rng and
                s * (c - st.pullback) >= 0 and brk)

    if reaction:
        # 5. re-validate everything at the REAL fire price
        return v5_revalidate(st, price_now, atr_m1, spread_px, sl_value_per_price_per_lot, equity, lot_fn)

    if st.bars >= CFG.V5_CONFIRM_MAX_BARS:
        return "CANCEL", ("NO_CONFIRMATION" if st.touched else "NO_PULLBACK"), {"bars": st.bars,
                                                                               "touched": st.touched}
    return "WAIT", "WATCHING", {"bars": st.bars, "touched": st.touched}


# ----------------------------------------------------------------------------
# Shadow tracker — what WOULD a blocked/cancelled setup have done?
# ----------------------------------------------------------------------------
@dataclass
class V5Shadow:
    code: str
    kind: str
    side: str
    entry: float
    stop: float
    target: float
    cost_r: float
    bucket: str
    t_bar: Any
    created: str
    bars: int = 0


def v5_shadow_resolve(sh: V5Shadow, bars: List[Dict[str, float]]) -> Optional[Tuple[float, str]]:
    """Walk new closed bars; return (R, how) when resolved, else None.
    Conservative: if stop and target are both inside one bar, count the stop."""
    s = 1 if sh.side == "buy" else -1
    risk = max(s * (sh.entry - sh.stop), 1e-9)
    reward = s * (sh.target - sh.entry)
    for b in bars:
        sh.bars += 1
        stop_hit = (b["low"] <= sh.stop) if s > 0 else (b["high"] >= sh.stop)
        tgt_hit = (b["high"] >= sh.target) if s > 0 else (b["low"] <= sh.target)
        if stop_hit:
            return (-1.0 - sh.cost_r, "STOP")
        if tgt_hit:
            return (reward / risk - sh.cost_r, "TARGET")
        if sh.bars >= CFG.V5_SHADOW_MAX_BARS:
            r = s * (b["close"] - sh.entry) / risk - sh.cost_r
            return (max(-1.0 - sh.cost_r, min(r, reward / risk)), "EXPIRED")
    return None


class V5Journal:
    """Append-only JSONL journal of REAL trades and SHADOW outcomes, plus the
    per-bucket statistics that drive quarantine. Persisted so what the bot
    learns survives restarts; only the last LEDGER_MAX_AGE_DAYS count."""
    def __init__(self, directory: Optional[str] = None):
        base = directory or CFG.V5_DATA_DIR
        if not base:
            try:
                base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v5_data")
            except NameError:
                base = os.path.join(os.getcwd(), "v5_data")
        self.dir = base
        self.trades: List[Dict[str, Any]] = []
        self.shadows: List[Dict[str, Any]] = []
        self.enabled = True
        try:
            os.makedirs(self.dir, exist_ok=True)
        except Exception as e:
            self.enabled = False
            log(f"V5 journal disabled (cannot create {self.dir}: {e})", C.YELLOW, "WARN")
        self._load()

    def _path(self, name: str) -> str:
        return os.path.join(self.dir, name)

    def _load(self):
        if not self.enabled:
            return
        cutoff = datetime.now() - timedelta(days=CFG.V5_LEDGER_MAX_AGE_DAYS)
        for name, store in (("v5_trades.jsonl", self.trades), ("v5_shadow.jsonl", self.shadows)):
            p = self._path(name)
            if not os.path.exists(p):
                continue
            try:
                with open(p, "r", encoding="utf-8") as fh:
                    for line in fh:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            rec = json.loads(line)
                            if datetime.fromisoformat(rec["ts"]) >= cutoff:
                                store.append(rec)
                        except Exception:
                            continue
            except Exception as e:
                log(f"V5 journal read failed for {p}: {e}", C.YELLOW, "WARN")

    def _append(self, name: str, rec: Dict[str, Any]):
        if not self.enabled:
            return
        try:
            with open(self._path(name), "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, default=str) + "\n")
        except Exception as e:
            log(f"V5 journal write failed: {e}", C.YELLOW, "WARN")

    def add_trade(self, rec: Dict[str, Any]):
        rec.setdefault("ts", datetime.now().isoformat(timespec="seconds"))
        self.trades.append(rec)
        self._append("v5_trades.jsonl", rec)

    def add_shadow(self, rec: Dict[str, Any]):
        rec.setdefault("ts", datetime.now().isoformat(timespec="seconds"))
        self.shadows.append(rec)
        self._append("v5_shadow.jsonl", rec)

    @staticmethod
    def _stats(rs: List[float]) -> Dict[str, float]:
        n = len(rs)
        if n == 0:
            return {"n": 0, "mean": 0.0, "se": 0.0}
        m = sum(rs) / n
        var = sum((x - m) ** 2 for x in rs) / max(n - 1, 1)
        sd = max(math.sqrt(var), CFG.V5_Q_SD_FLOOR)
        return {"n": n, "mean": m, "se": sd / math.sqrt(n)}

    def bucket_stats(self, bucket: str, shadow: bool = False) -> Dict[str, float]:
        src = self.shadows if shadow else self.trades
        return self._stats([float(r["R"]) for r in src if r.get("bucket") == bucket and "R" in r])

    def is_quarantined(self, bucket: str) -> Tuple[bool, str]:
        real = self.bucket_stats(bucket, False)
        if real["n"] < CFG.V5_Q_MIN_N:
            return False, ""
        ub = real["mean"] + CFG.V5_Q_Z * real["se"]
        if ub >= 0:
            return False, ""
        sh = self.bucket_stats(bucket, True)
        if sh["n"] >= CFG.V5_Q_RELEASE_MIN_N and (sh["mean"] - CFG.V5_Q_Z * sh["se"]) > 0:
            return False, ""
        return True, (f"bucket '{bucket}' real n={real['n']} meanR={real['mean']:+.2f} "
                      f"(upper bound {ub:+.2f} < 0)")

    def audit_text(self) -> str:
        lines = []
        rt = [float(r["R"]) for r in self.trades if "R" in r]
        if rt:
            lines.append(f"REAL trades (last {CFG.V5_LEDGER_MAX_AGE_DAYS}d): n={len(rt)} "
                         f"win%={100*sum(1 for x in rt if x>0)/len(rt):.0f} meanR={sum(rt)/len(rt):+.3f} "
                         f"sumR={sum(rt):+.2f}")
        by: Dict[str, List[float]] = {}
        for r in self.shadows:
            if "R" in r:
                by.setdefault(r.get("code", "?"), []).append(float(r["R"]))
        for code, rs in sorted(by.items()):
            lines.append(f"  GATE {code:<24s} blocked n={len(rs):3d}  would-have meanR={sum(rs)/len(rs):+.2f}  "
                         f"sumR={sum(rs):+.2f}  -> "
                         + ("gate SAVED money" if sum(rs) < 0 else "gate COST money (review it)"))
        return "\n".join(lines) if lines else "(journal empty — no closed trades / resolved shadows yet)"


class V5Sentinel:
    """Facade wired into main(): gate -> arm -> step_armed -> journal."""
    def __init__(self, mt5c: "MT5Client"):
        self.mt5c = mt5c
        self.guard = V5Guard()
        self.journal = V5Journal()
        self.armed: Optional[V5Armed] = None
        self.shadows: List[V5Shadow] = []
        self._restore_guard()

    # -------------------------------------------------------------- startup
    def _restore_guard(self):
        """Rebuild the loss-streak state from today's journal after a restart."""
        horizon = datetime.now() - timedelta(hours=6)
        for r in self.journal.trades:
            try:
                t = datetime.fromisoformat(r["ts"])
                if t >= horizon and "pnl" in r:
                    self.guard.on_close(r.get("side", "buy"), float(r["pnl"]), t)
            except Exception:
                continue

    # ---------------------------------------------------------------- gate
    def _features(self, sig: "Signal", vf: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        ctx = dict(sig.ctx or {})
        fl = ctx.get("flags") or {}
        spread_px = self.mt5c.spread_points() * self.mt5c.point
        try:
            eq = self.mt5c.get_equity()
        except Exception:
            eq = self.mt5c.get_balance()
        return {"kind": sig.kind, "side": sig.side, "trig_kind": sig.trig_kind,
                "rng_atr": sig.trig_rng_atr, "body": sig.trig_body_pct, "regime": sig.regime_at_signal,
                "adx": sig.adx_m10, "ctx": ctx, "flags": fl, "planned_rr": sig.planned_rr,
                "sl_dist": sig.sl_dist, "spread_px": spread_px, "risk_usd": sig.sl_usd,
                "equity": eq, "ext_atr": sig.impulse_extension_atr, "vf": vf,
                "idb": float(ctx.get("idb") or 0.0)}

    @staticmethod
    def bucket_of(sig: "Signal") -> str:
        return f"{sig.kind}|{sig.trig_kind or '?'}|{sig.regime_at_signal or '?'}"

    # ------------------------------------------------------------ V6 volume
    def volume_check(self, sig: "Signal", analyzer: "Analyzer", now: datetime) -> Dict[str, Any]:
        """Strict volume confirmation for THIS signal's entry region, with the
        loss-memory escalation applied to the required score."""
        cache = analyzer.structure_cache or {}
        m1 = cache.get("m1")
        if m1 is None or len(m1) < 70 or "vbuy" not in m1.columns:
            return {"ok": False, "strong": False, "score": 0.0, "reasons": ["no volume data attached"],
                    "share": 0.5, "bar_share": 0.5, "rvol": 0.0, "activity": 0.0, "absorb": False,
                    "breakout": False, "src": "none", "zone": (0.0, 0.0), "net": 0.0}
        a1 = float(m1["atr"].iloc[-2]) if pd.notna(m1["atr"].iloc[-2]) else float(m1["atr"].iloc[-1])
        lo, hi = analyzer.vf_region(sig.side, m1, cache, a1, anchor=(sig.origin_price or None))
        need = CFG.V6_MIN_SCORE + self.guard.escalation(sig.side, now)
        kind = "surge" if sig.trig_kind == "vol-surge" else ("reversal" if sig.kind == "reversal" else "expansion")
        vf = vf_evaluate(sig.side, kind, m1, cache.get("vf_cls"), lo, hi, a1, min_score=need)
        vf["need"] = need
        return vf

    def refine_target(self, sig: "Signal", analyzer: "Analyzer", vf: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Replace the analyzer's nearest-obstacle target with the volume-aware one
        (look through weak obstacles on strong flow, stop at volume walls, cap by
        flow strength)."""
        cache = analyzer.structure_cache
        m1, m10 = cache["m1"], cache["m10"]
        a1 = float(m1["atr"].iloc[-2]) if pd.notna(m1["atr"].iloc[-2]) else float(m1["atr"].iloc[-1])
        px = float(sig.entry_ref or m1["close"].iloc[-2])
        hr = compute_headroom(sig.side, px, m1, m10, cache["sd_m10"], cache["liq_m10"], cache["sw_m10"])
        plan = vf_pick_target(sig.side, px, sig.sl_dist, a1, list(hr.get("all") or []),
                              cache.get("vf_profile"), vf["score"])
        if plan["ok"]:
            old = sig.exhaustion_target
            sig.exhaustion_target = float(plan["target"])
            sig.planned_rr = float(plan["rr"])
            log(f"V6 TARGET: {old:.3f} -> {sig.exhaustion_target:.3f}  planned={plan['rr']:.2f}R  via {plan['why']}",
                C.CYAN, "V6TGT")
        else:
            debug(f"V6 target refine kept original ({plan['why']})", C.GREY)
        return plan

    # ---------------------------------------------------------------- gate
    def gate(self, sig: "Signal", now: Optional[datetime] = None, bar_time: Any = None,
             analyzer: Optional["Analyzer"] = None) -> V5Decision:
        now = now or datetime.now()
        vf = None
        if CFG.V6_ENABLED:
            if analyzer is None:
                vf = {"ok": False, "strong": False, "score": 0.0, "reasons": ["no analyzer context for volume"]}
            else:
                try:
                    vf = self.volume_check(sig, analyzer, now)
                    cache = analyzer.structure_cache
                    m1c = cache["m1"]
                    a1c = float(m1c["atr"].iloc[-2]) if pd.notna(m1c["atr"].iloc[-2]) else float(m1c["atr"].iloc[-1])
                    log(f"[VOLFLOW] {sig.kind.upper()} {sig.side.upper()} ok={vf['ok']} strong={vf['strong']} "
                        f"need>={vf.get('need', CFG.V6_MIN_SCORE):.2f} | {vf_summary(vf, sig.side)}"
                        + ("" if vf["ok"] else " | WHY NOT: " + "; ".join(vf["reasons"][:3])),
                        C.GREEN if vf["ok"] else C.YELLOW, "VOLFLOW")
                    log("[VOLZONE] " + vf_zone_report_text(vf_zone_report(cache, float(m1c["close"].iloc[-2]), a1c)),
                        C.CYAN, "VOLZONE")
                    # V6.2: ALWAYS price the volume-aware target (look-through / volume walls) — the old
                    # nearest-obstacle target (0.2-0.5R) was failing NET_RR before volume was even judged.
                    self.refine_target(sig, analyzer, vf)
                except Exception as e:
                    log(f"V6 volume check failed: {e}", C.RED, "ERROR")
                    vf = {"ok": False, "strong": False, "score": 0.0, "reasons": [f"volume check error: {e}"]}
        f = self._features(sig, vf)
        dec = v5_evaluate_features(f)
        bucket = self.bucket_of(sig)
        if CFG.V5_GATE_QUARANTINE:
            q, why = self.journal.is_quarantined(bucket)
            if q:
                dec.codes.append("QUARANTINE"); dec.detail.append(why); dec.ok = False
        st = self.guard.check(sig.side, dec.grade, now)
        if st:
            dec.codes.append(st.split(":")[0]); dec.detail.append(st); dec.ok = False
        if vf is not None:
            sig.ctx["vf"] = vf_brief(vf)
        sig.ctx["v5"] = {"grade": dec.grade, "points": dec.points, "net_rr": round(dec.net_rr, 3),
                         "bucket": bucket, "codes": list(dec.codes)}
        if dec.codes:
            dec.ok = False
        if not dec.ok:
            self.add_shadow(dec.codes[0], sig, bucket, dec.cost_r, bar_time)
        return dec

    # ------------------------------------------------------------ arm / step
    def arm(self, sig: "Signal", analyzer: "Analyzer", bar_time: Any):
        cache = analyzer.structure_cache
        m1 = cache["m1"]
        a1 = float(m1["atr"].iloc[-1]) if pd.notna(m1["atr"].iloc[-1]) else 0.0
        pullback = (sig.ctx or {}).get("pullback") or compute_pullback_level(sig.side, m1, a1, cache)
        stop_price = sig.entry_ref - sig.sl_dist if sig.side == "buy" else sig.entry_ref + sig.sl_dist
        sig.stop_price = float(stop_price)
        self.armed = V5Armed(sig=sig, side=sig.side, origin=float(sig.origin_price),
                             pullback=float(pullback), stop_price=float(stop_price),
                             target=float(sig.exhaustion_target), entry_ref=float(sig.entry_ref),
                             armed_bar_time=bar_time, last_bar_time=bar_time,
                             risk_target=risk_target_now(self.mt5c))
        log(f"ARM (V5 retest-confirm): {sig.kind.upper()} {sig.side.upper()} ref={sig.entry_ref:.3f} "
            f"pullback={pullback:.3f} stop={stop_price:.3f} target={sig.exhaustion_target:.3f} "
            f"— nothing is resting at the broker; waiting up to {CFG.V5_CONFIRM_MAX_BARS} bars for a "
            f"pullback tag + reaction bar", C.CYAN, "V5ARM")

    def step_armed(self, analyzer: "Analyzer", executor: "Executor", batch: "BatchState",
                   bar_time: Any) -> str:
        """Returns 'NONE' | 'WAITING' | 'FIRED' | 'CANCELLED'.
        V6.0: every fire needs a FRESH volume confirmation on the reaction bar, and a
        qualified setup whose pullback never came is RELEASED on strong volume
        instead of being cancelled."""
        st = self.armed
        if st is None:
            return "NONE"
        m1 = analyzer.structure_cache.get("m1")
        if m1 is None or len(m1) < 4:
            return "WAITING"
        bt = m1["time"].iloc[-2]
        if st.last_bar_time is not None and bt == st.last_bar_time and st.bars > 0:
            return "WAITING"          # same closed bar already processed
        st.last_bar_time = bt
        r = m1.iloc[-2]
        bar = {"open": float(r["open"]), "high": float(r["high"]), "low": float(r["low"]), "close": float(r["close"])}
        prev_close = float(m1["close"].iloc[-3])
        a1 = float(m1["atr"].iloc[-2]) if pd.notna(m1["atr"].iloc[-2]) else float(m1["atr"].iloc[-1])
        price_now = self.mt5c.current_price(st.side)
        spread_px = self.mt5c.spread_points() * self.mt5c.point
        val = self.mt5c.tick_value / self.mt5c.tick_size
        try:
            eq = self.mt5c.get_equity()
        except Exception:
            eq = self.mt5c.get_balance()
        lot_fn = lambda risk, sl: position_size_for_risk(self.mt5c, risk, sl)
        action, code, info = v5_confirm_step(st, bar, prev_close, a1, price_now, spread_px, val, eq, lot_fn,
                                             prev_high=float(m1["high"].iloc[-3]), prev_low=float(m1["low"].iloc[-3]))
        sig = st.sig
        s = 1 if st.side == "buy" else -1
        cache = analyzer.structure_cache
        kind = "surge" if sig.trig_kind == "vol-surge" else ("reversal" if sig.kind == "reversal" else "expansion")

        def vol_now() -> Dict[str, Any]:
            lo, hi = analyzer.vf_region(st.side, m1, cache, a1, anchor=st.pullback)
            need = CFG.V6_MIN_SCORE + self.guard.escalation(st.side, datetime.now())
            return vf_evaluate(st.side, kind, m1, cache.get("vf_cls"), lo, hi, a1, min_score=need)

        bar_dir_ok = s * (bar["close"] - bar["open"]) > 0
        # V6 volume RELEASE: only on measured, strongly aligned flow that agrees with the bar.
        # Never release on unmeasured/tie-break reads or while flow is mixed/opposed.
        if (CFG.V6_ENABLED and CFG.V6_RELEASE_ENABLED and bar_dir_ok and
                ((action == "WAIT" and not st.touched and st.bars >= CFG.V6_RELEASE_MIN_BARS) or
                 (action == "CANCEL" and code in ("NO_PULLBACK", "NO_CONFIRMATION")))):
            vfr = vol_now()
            if (vfr.get("strong") and vfr.get("ok") and not vfr.get("tie_break") and not vfr.get("veto") and
                    float(vfr.get("bar_share", 0.0)) >= 0.56 and float(vfr.get("share", 0.0)) >= 0.54 and float(vfr.get("vz3", 0.0)) >= 0.25):
                ra, rc, ri = v5_revalidate(st, price_now, a1, spread_px, val, eq, lot_fn)
                if ra == "FIRE":
                    action, code, info = "FIRE", "VOLUME_RELEASE", ri
                    log(f"V6 VOLUME RELEASE: measured strong flow aligned "
                        f"({vf_summary(vfr, st.side)}) — entering on the volume bar", C.GREEN, "VOLFLOW")

        # V6/V7 fire-time volume re-check: block opposed/unsupported flow, but allow clearly aligned flow
        # even when calibrator trust is low (vf_evaluate marks such reads as tie_break but ok). VOLUME_RELEASE
        # remains measured-strong only.
        if action == "FIRE" and CFG.V6_ENABLED:
            vff = vol_now()
            if (not vff.get("ok")) or vff.get("veto") or vff.get("oppose_signals"):
                why_v = vff.get("reasons")[:3] or ["no supportive volume confirmation"]
                if st.bars >= CFG.V5_CONFIRM_MAX_BARS:
                    action, code, info = "CANCEL", "VOL_NO_CONFIRM", {"why": why_v}
                else:
                    debug(f"V6 fire held: reaction bar not backed by supportive/non-opposed flow — {'; '.join(why_v[:2])}", C.YELLOW)
                    return "WAITING"
            else:
                sig.ctx["vf"] = vf_brief(vff)
                qual = "aligned-unmeasured" if vff.get("tie_break") else "measured"
                log(f"[VOLFLOW] fire-time confirm {st.side.upper()} ({qual}): {vf_summary(vff, st.side)}", C.GREEN, "VOLFLOW")

        if action == "WAIT":
            debug(f"V5 watch: bar {info['bars']}/{CFG.V5_CONFIRM_MAX_BARS} pullback_tagged={info['touched']}", C.CYAN)
            return "WAITING"
        if action == "CANCEL":
            log(f"V5 CANCEL [{code}] {sig.kind} {sig.side} after {st.bars} bar(s): {info} — not chased; "
                f"shadow-tracking what it would have done", C.YELLOW, "V5ARM")
            self.add_shadow(code, sig, self.bucket_of(sig),
                            (spread_px + CFG.V5_SLIPPAGE_ALLOW_PX) / max(sig.sl_dist, 1e-9), bt)
            self.armed = None
            return "CANCELLED"
        # FIRE
        sig.sl_dist = float(info["sl_dist"]); sig.lot = float(info["lot"])
        sig.sl_usd = float(info["risk_usd"]); sig.entry_ref = float(info["price"])
        sig.planned_rr = float(info["net_rr"])
        sig.stop_price = float(st.stop_price)
        sig.ctx.setdefault("v5", {})["fire_net_rr"] = round(float(info["net_rr"]), 3)
        log(f"V5 FIRE [{code}] {sig.kind.upper()} {sig.side.upper()} @ {price_now:.3f} stop={st.stop_price:.3f} "
            f"target={st.target:.3f} lot={sig.lot} risk=${sig.sl_usd:.2f} net_rr={info['net_rr']:+.2f} "
            f"(waited {st.bars} bar(s); volume-confirmed)", C.GREEN, "V5ARM")
        self.armed = None
        sig.ctx["fire"] = code
        ok = executor.place_batch(sig, batch, False, None)
        return "FIRED" if ok else "CANCELLED"

    # --------------------------------------------------------------- shadows
    def add_shadow(self, code: str, sig: "Signal", bucket: str, cost_r: float, bar_time: Any):
        if not CFG.V5_SHADOW_ENABLED or sig.sl_dist <= 0:
            return
        entry = sig.entry_ref
        stop = sig.stop_price if sig.stop_price > 0 else (entry - sig.sl_dist if sig.side == "buy" else entry + sig.sl_dist)
        self.shadows.append(V5Shadow(code=code, kind=sig.kind, side=sig.side, entry=float(entry), stop=float(stop),
                                     target=float(sig.exhaustion_target), cost_r=float(cost_r), bucket=bucket,
                                     t_bar=bar_time, created=datetime.now().isoformat(timespec="seconds")))
        if len(self.shadows) > 60:
            self.shadows = self.shadows[-60:]

    def update_shadows(self, m1: Optional[pd.DataFrame]):
        if not self.shadows or m1 is None or len(m1) < 4:
            return
        still: List[V5Shadow] = []
        closed = m1.iloc[:-1]
        for sh in self.shadows:
            new = closed[closed["time"] > sh.t_bar] if sh.t_bar is not None else closed.iloc[0:0]
            bars = [{"high": float(x.high), "low": float(x.low), "close": float(x.close)} for x in new.itertuples()]
            sh.bars = 0
            res = v5_shadow_resolve(sh, bars) if bars else None
            if res is None:
                still.append(sh)
                continue
            R, how = res
            self.journal.add_shadow({"code": sh.code, "bucket": sh.bucket, "side": sh.side, "kind": sh.kind,
                                     "R": round(float(R), 3), "how": how})
            log(f"SHADOW result: blocked-by={sh.code} {sh.kind} {sh.side} would-have={R:+.2f}R ({how}) — "
                f"{'the gate SAVED a loss' if R < 0 else 'the gate SKIPPED a winner'}", C.GREY, "SHADOW")
        self.shadows = still

    # --------------------------------------------------------------- closes
    def on_trade_closed(self, sig: Optional["Signal"], pnl: Optional[float], reason: str, when: datetime, loss_flag: bool):
        if sig is None:
            return
        use_pnl = pnl if pnl is not None else (-abs(sig.sl_usd) if loss_flag else 0.0)
        self.guard.on_close(sig.side, use_pnl, when)
        risk = max(abs(sig.sl_usd), 1e-6)
        v5 = sig.ctx.get("v5", {}) if sig.ctx else {}
        self.journal.add_trade({"bucket": self.bucket_of(sig), "side": sig.side, "kind": sig.kind,
                                "trig": sig.trig_kind, "regime": sig.regime_at_signal,
                                "grade": v5.get("grade"), "pnl": round(float(use_pnl), 2),
                                "risk_usd": round(risk, 2), "R": round(float(use_pnl) / risk, 3),
                                "reason": reason, "ctx": {k: sig.ctx.get(k) for k in ("m1", "m3", "m10", "htf")}})
        v7_log_trade(sig, float(use_pnl), float(use_pnl) / risk, reason, when)
        log(f"V5 journal: {self.bucket_of(sig)} R={use_pnl/risk:+.2f} | guard: consec_losses={self.guard.consec_losses}"
            f"{' LOCK until ' + self.guard.lock_until.strftime('%H:%M') if self.guard.lock_until else ''}"
            f"{' PROBATION' if self.guard.probation else ''}", C.BLUE, "V5LOG")


def _v5_selftest() -> int:
    """Offline checks of the pure V5 logic (no MT5 needed)."""
    import tempfile
    fails = 0

    def ok(cond, name):
        nonlocal fails
        print(("PASS  " if cond else "FAIL  ") + name)
        if not cond:
            fails += 1

    base = {"kind": "expansion", "side": "sell", "trig_kind": "displacement", "rng_atr": 1.6, "body": 0.8,
            "regime": "trending", "adx": 30, "ctx": {"m1": "bearish", "m3": "bearish", "m10": "bearish",
            "htf": {"15": "bearish", "16385": "bearish"}}, "flags": {}, "planned_rr": 0.8, "sl_dist": 9.0,
            "spread_px": 0.24, "risk_usd": 9.0, "equity": 100.0, "ext_atr": 1.0}
    d = v5_evaluate_features(base)
    ok(d.ok and d.grade == "A", "clean displacement expansion passes and grades A")
    ok("TRIGGER_QUALITY" in v5_evaluate_features(dict(base, trig_kind="momentum-BOS", rng_atr=0.76, body=0.07)).codes,
       "doji momentum-BOS trigger blocked (Mon 13:14 pattern)")
    ok(v5_evaluate_features(dict(base, trig_kind="momentum-BOS", rng_atr=1.2, body=0.7)).ok,
       "full-size momentum-BOS trigger allowed")
    ok("RANGE_BREAKOUT" in v5_evaluate_features(dict(base, regime="range")).codes, "range-regime expansion blocked")
    ok("LTF_OPPOSITION" in v5_evaluate_features(dict(base, ctx=dict(base["ctx"], m1="bullish", m3="bullish"))).codes,
       "M1+M3 both opposing blocked (Wed 18:01 pattern)")
    ok("LTF_OPPOSITION" not in v5_evaluate_features(dict(base, ctx=dict(base["ctx"], m1="bullish"))).codes,
       "only M1 opposing is allowed")
    rv = dict(base, kind="reversal", trig_kind="sweep", flags={"choch": False, "decel": False, "trap": True})
    ok("REV_NO_STRUCTURE_SHIFT" in v5_evaluate_features(rv).codes, "reversal without CHoCH/decel blocked")
    ok(v5_evaluate_features(dict(rv, flags={"choch": True})).ok, "reversal with CHoCH allowed")
    ok("NET_RR" in v5_evaluate_features(dict(base, planned_rr=0.12)).codes, "0.12R target blocked after costs")
    ok("RISK_CAP" in v5_evaluate_features(dict(base, risk_usd=19.0)).codes, "$19 on $100 equity blocked")

    g = V5Guard(); t0 = datetime(2026, 10, 7, 18, 0)
    g.on_close("sell", -9, t0)
    ok(g.check("sell", "B", t0 + timedelta(minutes=10)) is None, "V6: no same-side lock-out after a loss")
    g.on_close("sell", -9, t0 + timedelta(minutes=30))
    ok(g.check("buy", "B", t0 + timedelta(minutes=40)) is None, "V6: no 2-loss lock — the bot keeps trading")
    ok(g.escalation("sell", t0 + timedelta(minutes=40)) > g.escalation("buy", t0 + timedelta(hours=9)),
       "V6: losses RAISE the volume bar instead")
    ok(abs(g.escalation("sell", t0 + timedelta(minutes=40)) - (CFG.V6_ESCALATE_PER_LOSS * 2 + CFG.V6_ESCALATE_SAMESIDE)) < 1e-9,
       "V6: escalation = 2 losses + same-side bump")
    g.on_close("buy", 3, t0 + timedelta(minutes=90))
    ok(g.consec_losses == 0, "a win clears the loss streak")
    ok(not V5Guard.daily_halt(50.0, 100.0), "V6: there is NO daily halt (-50% day still trades)")

    st = V5Armed(sig=None, side="buy", origin=100.0, pullback=99.0, stop_price=94.0, target=104.0, entry_ref=100.0)
    lot_fn = lambda risk, sl: 0.01
    step = lambda s_, bar, pc, price: v5_confirm_step(s_, bar, pc, 1.0, price, 0.24, 100.0, 100.0, lot_fn)
    a, c, _ = step(st, {"open": 100, "high": 100.5, "low": 99.8, "close": 100.3}, 100.0, 100.3)
    ok(a == "WAIT", "no pullback yet -> wait")
    a, c, i = step(st, {"open": 99.2, "high": 100.2, "low": 98.9, "close": 100.0}, 100.3, 100.0)
    ok(a == "FIRE" and c == "CONFIRMED", "pullback tagged + bullish reaction bar -> FIRE")
    st = V5Armed(sig=None, side="buy", origin=100.0, pullback=99.0, stop_price=94.0, target=100.4, entry_ref=100.0)
    a, c, _ = step(st, {"open": 99.2, "high": 100.2, "low": 98.9, "close": 100.0}, 100.3, 100.0)
    ok(a == "CANCEL" and c == "STALE_RR", "target already almost reached at fire -> STALE_RR cancel")
    st = V5Armed(sig=None, side="buy", origin=100.0, pullback=99.0, stop_price=94.0, target=104.0, entry_ref=100.0)
    a, c, _ = step(st, {"open": 97, "high": 97.2, "low": 93.0, "close": 93.5}, 100.0, 93.5)
    ok(a == "CANCEL" and c == "STOP_BREACHED", "close through structural stop -> cancel")
    st = V5Armed(sig=None, side="sell", origin=100.0, pullback=101.0, stop_price=106.0, target=96.0, entry_ref=100.0)
    for _ in range(CFG.V5_CONFIRM_MAX_BARS):
        a, c, _ = step(st, {"open": 99.9, "high": 100.0, "low": 99.7, "close": 99.8}, 99.9, 99.8)
    ok(a == "CANCEL" and c == "NO_PULLBACK", "never pulls back -> NO_PULLBACK cancel (not chased)")

    sh = V5Shadow("X", "expansion", "buy", 100.0, 95.0, 102.5, 0.03, "b", None, "")
    ok(v5_shadow_resolve(sh, [{"high": 101, "low": 99, "close": 100}, {"high": 103, "low": 100, "close": 102}])[1] == "TARGET",
       "shadow resolves to TARGET")
    sh = V5Shadow("X", "expansion", "buy", 100.0, 95.0, 102.5, 0.03, "b", None, "")
    r = v5_shadow_resolve(sh, [{"high": 103, "low": 94, "close": 100}])
    ok(r[1] == "STOP", "stop+target in one bar counts as STOP (conservative)")

    with tempfile.TemporaryDirectory() as td:
        j = V5Journal(td)
        for _ in range(12):
            j.add_trade({"bucket": "expansion|momentum-BOS|trending", "R": -0.6})
        ok(j.is_quarantined("expansion|momentum-BOS|trending")[0], "bucket with 12 losing trades is quarantined")
        for _ in range(8):
            j.add_shadow({"bucket": "expansion|momentum-BOS|trending", "R": 0.5, "code": "QUARANTINE"})
        ok(not j.is_quarantined("expansion|momentum-BOS|trending")[0], "profitable shadow results release it")
        ok(not j.is_quarantined("reversal|sweep|trending")[0], "unseen bucket is never quarantined")
        j2 = V5Journal(td)
        ok(len(j2.trades) == 12, "journal persists across restarts")
    # ------------------------------------------------------------- V6 volume tests
    rng_ = np.random.default_rng(5)
    n_ = 400
    tt_ = pd.date_range("2026-10-20 10:00", periods=n_, freq="1min")
    c_ = 4100 + np.cumsum(rng_.normal(0, 0.4, n_))
    o_ = np.r_[c_[0], c_[:-1]]
    h_ = np.maximum(o_, c_) + rng_.uniform(0, .3, n_)
    l_ = np.minimum(o_, c_) - rng_.uniform(0, .3, n_)
    mm = pd.DataFrame(dict(time=tt_, open=o_, high=h_, low=l_, close=c_,
                           tick_volume=rng_.integers(80, 160, n_).astype(float)))
    base_ = c_[-12]
    for k in range(8, 0, -1):
        ix = n_ - 1 - k
        mm.loc[ix, "open"] = base_ + 0.5 * (8 - k)
        mm.loc[ix, "close"] = mm.loc[ix, "open"] + 0.45
        mm.loc[ix, "low"] = mm.loc[ix, "open"] - 0.05
        mm.loc[ix, "high"] = mm.loc[ix, "close"] + 0.03
        mm.loc[ix, "tick_volume"] = 210
    ia = n_ - 9
    mm.loc[ia, ["low", "close", "open", "high", "tick_volume"]] = [base_ - 1.2, base_ - 0.4, base_ - 0.9, base_ - 0.3, 260]
    mm["atr"] = (mm["high"] - mm["low"]).rolling(14).mean().bfill()
    rows_ = []
    for i_ in range(n_ - 60, n_):
        px_ = mm["close"].iloc[i_ - 1]
        for k_ in range(40):
            px_ += (0.03 if i_ >= n_ - 9 else 0.0) + rng_.normal(0, 0.04)
            rows_.append((tt_[i_] + pd.Timedelta(seconds=k_ * 1.4), px_ - 0.12, px_ + 0.12))
    cls_ = vf_classify_ticks(pd.DataFrame(rows_, columns=["time", "bid", "ask"]))
    vf_enrich_bars(mm, cls_)
    a_, p_ = float(mm["atr"].iloc[-2]), float(mm["close"].iloc[-2])
    vb = vf_evaluate("buy", "reversal", mm, cls_, p_ - 0.8, p_ + 0.3, a_)
    ok(vb["ok"] and vb["absorb"], "V6: heavy-volume absorption + buyers -> BUY reversal confirmed")
    ok(vf_evaluate("buy", "expansion", mm, cls_, p_ - 0.8, p_ + 0.3, a_)["breakout"], "V6: expansion volume breakout recognised")
    vs = vf_evaluate("sell", "reversal", mm, cls_, p_ - 0.8, p_ + 0.3, a_)
    ok((not vs["ok"]) and any("opposing" in x or "sellers only" in x for x in vs["reasons"]),
       "V6: SELL into a buyer-dominated region is refused")
    thin = mm.copy()
    thin.loc[thin.index[-8:], "tick_volume"] = 12.0     # volume dries up right at the entry
    vf_enrich_bars(thin, cls_)
    ok(not vf_evaluate("buy", "reversal", thin, cls_, p_ - 0.8, p_ + 0.3, a_)["ok"], "V6: dead/thin volume -> no entry")
    ok(not vf_evaluate("buy", "reversal", mm.drop(columns=["vbuy"]), cls_, p_ - 0.8, p_ + 0.3, a_)["ok"],
       "V6: missing volume data fails CLOSED")
    pr_ = vf_profile(mm, a_)
    ok(pr_ is not None and vf_node_at(pr_, p_) in ("HVN", "LVN", "avg"), "V6: volume profile builds")
    obs_ = [(p_ + 1.5, "swingH"), (p_ + 5.0, "EQH")]
    ok(vf_pick_target("buy", p_, 3.0, a_, obs_, pr_, 0.60)["ok"], "V6: strong flow looks THROUGH a too-close obstacle")
    ok(not vf_pick_target("buy", p_, 3.0, a_, obs_, pr_, 0.25)["ok"], "V6: weak flow does not")
    okf = dict(base, vf={"ok": True, "strong": True, "reasons": []})
    ok("RANGE_BREAKOUT" not in v5_evaluate_features(dict(okf, regime="range")).codes, "V6: strong volume waives RANGE_BREAKOUT")
    ok("RANGE_BREAKOUT" not in v5_evaluate_features(dict(base, regime="range", vf={"ok": True, "strong": False, "reasons": []})).codes,
       "V6.2: confirmed volume waives RANGE_BREAKOUT")
    ok("RANGE_BREAKOUT" in v5_evaluate_features(dict(base, regime="range", vf={"ok": False, "strong": False, "reasons": ["x"]})).codes,
       "V6.2: unconfirmed volume still hits RANGE_BREAKOUT")
    ok("VOL_NO_CONFIRM" in v5_evaluate_features(dict(base, vf={"ok": False, "strong": False, "reasons": ["x"]})).codes,
       "V6: no volume confirmation -> VOL_NO_CONFIRM block")
    ok("NET_RR" in v5_evaluate_features(dict(okf, planned_rr=0.35)).codes, "V6: 0.35R planned is below the new net-R:R floor")
    # ---- V6.1 surge tests
    rs = np.random.default_rng(3)
    ns = 400
    ts_ = pd.date_range("2026-10-21 08:00", periods=ns, freq="1min")
    cs_ = 4100 + np.cumsum(rs.normal(0, 0.35, ns))
    os_ = np.r_[cs_[0], cs_[:-1]]
    hs_ = np.maximum(os_, cs_) + rs.uniform(0, .25, ns)
    ls_ = np.minimum(os_, cs_) - rs.uniform(0, .25, ns)
    sm = pd.DataFrame(dict(time=ts_, open=os_, high=hs_, low=ls_, close=cs_,
                           tick_volume=rs.integers(90, 130, ns).astype(float)))
    sm["atr"] = (sm["high"] - sm["low"]).rolling(14).mean().bfill()
    vf_enrich_bars(sm, None)
    ok(vf_detect_surge(sm, float(sm["atr"].iloc[-2])) is None, "V6.1: ordinary market -> no surge reported")
    for k in (3, 2, 1):                                   # a violent one-sided SELL drive on the last 3 closed bars
        ix = ns - 1 - k
        sm.loc[ix, ["open", "close"]] = [cs_[ix - 1], cs_[ix - 1] - 1.6]
        sm.loc[ix, "high"] = sm.loc[ix, "open"] + 0.05
        sm.loc[ix, "low"] = sm.loc[ix, "close"] - 0.05
        sm.loc[ix, "tick_volume"] = 420.0
        cs_[ix] = sm.loc[ix, "close"]
    vf_enrich_bars(sm, None)
    sgn = vf_detect_surge(sm, float(sm["atr"].iloc[-2]))
    ok(sgn is not None and sgn["side"] == "sell", "V6.1: big one-sided SELL volume with price drive is detected anywhere")
    ok(vf_evaluate("sell", "surge", sm, None, sgn["lo"], sgn["hi"], float(sm["atr"].iloc[-2]))["ok"] if sgn else False,
       "V6.1: surge volume confirms a SELL entry in the surge zone")
    ok(not vf_evaluate("buy", "surge", sm, None, sgn["lo"], sgn["hi"], float(sm["atr"].iloc[-2]))["ok"] if sgn else False,
       "V6.1: and refuses a BUY into it")
    # ---- V6.2 anti-silence tests
    g2 = V5Guard(); tt0 = datetime(2026, 10, 26, 9, 0)
    g2.on_close("sell", -9, tt0); g2.on_close("sell", -9, tt0 + timedelta(minutes=10))
    ok(g2.escalation("buy", tt0 + timedelta(minutes=20)) > 0, "V6.2: fresh losses still raise the volume bar")
    ok(g2.escalation("sell", tt0 + timedelta(minutes=10 + CFG.V6_ESCALATE_DECAY_MIN + 5)) == 0.0,
       "V6.2: loss memory EXPIRES — an idle bot is not stuck 'on guard' until a win")
    _VF_STATE["last_fire"] = datetime.now() - timedelta(minutes=CFG.V6_IDLE_STEP_MIN * 2 + 1)
    ok(vf_idle_step() == 2, "V6.2: 2 idle steps after 2 x idle period")
    quiet = mm.copy()
    quiet.loc[quiet.index[-12:-1], "tick_volume"] = 70.0       # evening lull: ~0.55x the earlier busy median
    vf_enrich_bars(quiet, cls_)
    vq = vf_evaluate("buy", "reversal", quiet, cls_, p_ - 0.8, p_ + 0.3, a_)
    ok(vq["rvol"] < 0.8, "V6.2: test tape really is quiet (rvol3<0.8, the old hard floor)")
    _VF_STATE["last_fire"] = datetime.now()
    ok(CFG.V6_MIN_RVOL <= 0.5 and CFG.V6_MIN_SHARE <= 0.53, "V6.2: thresholds sized for a quiet tape")
    ok(CFG.MAX_DAILY_LOSS_USD is None and CFG.V5_DAILY_HALT_PCT is None, "V6: daily loss limit / daily halt removed from CFG")
    CFG.V7_CSV_LOG = False
    # ----------------------------------------------------------------- V7.0 tests
    t0_ = pd.Timestamp("2026-11-02 10:00:00")
    tk_ = pd.DataFrame({"time": [t0_ + pd.Timedelta(milliseconds=100 * i) for i in range(6)],
                        "bid": [100.00, 100.00, 99.98, 99.98, 100.00, 100.02],
                        "ask": [100.20, 100.22, 100.22, 100.20, 100.22, 100.24]})
    c7 = vf_classify_ticks(tk_)
    ok(len(c7) == 6 and c7["sgn"].iloc[1] == 1 and c7["sgn"].iloc[2] == -1, "V7: ask lifted = buyer, bid hit = seller")
    ok(c7["conf"].iloc[5] < 1.0 and c7["sgn"].iloc[5] == 1, "V7: parallel re-quote is a weaker buyer vote")
    fl_ = pd.DataFrame({"time": [t0_ + pd.Timedelta(milliseconds=50 * i) for i in range(40)],
                        "bid": [100.0] * 40, "ask": [100.2] * 40, "volume": [3.0] * 40,
                        "flags": [32 if i % 2 else 64 for i in range(40)]})
    ok(v7_probe_feed(fl_)["mode"] == "real", "V7: feed probe recognises true buy/sell flags + volume")
    ok(v7_probe_feed(tk_)["mode"] == "quote", "V7: quote-only feed is labelled as an estimate")
    _V7["probe"] = {}                                    # let the test feeds above not leak into the run

    # estimator vs ground truth (small deterministic simulation: persistent latent flow, price impact)
    rg = np.random.default_rng(3)
    nb7, secs7 = 240, 240 * 60
    imb = np.zeros(secs7)
    for i_ in range(1, secs7):
        imb[i_] = 0.97 * imb[i_ - 1] + rg.normal(0, 0.12)
    pb = 1 / (1 + np.exp(-2 * imb))
    rate = rg.poisson(3.0, secs7)
    bys = rg.binomial(rate, pb)
    net7 = bys - (rate - bys)
    mid7 = 4000 + np.cumsum(0.0006 * net7 + rg.normal(0, 0.012, secs7))
    rows7, bd, ak = [], 3999.88, 4000.12
    for i_ in range(secs7):
        for j_ in range(2):
            if rg.random() > 0.5 and net7[i_] != 0:
                if net7[i_] > 0:
                    ak = round(max(ak + 0.01, mid7[i_] + 0.12), 2)
                else:
                    bd = round(min(bd - 0.01, mid7[i_] - 0.12), 2)
            else:
                bd, ak = round(mid7[i_] - 0.12, 2), round(mid7[i_] + 0.12, 2)
            rows7.append((t0_ + pd.Timedelta(seconds=i_ + j_ * 0.4), bd, ak))
    sb = np.arange(secs7) // 60
    m7 = pd.DataFrame({"time": pd.date_range(t0_, periods=nb7, freq="1min")})
    ms = pd.Series(mid7)
    m7["open"], m7["close"] = ms.groupby(sb).first().values, ms.groupby(sb).last().values
    m7["high"], m7["low"] = ms.groupby(sb).max().values + 0.05, ms.groupby(sb).min().values - 0.05
    m7["tick_volume"] = pd.Series(rate).groupby(sb).sum().values
    m7["atr"] = (m7["high"] - m7["low"]).rolling(14).mean().bfill()
    tb7 = pd.Series(bys).groupby(sb).sum().values
    ts7 = pd.Series(rate - bys).groupby(sb).sum().values
    cl7 = vf_classify_ticks(pd.DataFrame(rows7, columns=["time", "bid", "ask"]))
    vf_enrich_bars(m7, cl7)
    cr = float(np.corrcoef(m7["vshare"].values, tb7 / (tb7 + ts7))[0, 1])
    ok(cr > 0.6, f"V7: estimated buy-share tracks the true buy-share on a simulated tape (corr={cr:.2f})")

    # veto only when the calibrator trusts the flow; tie-break otherwise
    sv = dict(_V7["calib"])
    _V7["calib"].update(t=datetime.now(), trust=0.9, trust_c=0.9, trust_r=0.9)
    v_hi = vf_evaluate("sell", "reversal", mm, cls_, p_ - 0.8, p_ + 0.3, a_)
    _V7["calib"].update(trust=0.0, trust_c=0.0, trust_r=0.0)
    v_lo = vf_evaluate("sell", "reversal", mm, cls_, p_ - 0.8, p_ + 0.3, a_)
    ok(v_hi["veto"] and not v_hi["ok"], "V7: trusted flow + clear opposing push on real activity -> VETO")
    ok((not v_lo["veto"]) and v_lo["ok"] and v_lo["tie_break"], "V7: non-predictive flow -> no veto, tie-break only (bot is not silenced by noise)")
    ok("RANGE_BREAKOUT" in v5_evaluate_features(dict(base, regime="range", vf={"ok": True, "strong": False, "tie_break": True, "reasons": []})).codes,
       "V7: an unmeasured flow read waives no structural gate")
    _V7["calib"].clear(); _V7["calib"].update(sv)

    # pass-rate governor
    _V7["pass_hist"] = [0] * 40
    g_lo = v7_governor_offset()
    _V7["pass_hist"] = [1] * 40
    g_hi = v7_governor_offset()
    _V7["pass_hist"] = []
    ok(g_lo < 0 and g_hi > 0, "V7: governor relaxes a silent gate and tightens a rubber-stamp gate")

    # divergence: price lower low, flow higher low
    dv_ = pd.DataFrame({"low": np.r_[np.linspace(10, 9, 17), 9.5, 9.0, 8.8, 9.1, 9.2, 9.3, 9.4, 9.5, 9.6],
                        "high": np.linspace(11, 10, 26), "vtot": 100.0,
                        "vcvd": np.r_[np.linspace(0, -400, 17), -380, -300, -250, -230, -200, -180, -160, -150, -140]})
    ok(v7_cvd_divergence(dv_, 1, 0.5) > 0.0, "V7: lower price low + higher flow low = buy-side divergence")
    ok(v7_cvd_divergence(dv_.assign(vcvd=np.linspace(0, -800, 26)), 1, 0.5) == 0.0, "V7: flow confirming the low = no divergence")

    # volume-backed pullback is SHALLOWER, never deeper
    prx = vf_profile(mm, a_)
    lvl = p_ - 2.0
    sn = v7_snap_pullback("buy", lvl, p_, a_, {"vf_profile": prx})
    ok(lvl <= sn <= p_, "V7: snapped pullback stays between the old level and price")

    # calibrator refuses to trust noise
    rn = np.random.default_rng(9)
    nn = 1200
    cz = 4000 + np.cumsum(rn.normal(0, 0.3, nn))
    nz = pd.DataFrame({"time": pd.date_range(t0_, periods=nn, freq="1min"), "open": cz - rn.normal(0, .1, nn), "close": cz,
                       "tick_volume": rn.integers(80, 160, nn).astype(float)})
    nz["high"], nz["low"] = nz[["open", "close"]].max(axis=1) + 0.1, nz[["open", "close"]].min(axis=1) - 0.1
    nz["atr"] = (nz["high"] - nz["low"]).rolling(14).mean().bfill()
    vf_enrich_bars(nz, None)
    _V7["store"] = None
    cn = v7_calibrate(nz)
    ok(cn["trust"] < CFG.V7_TRUST_MIN + 0.15, f"V7: calibrator does not trust pure noise (trust={cn['trust']:.2f})")
    _V7["calib"].clear(); _V7["calib"].update(sv); _V7["store"] = None
    # ----------------------------------------------------------------- V7.1 tests
    def _m10_tape(direction: int, n_: int = 200, atr_: float = 5.0):
        tt = pd.date_range("2026-11-12 20:00", periods=n_, freq="10min")
        base_ = 3900.0 + direction * 0.30 * np.arange(n_)
        cl_ = base_ + np.random.default_rng(5).normal(0, 0.4, n_)
        df_ = pd.DataFrame({"time": tt, "open": cl_ - direction * 0.1, "close": cl_,
                            "high": cl_ + 0.8, "low": cl_ - 0.8, "atr": atr_})
        df_["vwap"] = df_["close"].rolling(60, min_periods=1).mean()
        return df_

    def _cache(direction: int):
        m10_ = _m10_tape(direction)
        m1_ = pd.DataFrame({"time": pd.date_range(m10_["time"].iloc[-1], periods=40, freq="1min"),
                            "close": float(m10_["close"].iloc[-1])})
        return {"m10": m10_, "m1": m1_, "liq_m10": {"eql": [], "eqh": []}, "sw_m10": []}

    dn_, up_ = v7_intraday_bias(_cache(-1)), v7_intraday_bias(_cache(+1))
    flat_ = v7_intraday_bias(_cache(0))
    ok(dn_["score"] <= -CFG.V7_IDB_STRONG, f"V7.1: falling day (below VWAP/open, EMAs down) -> strong SELLER bias ({dn_['score']:+.2f})")
    ok(up_["score"] >= CFG.V7_IDB_STRONG, f"V7.1: rising day -> strong BUYER bias ({up_['score']:+.2f})")
    ok(abs(flat_["score"]) < CFG.V7_IDB_MILD, f"V7.1: flat tape -> no bias ({flat_['score']:+.2f})")
    cdn = dict(_cache(-1), v7_idb=dn_)
    _i, al_b, op_b, _m = v7_bias_state(cdn, "buy")
    _i, al_s, op_s, _m = v7_bias_state(cdn, "sell")
    ok(op_b and not al_b and al_s and not op_s, "V7.1: on a falling day BUY is opposed and SELL is aligned")

    ctx_m10 = _cache(-1)
    lo_ = float(ctx_m10["m10"]["low"].iloc[:-3].min())
    ok(v7_level_significance("buy", lo_ - 0.5, ctx_m10) is not None, "V7.1: a sweep just under the day's low is SIGNIFICANT liquidity")
    ok(v7_level_significance("buy", lo_ + 40.0, ctx_m10) is None, "V7.1: a minor level far from any significant level is not")
    ok(v7_level_significance("buy", None, ctx_m10) is None, "V7.1: no swept level -> not significant")

    rv_b = dict(base, side="buy", kind="reversal", trig_kind="sweep", regime="trending",
                ctx=dict(base["ctx"], m1="bullish", m3="bullish", m10="bullish", htf={"15": "bullish", "16385": "bullish"}))
    ok("COUNTER_BIAS" in v5_evaluate_features(dict(rv_b, idb=-0.7, flags={"choch": True, "sig_liq": False})).codes,
       "V7.1: BUY against a strong seller day with CHoCH but a MINOR sweep -> blocked")
    ok("COUNTER_BIAS" in v5_evaluate_features(dict(rv_b, idb=-0.7, flags={"choch": False, "sig_liq": True})).codes,
       "V7.1: ... and with a big sweep but NO structure shift -> blocked")
    ok("COUNTER_BIAS" not in v5_evaluate_features(dict(rv_b, idb=-0.7, flags={"choch": True, "sig_liq": True})).codes,
       "V7.1: ... but CHoCH + significant sweep is allowed (the bot still finds real reversals)")
    ok("COUNTER_BIAS" not in v5_evaluate_features(dict(rv_b, idb=+0.7, flags={"choch": False, "sig_liq": False})).codes,
       "V7.1: BUY with a buyer day is not touched by the bias gate")
    ex_b = dict(base, side="buy", kind="expansion", trig_kind="displacement")
    ok("COUNTER_BIAS" in v5_evaluate_features(dict(ex_b, idb=-0.6)).codes, "V7.1: continuation entry against a strong day is blocked")

    st7 = V5Armed(sig=None, side="buy", origin=100.0, pullback=99.0, stop_price=94.0, target=104.0, entry_ref=100.0)
    lot7 = lambda risk, sl: 0.01
    bar7 = {"open": 99.2, "high": 100.2, "low": 98.9, "close": 100.0}
    a7, c7_, _ = v5_confirm_step(st7, bar7, 100.3, 1.0, 100.0, 0.24, 100.0, 100.0, lot7, prev_high=100.4, prev_low=98.5)
    ok(a7 == "WAIT", "V7.1: green candle that does NOT break the previous bar's high is not a confirmation")
    st7 = V5Armed(sig=None, side="buy", origin=100.0, pullback=99.0, stop_price=94.0, target=104.0, entry_ref=100.0)
    a7, c7_, _ = v5_confirm_step(st7, bar7, 100.3, 1.0, 100.0, 0.24, 100.0, 100.0, lot7, prev_high=99.9, prev_low=98.5)
    ok(a7 == "FIRE", "V7.1: green candle that closes above the previous bar's high confirms")
    st7 = V5Armed(sig=None, side="sell", origin=100.0, pullback=101.0, stop_price=106.0, target=96.0, entry_ref=100.0)
    sbar = {"open": 100.8, "high": 101.1, "low": 99.8, "close": 100.0}
    a7, _, _ = v5_confirm_step(st7, sbar, 99.7, 1.0, 100.0, 0.24, 100.0, 100.0, lot7, prev_high=101.5, prev_low=99.5)
    ok(a7 == "WAIT", "V7.1: SELL candle that does not break the previous bar's low is not a confirmation")

    sd_ = structural_stop_distance("buy", 3890.0, pd.DataFrame({"low": [3889.9] * 40, "high": [3890.2] * 40}), 0.4, 6.0, 0.24)
    ok(sd_["distance"] >= 0.65 * 6.0, f"V7.1: stop floor is at least 0.65xATR(M10) ({sd_['distance']:.2f})")
    ok(CFG.V7_CONFIRM_BREAK_PREV and CFG.V7_IDB_ENABLED, "V7.1: quality layer enabled")
    print(f"\nSELFTEST {'OK' if fails == 0 else 'FAILED (' + str(fails) + ')'}")
    return fails


def _v5_report():
    j = V5Journal()
    banner("V5 JOURNAL / GATE AUDIT", C.CYAN)
    print(j.audit_text())


class BatchState:
    def __init__(self):
        self.active = False
        self.signal: Optional[Signal] = None
        self.tickets: List[int] = []            # FILLED position tickets only
        self.opened_at: Optional[datetime] = None
        self.trail_state: Dict[int, Dict[str, float]] = {}
        self.bars_since_open = 0
        # Section C2: anti-chase pending-limit-with-timeout entry.
        self.pending_mode = False
        self.pending_order_tickets: List[int] = []   # PENDING order tickets awaiting fill/cancel
        self.planned_legs = 0                         # total legs this batch is meant to end up with
        # Constraint #3: partial-TP profit management (kept, NOT invalidation)
        self.partial_done = False
        # Section A1/E: set right before a bot-driven close (TARGET / partial)
        # so the real closing-reason classifier doesn't have to guess.
        self.close_reason_hint: Optional[str] = None

    def clear(self):
        self.__init__()


class Executor:
    def __init__(self, mt5c: MT5Client):
        self.mt5c = mt5c
        self.daily_start_balance = mt5c.get_balance()
        self.last_trade_date = datetime.now().date()
        self.last_exit_bar = None
        self.last_exit_side = None
        self.last_exit_loss = False
        self.last_exit_real_pnl: Optional[float] = None
        self.last_exit_n_deals = 0
        self.last_exit_reason: Optional[str] = None
        self.last_seen_pnl = None
        self._last_atr_m1 = 0.0
        self.v5: Optional["V5Sentinel"] = None   # V5.0 sentinel (set in main)

    def check_daily_limit(self) -> bool:
        """V6.0 — THE DAILY LOSS LIMIT IS REMOVED. This method now only keeps the
        day's starting balance for reporting and ALWAYS returns False (never halts).
        Protection comes from entry quality (the strict volume gate), per-trade
        risk sizing and the stop-loss on every position — not from refusing to
        trade after a bad stretch."""
        current_date = datetime.now().date()
        if current_date != self.last_trade_date:
            self.daily_start_balance = self.mt5c.get_balance()
            self.last_trade_date = current_date
            log(f"New trading day. Starting balance: ${self.daily_start_balance:.2f}", C.YELLOW, "INFO")
        return False

    # =========================================================================
    # V4.0 Priority 1 — real deal-based PnL / loss classification.
    # The old bug: `last_pnl` was sampled from a periodically-polled
    # positions_get() snapshot BEFORE manage() ran each cycle. When MT5's own
    # SL closed a batch silently between polls, the positions were already
    # gone by the time the bot looked, so last_pnl was always None for real
    # losses, and `loss = last_pnl is not None and last_pnl < LOSS_USD_PER_POS`
    # evaluated to False for every one of them. This pulls the ACTUAL closing
    # deals from history_deals_get() instead, so classification is accurate
    # whether the batch closed via our own _close_all(), a broker-side hard
    # SL, or a broker-side trailing-SL modification.
    # =========================================================================
    def _fetch_real_batch_pnl(self, tickets: List[int], since_dt: datetime) -> Dict[str, Any]:
        result: Dict[str, Any] = {"total_pnl": None, "n_deals": 0, "reasons": []}
        if not tickets:
            return result
        try:
            frm = since_dt - timedelta(minutes=CFG.REAL_PNL_LOOKUP_PAD_MIN)
            to = datetime.now() + timedelta(minutes=1)
            deals = mt5.history_deals_get(frm, to)
        except Exception as e:
            log(f"history_deals_get failed: {e}", C.RED, "ERROR")
            return result
        if deals is None:
            return result

        ticket_set = set(tickets)
        deal_entry_out = getattr(mt5, "DEAL_ENTRY_OUT", 1)
        total = 0.0
        n = 0
        reasons: List[Any] = []
        for d in deals:
            pos_id = getattr(d, "position_id", None)
            entry = getattr(d, "entry", None)
            if pos_id in ticket_set and entry == deal_entry_out:
                total += (float(getattr(d, "profit", 0.0)) +
                          float(getattr(d, "swap", 0.0)) +
                          float(getattr(d, "commission", 0.0)))
                n += 1
                reasons.append(getattr(d, "reason", None))

        if n == 0:
            return result  # couldn't find the closing deals -> caller falls back to a heuristic
        result["total_pnl"] = total
        result["n_deals"] = n
        result["reasons"] = reasons
        return result

    def _infer_broker_close_reason(self, batch: BatchState, real: Optional[Dict[str, Any]] = None) -> str:
        """V4.2 — root cause #2 of today's confusing log. `real["reasons"]`
        holds MT5's own DEAL_REASON_* code for the closing deal(s), fetched in
        _fetch_real_batch_pnl but never actually read — so a batch closed by
        its BROKER-SIDE TAKE-PROFIT (attached since V4.0k) fell through to
        this function and was labelled "HARD_SL" regardless. On 23-Sep, 10 of
        the day's 12 real wins carry `reason=HARD_SL` in the log despite a
        positive REAL_PNL — they were TP fills (or trail-locked exits)
        mislabelled as stop-outs. The win/loss accounting itself was always
        correct (it uses the real PnL sign, not this label), but the label is
        exactly what you'd read when auditing a day's trades, and it was
        lying. Now the real MT5 deal reason is used when available.
        """
        DEAL_REASON_SL = getattr(mt5, "DEAL_REASON_SL", 4)
        DEAL_REASON_TP = getattr(mt5, "DEAL_REASON_TP", 5)
        DEAL_REASON_SO = getattr(mt5, "DEAL_REASON_SO", 6)
        if real and real.get("reasons"):
            codes = [r for r in real["reasons"] if r is not None]
            if codes:
                if any(c == DEAL_REASON_TP for c in codes):
                    return "TARGET(broker_tp)"
                if any(c == DEAL_REASON_SO for c in codes):
                    return "STOP_OUT(margin)"
                if any(c == DEAL_REASON_SL for c in codes):
                    any_be = any(st.get("be") for st in batch.trail_state.values())
                    return "TRAILING_SL" if any_be else "HARD_SL"
        # Fall back to the old trail-state heuristic only if MT5 didn't give
        # us a usable reason code at all.
        any_be = any(st.get("be") for st in batch.trail_state.values())
        return "TRAILING_SL" if any_be else "HARD_SL"

    def _finalize_batch_close(self, batch: BatchState, bar_time):
        """V4.0 Priority 1/9 — the single place a batch's outcome is decided,
        using REAL deal history rather than an inferred snapshot. Arms the
        post-exit cooldown / no-flip debounce off the REAL result."""
        sig = batch.signal
        tickets = list(batch.tickets)
        side = sig.side if sig else None
        since = batch.opened_at or (datetime.now() - timedelta(hours=6))

        real = {"total_pnl": None, "n_deals": 0, "reasons": []}
        if CFG.REAL_PNL_LOOKUP_ENABLED:
            real = self._fetch_real_batch_pnl(tickets, since)

        if real["total_pnl"] is not None:
            loss = real["total_pnl"] < 0
            reason = batch.close_reason_hint or self._infer_broker_close_reason(batch, real)
            pnl_str = f"${real['total_pnl']:.2f}"
        else:
            # Fallback ONLY if the deal-history lookup genuinely failed/returned
            # nothing (e.g. history unavailable) — heuristic based on whether
            # ANY leg had already been walked to breakeven/profit by trailing.
            any_be = any(st.get("be") for st in batch.trail_state.values())
            loss = not any_be
            reason = batch.close_reason_hint or ("TRAILING_SL" if any_be else "HARD_SL(inferred)")
            pnl_str = "UNKNOWN (deal lookup unavailable — used trail-state fallback)"
            log("WARNING: real PnL lookup returned no deals — falling back to trail-state "
                "heuristic for win/loss classification. Verify MT5 history access if this repeats.",
                C.YELLOW, "WARN")

        self.last_exit_bar = bar_time
        self.last_exit_side = side
        self.last_exit_loss = bool(loss)
        self.last_exit_real_pnl = real["total_pnl"]
        self.last_exit_n_deals = real["n_deals"]
        self.last_exit_reason = reason

        cooldown_bars = CFG.COOLDOWN_BARS_AFTER_LOSS if loss else CFG.COOLDOWN_BARS_AFTER_WIN
        log(f"Batch CLOSED: reason={reason}  REAL_PNL={pnl_str}  n_deals={real['n_deals']}  "
            f"side={side}  loss={loss}  n_confirmations={getattr(sig, 'n_confirmations', 0)}  "
            f"-> cooldown={cooldown_bars} bars", C.BLUE, "EXIT")
        if self.v5 is not None:
            try:
                self.v5.on_trade_closed(sig, real["total_pnl"], reason, datetime.now(), bool(loss))
            except Exception as e:
                log(f"V5 on_trade_closed failed: {e}", C.YELLOW, "WARN")
        batch.clear()

    def cooldown_blocks(self, sig: Signal, bar_time) -> Optional[str]:
        if self.last_exit_bar is None:
            return None
        try:
            delta = (bar_time - self.last_exit_bar).total_seconds() / 60.0
        except Exception:
            delta = 99
        need = CFG.COOLDOWN_BARS_AFTER_LOSS if self.last_exit_loss else CFG.COOLDOWN_BARS_AFTER_WIN
        if delta < need:
            return f"cooldown {delta:.0f}/{need} bars after last exit (loss={self.last_exit_loss})"
        if self.last_exit_side and sig.side != self.last_exit_side and delta < CFG.NO_FLIP_BARS:
            return f"no-flip {self.last_exit_side}->{sig.side} for {CFG.NO_FLIP_BARS} bars"
        return None

    def place_batch(self, sig: Signal, batch: BatchState,
                    use_anti_chase: bool = False, pullback_price: Optional[float] = None) -> bool:
        if batch.active:
            log("Batch already active. Ignoring new signal.", C.YELLOW, "WARN")
            return False
        # V6.0 — last line of defence: NO order leaves this bot without a confirmed
        # volume read attached to the signal (entries are strictly volume-backed).
        if CFG.V6_ENABLED and not ((sig.ctx or {}).get("vf") or {}).get("ok"):
            log("REFUSED: signal carries no confirmed buyer/seller volume read — no volume, no entry.",
                C.RED, "WARN")
            return False

        sp = self.mt5c.spread_points()
        if sp > CFG.SPREAD_MAX_POINTS:
            log(f"Spread {sp} pts > max {CFG.SPREAD_MAX_POINTS}. Skipping.", C.YELLOW, "WARN")
            return False

        batch.signal = sig
        batch.opened_at = datetime.now()
        batch.bars_since_open = 0
        batch.close_reason_hint = None
        batch.partial_done = False
        batch.ext_count = 0
        batch.planned_legs = CFG.MAX_TRADES_PER_SIGNAL

        # Section C2: anti-chase entry. When the impulse is already extended
        # (or, for expansion, the regime is EXPLOSIVE), don't chase at market
        # — try a small pullback/retest limit first, with a guaranteed
        # market-fallback timeout so a qualified signal is NEVER skipped.
        if use_anti_chase and CFG.ANTI_CHASE_ENABLED and pullback_price is not None:
            log(f"Placing batch of {CFG.MAX_TRADES_PER_SIGNAL} via ANTI-CHASE pullback limit  "
                f"side={sig.side.upper()}  pullback={pullback_price:.{self.mt5c.digits}f}  "
                f"($SL={sig.sl_usd:.2f} dynamic)  timeout={CFG.ANTI_CHASE_TIMEOUT_BARS} bars  "
                f"exhaust_tgt={sig.exhaustion_target:.{self.mt5c.digits}f}", C.CYAN, "TRADE")
            if self._place_pending_limit(sig, batch, pullback_price, CFG.MAX_TRADES_PER_SIGNAL):
                batch.active = True
                vf_note_fire()
                return True
            log("Anti-chase pending-order placement produced 0 orders — falling back to an "
                "immediate market fill so the signal is never simply dropped.", C.YELLOW, "WARN")

        price = self.mt5c.current_price(sig.side)
        log(f"Placing batch of {CFG.MAX_TRADES_PER_SIGNAL} at MARKET  side={sig.side.upper()}  "
            f"price={price:.{self.mt5c.digits}f}  ($SL={sig.sl_usd:.2f} dynamic)  "
            f"exhaust_tgt={sig.exhaustion_target:.{self.mt5c.digits}f}", C.CYAN, "TRADE")
        tickets = self._fire_legs(sig, CFG.MAX_TRADES_PER_SIGNAL)
        if not tickets:
            log("Batch placement produced 0 filled trades.", C.RED, "ERROR")
            batch.clear()
            return False
        batch.active = True
        batch.tickets = tickets
        vf_note_fire()
        for t in tickets:
            batch.trail_state[t] = {"be": False, "locked": 0.0}
        return True

    def _fire_legs(self, sig: Signal, n: int, tag: str = "") -> List[int]:
        side = sig.side
        order_type = mt5.ORDER_TYPE_BUY if side == "buy" else mt5.ORDER_TYPE_SELL
        # V4.0h/i: the stop is the structural distance carried on the signal,
        # and the volume is the size that makes a full stop cost exactly 1R.
        # V3.8 re-derived the distance from a dollar figure at CFG.LOT here,
        # which is what made "1R" a different number on every trade.
        sl_dist = sig.sl_dist if sig.sl_dist > 0 else usd_to_price_distance(self.mt5c, sig.sl_usd, CFG.LOT)
        volume = sig.lot if sig.lot > 0 else CFG.LOT
        fill = self._pick_filling_mode()
        tickets: List[int] = []
        for k in range(n):
            price = self.mt5c.current_price(side)
            sl_price = price - sl_dist if side == "buy" else price + sl_dist
            if getattr(sig, "stop_price", 0.0) > 0:      # V5: honour the exact structural stop price
                sl_price = sig.stop_price
            sl_price = round(sl_price, self.mt5c.digits)
            # V4.0k: attach a REAL broker TP at the exhaustion target. V3.8
            # only watched for the target on its own 5-second poll, so a fast
            # spike into the target could print and retrace before the bot
            # ever looked. This also protects the target if the bot or the
            # connection dies mid-trade.
            tp_price = round(sig.exhaustion_target, self.mt5c.digits) if sig.exhaustion_target else 0.0

            req = {
                "action":     mt5.TRADE_ACTION_DEAL,
                "symbol":     CFG.SYMBOL,
                "volume":     volume,
                "type":       order_type,
                "price":      price,
                "sl":         sl_price,
                "tp":         tp_price,
                "deviation":  CFG.SLIPPAGE_POINTS,
                "magic":      CFG.MAGIC,
                "comment":    f"{sig.kind[:3]}{tag}-{k+1}",
                "type_time":  mt5.ORDER_TIME_GTC,
                "type_filling": fill,
            }

            debug(f"Sending Order {tag}{k+1}/{n} | Price: {price:.2f} | SL: {sl_price:.2f} | "
                  f"TP: {tp_price:.2f} | vol={volume} | 1R={sl_dist:.3f} "
                  f"(${price_distance_to_usd(self.mt5c, sl_dist, volume):.2f})", C.CYAN)

            r = mt5.order_send(req)
            if r is None:
                log(f"order_send returned None: {mt5.last_error()}", C.RED, "ERROR")
                continue
            if r.retcode != mt5.TRADE_RETCODE_DONE:
                log(f"Order {tag}{k+1} rejected retcode={r.retcode} comment={r.comment}", C.RED, "ERROR")
                continue
            tickets.append(r.order)
            log(f"  -> ticket {r.order}  filled @ {r.price:.{self.mt5c.digits}f}",
                C.GREEN, "OK")
            time.sleep(0.2)
        return tickets

    def _place_pending_limit(self, sig: Signal, batch: BatchState, level: float, n: int) -> bool:
        """Section C2 — place `n` legs as a pending limit at the pullback
        level, all sharing the same volatility-adjusted stop distance."""
        side = sig.side
        order_type = mt5.ORDER_TYPE_BUY_LIMIT if side == "buy" else mt5.ORDER_TYPE_SELL_LIMIT
        # V4.0h/i/k: same structural stop, derived volume and real TP as the
        # market path, so an anti-chase fill carries an identical risk plan.
        sl_dist = sig.sl_dist if sig.sl_dist > 0 else usd_to_price_distance(self.mt5c, sig.sl_usd, CFG.LOT)
        volume = sig.lot if sig.lot > 0 else CFG.LOT
        level = round(level, self.mt5c.digits)
        sl_price = round(level - sl_dist if side == "buy" else level + sl_dist, self.mt5c.digits)
        tp_price = round(sig.exhaustion_target, self.mt5c.digits) if sig.exhaustion_target else 0.0
        fill = self._pick_filling_mode()
        tickets: List[int] = []
        for k in range(n):
            req = {
                "action":     mt5.TRADE_ACTION_PENDING,
                "symbol":     CFG.SYMBOL,
                "volume":     volume,
                "type":       order_type,
                "price":      level,
                "sl":         sl_price,
                "tp":         tp_price,
                "deviation":  CFG.SLIPPAGE_POINTS,
                "magic":      CFG.MAGIC,
                "comment":    f"{sig.kind[:3]}-ac{k+1}",
                "type_time":  mt5.ORDER_TIME_GTC,
                "type_filling": fill,
            }
            r = mt5.order_send(req)
            if r is None:
                log(f"Pending order_send returned None: {mt5.last_error()}", C.RED, "ERROR")
                continue
            if r.retcode != mt5.TRADE_RETCODE_DONE:
                log(f"Pending order {k+1} rejected retcode={r.retcode} comment={r.comment}", C.RED, "ERROR")
                continue
            tickets.append(r.order)
            log(f"  -> pending order {r.order} placed @ {level:.{self.mt5c.digits}f} "
                f"(SL {sl_price:.{self.mt5c.digits}f})", C.GREEN, "OK")
            time.sleep(0.2)
        batch.pending_order_tickets = tickets
        batch.pending_mode = len(tickets) > 0
        return len(tickets) > 0

    def _check_arm_invalidation(self, sig: Signal, analyzer: "Analyzer") -> Optional[str]:
        """V4.5 — the core new judgment call of this release.

        While a signal is ARMED (waiting for its pullback fill), this checks
        whether the market has, in the meantime, produced DECISIVE evidence
        against it: a real displacement bar that closes beyond the signal's
        own origin price, in the OPPOSITE direction to the trade, by more
        than ARM_WATCH_INVALIDATION_ATR x ATR(M1).

        For a REVERSAL: the origin is the sweep/rejection point the reversal
        was betting the market was done pushing beyond. If price instead
        displaces cleanly past it (continuing the prior trend with real
        force, not just drifting a little), the "reversal" was actually a
        pullback within that trend — exactly the failure mode described as
        "price makes a retracement before proceeding in the direction it has
        been going, yet the bot treats it as a reversal." The fix is not to
        guess this in advance; it's to give the market a few bars to show its
        hand before committing money, and listen when it answers clearly.

        For an EXPANSION: the origin is the breakout point. If price snaps
        back through it with real displacement before the continuation entry
        ever filled, the breakout was a fakeout/liquidity grab, not genuine
        expansion — the exact pattern behind the 25-Sep 15:12 instant-
        reversal loss from an earlier review.

        Ordinary noise — a wick, a shallow pullback, one quiet bar against
        the trade — does NOT trip this: it requires both a real displacement
        bar (body-dominant, outsized range — the same is_displacement_bar
        test the entry logic itself uses) AND a close beyond the ATR buffer.
        Returns a reason string to cancel on, or None to keep waiting.
        """
        cache = analyzer.structure_cache
        m1 = cache.get("m1") if cache else None
        if m1 is None or len(m1) < 3:
            return None
        j = len(m1) - 2
        bar = m1.iloc[j]
        a1 = m1["atr"].iloc[j]
        if pd.isna(a1) or a1 <= 0:
            return None
        if not is_displacement_bar(bar, a1):
            return None

        origin = sig.origin_price
        buffer = CFG.ARM_WATCH_INVALIDATION_ATR * a1
        if sig.side == "buy":
            # Trade is betting UP. Invalidated by a real bearish displacement
            # bar closing meaningfully BELOW the origin it was betting held.
            if bar["close"] < bar["open"] and (origin - bar["close"]) > buffer:
                return (f"ARM_INVALIDATED: bearish displacement closed {bar['close']:.3f}, "
                        f"{(origin - bar['close']):.2f} pts below origin {origin:.3f} "
                        f"(>{buffer:.2f} xATR buffer) — the {sig.kind} thesis this {sig.side} was "
                        f"betting on no longer holds; this reads as trend resuming, not a reversal")
        else:
            if bar["close"] > bar["open"] and (bar["close"] - origin) > buffer:
                return (f"ARM_INVALIDATED: bullish displacement closed {bar['close']:.3f}, "
                        f"{(bar['close'] - origin):.2f} pts above origin {origin:.3f} "
                        f"(>{buffer:.2f} xATR buffer) — the {sig.kind} thesis this {sig.side} was "
                        f"betting on no longer holds; this reads as trend resuming, not a reversal")
        return None

    def _check_pending_fill_or_timeout(self, batch: BatchState, analyzer: Optional["Analyzer"] = None):
        """Section C2 — anti-chase/Arm&Watch lifecycle. Detects fills (a
        pending order disappears from orders_get() once triggered); on
        genuine invalidation (V4.5), cancels and ABANDONS the idea entirely;
        otherwise, on timeout, cancels whatever remains pending and releases
        the balance at MARKET — guaranteed fill, just tried for a better
        price and a sanity check first. A qualified signal is only ever
        skipped when the market itself produced decisive contrary evidence
        while we waited — never merely because time passed."""
        if not batch.pending_mode:
            return
        sig = batch.signal
        still_pending = []
        for t in batch.pending_order_tickets:
            o = mt5.orders_get(ticket=t)
            if o:
                still_pending.append(t)
        filled_count = len(batch.pending_order_tickets) - len(still_pending)
        batch.pending_order_tickets = still_pending

        if filled_count > 0:
            known = set(batch.tickets)
            candidates = [p for p in (mt5.positions_get(symbol=CFG.SYMBOL) or [])
                          if p.magic == CFG.MAGIC and p.ticket not in known]
            for p in candidates[:filled_count]:
                batch.tickets.append(p.ticket)
                batch.trail_state[p.ticket] = {"be": False, "locked": 0.0}
            log(f"Arm&Watch: {filled_count} pending leg(s) filled at the pullback level.", C.GREEN, "TRADE")

        if not batch.pending_order_tickets:
            batch.pending_mode = False
            return

        # V4.5 — check for decisive invalidation BEFORE checking timeout, so
        # a setup that's gone genuinely wrong is abandoned even if that
        # happens to be the same bar the timeout would otherwise release it.
        if CFG.ARM_WATCH_ENABLED and sig is not None and analyzer is not None:
            reason = self._check_arm_invalidation(sig, analyzer)
            if reason:
                log(f"{reason} — cancelling pending order(s), NOT releasing at market. "
                    f"This is the one case Arm&Watch can skip an already-qualified signal: "
                    f"the market itself argued against it while we waited for a better price.",
                    C.YELLOW, "WARN")
                for t in list(batch.pending_order_tickets):
                    mt5.order_send({"action": mt5.TRADE_ACTION_REMOVE, "order": t})
                batch.pending_order_tickets = []
                batch.pending_mode = False
                if batch.tickets:
                    # A partial fill already happened before invalidation was
                    # seen — real capital is at risk, so this goes through the
                    # normal close/real-PnL path like any other exit.
                    batch.close_reason_hint = "ARM_INVALIDATED"
                else:
                    # Nothing was ever filled — no capital was risked, so this
                    # is not a trade outcome at all. Reset immediately with no
                    # cooldown penalty (there is nothing to be cautious about
                    # recovering from) so the bot resumes scanning next bar.
                    log("No legs had filled — idea abandoned with zero capital risked. "
                        "Resuming scan immediately, no cooldown.", C.CYAN, "TRADE")
                    batch.clear()
                return

        if batch.bars_since_open >= CFG.ANTI_CHASE_TIMEOUT_BARS:
            log(f"Arm&Watch: pullback limit not (fully) filled within {CFG.ANTI_CHASE_TIMEOUT_BARS} "
                f"bars, and nothing invalidated the idea — cancelling remaining pending legs and "
                f"releasing at market (guaranteed fill; never skips a qualified signal on timeout "
                f"alone).", C.YELLOW, "TRADE")
            for t in list(batch.pending_order_tickets):
                mt5.order_send({"action": mt5.TRADE_ACTION_REMOVE, "order": t})
            n_remaining = max(0, batch.planned_legs - len(batch.tickets))
            batch.pending_order_tickets = []
            batch.pending_mode = False
            if n_remaining > 0 and sig is not None:
                filled = self._fire_legs(sig, n_remaining, tag="-mkt")
                for t in filled:
                    batch.tickets.append(t)
                    batch.trail_state[t] = {"be": False, "locked": 0.0}
                if not filled:
                    log("Arm&Watch market fallback produced 0 fills.", C.RED, "ERROR")

    def _check_partial_tp(self, sig: Signal, batch: BatchState, positions: List):
        """Constraint #3 — profit management, explicitly NOT invalidation.
        Only ever fires on a trade that is already working: banks ~40% of the
        batch once price has covered a meaningful fraction of the distance to
        the exhaustion target AND real profit is already locked in on the
        remaining legs. Logged distinctly (Section E) from full closes."""
        if batch.partial_done or len(positions) <= 1:
            return
        # V4.0m — banked at a fixed R multiple rather than at 50% of a target
        # that, under V3.8's 0.22R rule, was frequently worth less than the
        # stop. "Half way to a 0.4R target" is not profit management.
        ref = positions[0]
        price = self.mt5c.current_price("sell" if sig.side == "buy" else "buy")
        dist = (price - ref.price_open) if sig.side == "buy" else (ref.price_open - price)
        r_now = self._r_multiple(sig, ref, price)
        if r_now < CFG.PARTIAL_TP_AT_R:
            return
        pnl_usd = price_distance_to_usd(self.mt5c, dist, ref.volume)
        if pnl_usd < CFG.PARTIAL_TP_MIN_USD:
            return
        progress_frac = r_now / max(sig.planned_rr, 1e-9)

        n_close = max(1, min(len(positions) - 1, round(len(positions) * CFG.PARTIAL_TP_FRACTION)))
        to_close = positions[:n_close]
        log(f"PARTIAL-TP [profit management, NOT invalidation]: {progress_frac*100:.0f}% of the way to "
            f"exhaust_tgt ({sig.exhaustion_target:.{self.mt5c.digits}f}), ~${pnl_usd:.2f}/pos in profit. "
            f"Banking {n_close}/{len(positions)} positions, letting the rest ride to target/trail.",
            C.GREEN, "TRADE")
        self._close_all(to_close)
        batch.partial_done = True
        closed = {p.ticket for p in to_close}
        batch.tickets = [t for t in batch.tickets if t not in closed]

    def _log_post_entry_opposing_signal(self, sig: Signal, analyzer: Analyzer):
        """NON-NEGOTIABLE CONSTRAINT #2 — VISIBILITY ONLY. This method never
        closes, modifies, or otherwise acts on anything. It only logs a WARN
        line when a fresh opposing BOS/CHoCH backed by a real displacement
        candle appears after entry, so it's auditable in the next log review.
        Per the user's explicit instruction: trust the vetted entry and the
        stop-loss; the bot's job is to get the ENTRY right before money is
        committed, not to second-guess its own stop-loss afterward."""
        cache = analyzer.structure_cache
        if not cache:
            return
        m1 = cache.get("m1")
        if m1 is None or len(m1) < 5:
            return
        bos = detect_bos_choch(m1, cache.get("sw_m1", []), lookback_bars=3)
        if not bos:
            return
        opposing = ("dn" in bos["type"]) if sig.side == "buy" else ("up" in bos["type"])
        if not opposing:
            return
        i = len(m1) - 2
        bar = m1.iloc[i]
        a1 = m1["atr"].iloc[i]
        if pd.isna(a1) or a1 == 0:
            return
        if not is_displacement_bar(bar, a1):
            return
        against_color = (bar["close"] < bar["open"]) if sig.side == "buy" else (bar["close"] > bar["open"])
        if not against_color:
            return
        log(f"[VISIBILITY ONLY — no action taken] Fresh opposing {bos['type']} + displacement candle "
            f"against the open {sig.side.upper()} {sig.kind} batch. Per policy, holding to target/SL.",
            C.YELLOW, "WARN")

    def _pick_filling_mode(self):
        si = self.mt5c.symbol_info
        mode = si.filling_mode
        if mode & 1: return mt5.ORDER_FILLING_FOK
        if mode & 2: return mt5.ORDER_FILLING_IOC
        return mt5.ORDER_FILLING_RETURN

    def manage(self, batch: BatchState, analyzer: Analyzer, bar_time):
        if not batch.active:
            return

        # Section C2/V4.5: anti-chase/Arm&Watch pending-order lifecycle takes
        # priority over everything else until the batch actually has filled
        # legs.
        if batch.pending_mode:
            self._check_pending_fill_or_timeout(batch, analyzer)
            if not batch.active:
                # V4.5: _check_pending_fill_or_timeout already called
                # batch.clear() itself (a clean Arm&Watch abandonment with
                # zero capital risked) — nothing more to do this bar.
                return
            batch.bars_since_open += 1
            if not batch.tickets and not batch.pending_mode:
                log("Arm&Watch produced no fills at all — releasing batch lock.", C.RED, "ERROR")
                batch.clear()
            return

        positions = [p for p in (mt5.positions_get(symbol=CFG.SYMBOL) or [])
                     if p.magic == CFG.MAGIC and p.ticket in batch.tickets]
        if not positions:
            log("All batch positions closed. Determining real outcome...", C.BLUE, "EXIT")
            self._finalize_batch_close(batch, bar_time)
            return

        batch.bars_since_open += 1
        sig = batch.signal
        side = sig.side
        price = self.mt5c.current_price("sell" if side == "buy" else "buy")

        # keep a fresh ATR(M1) available to the chandelier trail
        try:
            c = analyzer.structure_cache
            if c and "m1" in c and "atr" in c["m1"].columns:
                a = c["m1"]["atr"].iloc[-1]
                if pd.notna(a) and a > 0:
                    self._last_atr_m1 = float(a)
        except Exception:
            pass

        # V4.1: V4.0 added a time stop, a stall stop and a structural-
        # invalidation exit here (V4.0n/o/p). That directly contradicted this
        # file's own pre-existing "NON-NEGOTIABLE CONSTRAINT #2" a few lines
        # below — a rule you had already set before I touched this bot — and
        # you have now confirmed you want it enforced literally: once a
        # sniper entry is taken, it is closed ONLY by its stop-loss or by
        # reaching the exhaustion-target region, nothing else. The three V4.0
        # exits are removed. Their code is deleted rather than left as
        # disabled CFG flags, so there is no dormant code path that can close
        # a trade early. If you ever want a time/stall/invalidation exit back,
        # ask for it explicitly — it will not be reintroduced silently.

        try:
            self._maybe_extend_target(sig, batch, positions, analyzer, price)
        except Exception as e:
            log(f"V6 target-extension check failed (ignored, trade unaffected): {e}", C.YELLOW, "WARN")

        exhausted = self._check_exhaustion(sig, analyzer, price)
        if exhausted:
            log(f"Exhaust TARGET REGION reached near {price:.{self.mt5c.digits}f} "
                f"(tgt={sig.exhaustion_target:.{self.mt5c.digits}f}). "
                f"Closing all {len(positions)} batch trades.", C.BLUE, "EXIT")
            batch.close_reason_hint = "TARGET"
            self._close_all(positions)
            self._finalize_batch_close(batch, bar_time)
            return

        # NON-NEGOTIABLE CONSTRAINT #2: a batch closes ONLY at the exhaustion
        # target (above) or the stop-loss (hard or trailing-locked, handled by
        # MT5 itself). There is NO code path here that closes early based on a
        # fresh opposing signal — that is logged for visibility only.
        if CFG.POST_ENTRY_VISIBILITY_LOG_ENABLED:
            self._log_post_entry_opposing_signal(sig, analyzer)

        # Constraint #3: partial-TP profit management (kept, NOT invalidation)
        if CFG.PARTIAL_TP_ENABLED:
            self._check_partial_tp(sig, batch, positions)
            positions = [p for p in (mt5.positions_get(symbol=CFG.SYMBOL) or [])
                         if p.magic == CFG.MAGIC and p.ticket in batch.tickets]
            if not positions:
                log("All batch positions closed via partial-TP sweep. Determining real outcome...",
                    C.BLUE, "EXIT")
                self._finalize_batch_close(batch, bar_time)
                return

        debug(f"--- MANAGING BATCH ({len(positions)} positions) hold-to-target ---", C.CYAN)
        for p in positions:
            self._apply_trailing(p, batch)

    # V4.1: _check_v40_exits (time stop, stall stop, structural invalidation)
    # deleted entirely, per instruction. A trade opened by this bot is now
    # closed exclusively by its stop-loss or by reaching the exhaustion
    # target region — see manage() above and _check_exhaustion() below.

    def _check_exhaustion(self, sig: Signal, analyzer: Analyzer, price: float) -> bool:
        """V3.2 HARD RULE, restated as NON-NEGOTIABLE CONSTRAINT #2: a batch
        closes ONLY when price reaches the exhaustion-target region, or when
        its stop-loss (hard/trailing-locked) is hit. No other exit path
        exists — early invalidation was removed entirely per the user's
        explicit instruction (see _log_post_entry_opposing_signal for the
        visibility-only logging that replaced it)."""
        cache = analyzer.structure_cache
        atr_m10 = 1.0
        if cache and "m10" in cache and "atr" in cache["m10"].columns:
            a = cache["m10"]["atr"].iloc[-1]
            if pd.notna(a) and a > 0:
                atr_m10 = float(a)
        band = atr_m10 * CFG.EXHAUST_REGION_ATR_FRAC

        if sig.side == "buy":
            hit = price >= (sig.exhaustion_target - band)
        else:
            hit = price <= (sig.exhaustion_target + band)

        if hit:
            log(f"Exhaustion TARGET hit: price={price:.3f} tgt={sig.exhaustion_target:.3f} band={band:.3f}",
                C.BLUE, "EXIT")
            return True
        return False

    # ------------------------------------------------------------------
    # V4.0 — everything below thinks in R. `sig.sl_dist` is 1R in price
    # units, so "0.9R" means the same thing whatever the volatility was
    # when the trade was planned.
    # ------------------------------------------------------------------
    def _r_unit(self, sig: Signal) -> float:
        if sig is not None and getattr(sig, "sl_dist", 0.0) > 0:
            return float(sig.sl_dist)
        return max(usd_to_price_distance(self.mt5c, getattr(sig, "sl_usd", CFG.SL_BASE_USD), CFG.LOT), 1e-9)

    def _r_multiple(self, sig: Signal, pos, price: float) -> float:
        side = "buy" if pos.type == mt5.ORDER_TYPE_BUY else "sell"
        dist = (price - pos.price_open) if side == "buy" else (pos.price_open - price)
        return dist / self._r_unit(sig)

    def _apply_trailing(self, pos, batch: BatchState):
        """V4.0l — rewritten from the USD ladder to an R-based chandelier.

        V3.8's ladder moved to break-even at a flat +$8, then locked
        TRAIL_LOCK_USD ($3) per TRAIL_STEP_USD ($4) of profit beyond that.
        The lock therefore trailed far behind price: in the 21-Sep log the
        18:37 entry printed "profit $12.46 -> SL trail lock $3.00" and duly
        closed for +$3.00 at 19:01, giving back 76% of an open winner. A
        trail that banks a quarter of what it sees is not protecting profit,
        it is donating it.

        The replacement: break even (plus costs) at BE_AT_R, then trail
        TRAIL_ATR_MULT x ATR(M1) behind the best price the trade has seen,
        with a hard floor of MIN_LOCK_R once TRAIL_START_R has been touched.
        The stop only ever moves in the trade's favour.
        """
        sig = batch.signal
        entry = pos.price_open
        side  = "buy" if pos.type == mt5.ORDER_TYPE_BUY else "sell"
        price = self.mt5c.current_price("sell" if side == "buy" else "buy")
        dist  = (price - entry) if side == "buy" else (entry - price)
        pnl_usd = price_distance_to_usd(self.mt5c, dist, pos.volume)
        r_unit = self._r_unit(sig)
        r_now = dist / r_unit

        st = batch.trail_state.setdefault(pos.ticket, {"be": False, "locked": 0.0, "peak_r": 0.0, "extreme": entry})
        st.setdefault("peak_r", 0.0)
        st.setdefault("extreme", entry)
        st["peak_r"] = max(st["peak_r"], r_now)
        v7_track_path(pos.ticket, r_now)
        st["extreme"] = max(st["extreme"], price) if side == "buy" else min(st["extreme"], price)

        self.last_seen_pnl = pnl_usd
        debug(f"Ticket {pos.ticket}: {r_now:+.2f}R (${pnl_usd:.2f}) | peak={st['peak_r']:+.2f}R | "
              f"BE={st['be']} | locked={st['locked']:+.2f}R", C.CYAN)

        atr_m1 = getattr(self, "_last_atr_m1", 0.0) or (r_unit * 0.5)

        # 1) Break-even + costs.
        if not st["be"] and r_now >= CFG.BE_AT_R:
            spread_dist = self.mt5c.spread_points() * self.mt5c.point
            buffer_dist = spread_dist + 0.05 * r_unit
            new_sl = round(entry + buffer_dist if side == "buy" else entry - buffer_dist, self.mt5c.digits)
            if self._modify_sl(pos, new_sl):
                st["be"] = True
                log(f"Ticket {pos.ticket}: {r_now:+.2f}R -> SL to break-even + costs @ {new_sl}",
                    C.GREEN, "TRADE")

        # 2) Chandelier trail, floored so a real runner can never be handed
        #    back for a token lock the way V3.8 did.
        if st["peak_r"] >= CFG.TRAIL_START_R:
            chandelier = (st["extreme"] - atr_m1 * CFG.TRAIL_ATR_MULT) if side == "buy" \
                else (st["extreme"] + atr_m1 * CFG.TRAIL_ATR_MULT)
            floor_lock = entry + CFG.MIN_LOCK_R * r_unit if side == "buy" else entry - CFG.MIN_LOCK_R * r_unit
            desired = max(chandelier, floor_lock) if side == "buy" else min(chandelier, floor_lock)
            cur_sl = pos.sl if pos.sl else (entry - r_unit if side == "buy" else entry + r_unit)
            improves = (desired > cur_sl + self.mt5c.point) if side == "buy" else (desired < cur_sl - self.mt5c.point)
            # never move the stop past current price
            safe = (desired < price) if side == "buy" else (desired > price)
            if improves and safe:
                new_sl = round(desired, self.mt5c.digits)
                if self._modify_sl(pos, new_sl):
                    locked_r = ((new_sl - entry) if side == "buy" else (entry - new_sl)) / r_unit
                    st["locked"] = locked_r
                    st["be"] = True
                    log(f"Ticket {pos.ticket}: peak {st['peak_r']:+.2f}R -> trail SL @ {new_sl} "
                        f"(locking {locked_r:+.2f}R)", C.GREEN, "TRADE")

    def _modify_sl(self, pos, new_sl: float, new_tp: Optional[float] = None) -> bool:
        # V6.0 FIX: the old request hard-coded "tp": 0.0, which DELETED the broker
        # take-profit the first time the stop moved to break-even. The TP is now
        # preserved (or replaced when the target is deliberately extended).
        tp = float(new_tp) if new_tp is not None else float(getattr(pos, "tp", 0.0) or 0.0)
        req = {
            "action":   mt5.TRADE_ACTION_SLTP,
            "symbol":   CFG.SYMBOL,
            "position": pos.ticket,
            "sl":       new_sl,
            "tp":       tp,
            "magic":    CFG.MAGIC,
        }
        r = mt5.order_send(req)
        if r is None or r.retcode != mt5.TRADE_RETCODE_DONE:
            log(f"Modify SL failed on ticket {pos.ticket}: "
                f"{r.retcode if r else 'None'} {r.comment if r else ''}", C.RED, "ERROR")
            return False
        return True

    def _maybe_extend_target(self, sig: Signal, batch: BatchState, positions, analyzer: Analyzer, price: float):
        """V6.0 — SMART EXHAUSTION. When price has covered most of the way to the
        target and buyer/seller volume is STILL pushing (no opposing dominance), do
        not hand the runner back at the old target: move the target out to the next
        volume-aware level and lock part of the open profit with the stop."""
        if not (CFG.V6_ENABLED and CFG.V6_EXT_ENABLED) or not positions:
            return
        if getattr(batch, "ext_count", 0) >= CFG.V6_EXT_MAX_COUNT:
            return
        s = 1 if sig.side == "buy" else -1
        entry = float(positions[0].price_open)
        tgt = float(sig.exhaustion_target)
        total, done = s * (tgt - entry), s * (price - entry)
        if total <= 0 or done / total < CFG.V6_EXT_PROGRESS:
            return
        cache = analyzer.structure_cache
        m1, m10 = cache.get("m1"), cache.get("m10")
        if m1 is None or m10 is None or "vbuy" not in m1.columns:
            return
        a1 = float(m1["atr"].iloc[-2]) if pd.notna(m1["atr"].iloc[-2]) else self._last_atr_m1
        if not a1 or a1 <= 0:
            return
        vf = vf_evaluate(sig.side, "expansion", m1, cache.get("vf_cls"), price - 0.6 * a1, price + 0.6 * a1, a1)
        contra = 1.0 - vf["share"]
        if vf["score"] < CFG.V6_EXT_MIN_SCORE or contra >= CFG.V6_CONTRA_VETO or vf["bar_share"] < 0.5:
            debug(f"V6 extend: flow not strong enough to extend (score={vf['score']:+.2f}, "
                  f"aligned={vf['share']*100:.0f}%) — target stands", C.GREY)
            return
        r_unit = self._r_unit(sig)
        hr = compute_headroom(sig.side, price, m1, m10, cache["sd_m10"], cache["liq_m10"], cache["sw_m10"])
        plan = vf_pick_target(sig.side, price, r_unit, a1, list(hr.get("all") or []),
                              cache.get("vf_profile"), vf["score"])
        if not plan["ok"] or s * (plan["target"] - tgt) < 0.4 * r_unit:
            debug(f"V6 extend: no worthwhile level beyond the current target ({plan.get('why')})", C.GREY)
            return
        lock_sl = entry + s * done * CFG.V6_EXT_LOCK_FRAC
        new_tp = round(float(plan["target"]), self.mt5c.digits)
        for p in positions:
            cur_sl = float(p.sl) if getattr(p, "sl", 0) else None
            better = (cur_sl is None) or (s * (lock_sl - cur_sl) > self.mt5c.point)
            safe = s * (price - lock_sl) > 0
            sl_to_use = round(lock_sl, self.mt5c.digits) if (better and safe) else (cur_sl if cur_sl else lock_sl)
            self._modify_sl(p, sl_to_use, new_tp)
        sig.exhaustion_target = float(new_tp)
        batch.ext_count = getattr(batch, "ext_count", 0) + 1
        log(f"V6 TARGET EXTENDED #{batch.ext_count}: volume still pushing ({vf_summary(vf, sig.side)}) — "
            f"target {tgt:.3f} -> {new_tp:.3f} ({plan['rr']:.2f}R from here), stop locks "
            f"{CFG.V6_EXT_LOCK_FRAC*100:.0f}% of open profit @ {lock_sl:.3f}", C.GREEN, "V6EXT")

    def _close_all(self, positions):
        fill = self._pick_filling_mode()
        for p in positions:
            side = "buy" if p.type == mt5.ORDER_TYPE_BUY else "sell"
            close_type = mt5.ORDER_TYPE_SELL if side == "buy" else mt5.ORDER_TYPE_BUY
            price = self.mt5c.current_price("sell" if side == "buy" else "buy")
            req = {
                "action":     mt5.TRADE_ACTION_DEAL,
                "symbol":     CFG.SYMBOL,
                "volume":     p.volume,
                "type":       close_type,
                "position":   p.ticket,
                "price":      price,
                "deviation":  CFG.SLIPPAGE_POINTS,
                "magic":      CFG.MAGIC,
                "comment":    "bot-close",
                "type_time":  mt5.ORDER_TIME_GTC,
                "type_filling": fill,
            }
            r = mt5.order_send(req)
            if r is None or r.retcode != mt5.TRADE_RETCODE_DONE:
                log(f"Close failed ticket {p.ticket}: {r.retcode if r else 'None'}",
                    C.RED, "ERROR")
            else:
                log(f"Closed ticket {p.ticket} @ {r.price:.{self.mt5c.digits}f}",
                    C.BLUE, "EXIT")


_stop = False

def _sigint(*_):
    global _stop
    _stop = True
    log("SIGINT received. Shutting down after current cycle...", C.YELLOW, "WARN")

signal.signal(signal.SIGINT, _sigint)


def main():
    banner("XAUUSDm EXPANSION & REVERSAL BOT (V7.1 — QUALITY ENTRIES: INTRADAY BIAS + STRUCTURE-BREAK CONFIRM + FLOW ENGINE)", C.CYAN)
    log(f"Symbol={CFG.SYMBOL}  Batch={CFG.MAX_TRADES_PER_SIGNAL}  "
        f"Refresh={CFG.STRUCTURE_REFRESH_MIN} min", C.WHITE, "INFO")
    # V4.0 — print the risk plan loudly at startup. Sizing is no longer a
    # constant lot: it is derived from the structural stop so that a full stop
    # always costs exactly RISK_PER_TRADE_USD. Check this line matches what
    # you intend BEFORE letting it run on a live account.
    log(f"RISK: mode={CFG.RISK_MODE}  1R=${CFG.RISK_PER_TRADE_USD:.2f}  "
        f"lot range {CFG.MIN_LOT}-{CFG.MAX_LOT} (derived from stop, step {CFG.LOT_STEP})  "
        f"stop=structural(swing +{CFG.STRUCT_SL_ATR_BUFFER}xATR(M1)+spread, "
        f"floor {CFG.SL_MIN_ATR_M1_MULT}xATR(M1), cap {CFG.SL_MAX_ATR_M10_MULT}xATR(M10))",
        C.YELLOW, "INFO")
    if CFG.RISK_MODE == "fixed_risk" and CFG.MAX_LOT > CFG.MIN_LOT:
        log(f"NOTE: a tight structural stop CAN size above {CFG.MIN_LOT} lots, up to {CFG.MAX_LOT}. "
            f"Set RISK_MODE='fixed_lot' or lower MAX_LOT to pin exposure.", C.YELLOW, "WARN")
    log(f"TARGETS: min {CFG.MIN_RR_EXPANSION}R expansion / {CFG.MIN_RR_REVERSAL}R reversal "
        f"(unchanged from V3.8's 0.22R headroom rule — same acceptance frequency, "
        f"target now placed off the real obstacle instead of a raw projection)  "
        f"BE@{CFG.BE_AT_R}R  trail@{CFG.TRAIL_START_R}R ({CFG.TRAIL_ATR_MULT}xATR, floor "
        f"{CFG.MIN_LOCK_R}R)  partial@{CFG.PARTIAL_TP_AT_R}R", C.YELLOW, "INFO")
    log("EXITS: a trade closes ONLY on its stop-loss or on reaching the exhaustion "
        "target region — no time stop, no stall stop, no invalidation exit. V6.0: the "
        "target is volume-aware and is EXTENDED (with profit locked) while buyer/seller "
        "volume still pushes; there is NO daily loss limit and NO circuit breaker.", C.YELLOW, "INFO")
    log(f"V7.1 QUALITY ENTRY: intraday-bias={CFG.V7_IDB_ENABLED} (strong>={CFG.V7_IDB_STRONG}) counter-trend reversals need "
        f"CHoCH + significant sweep | confirm must break previous bar={CFG.V7_CONFIRM_BREAK_PREV} | stop floor "
        f">={CFG.V7_SL_MIN_ATR_M10}xATR(M10) | noise VOLUME_RELEASE removed | trade telemetry (MFE/MAE) on", C.YELLOW, "INFO")
    log(f"V7 FLOW ENGINE: enabled={CFG.V6_ENABLED} estimator=quote-aggressor(+conf) shrunk to BVC (K={CFG.V7_SHRINK_K}) | "
        f"score>={CFG.V6_MIN_SCORE:.2f} strong>={CFG.V6_STRONG_SCORE:.2f} | veto z>={CFG.V7_VETO_Z} only on real activity and only when the "
        f"calibrator trusts the flow (trust>={CFG.V7_TRUST_MIN}) | pass-rate governor {CFG.V7_GOV_LOW:.0%}-{CFG.V7_GOV_HIGH:.0%} | "
        f"calibration horizon={CFG.V7_CALIB_HORIZON} bars | csv_log={CFG.V7_CSV_LOG}", C.YELLOW, "INFO")
    log(f"V6 VOLUME SENTINEL (thresholds re-scaled in V7): enabled={CFG.V6_ENABLED} min_share={CFG.V6_MIN_SHARE:.2f} "
        f"min_score={CFG.V6_MIN_SCORE:.2f} strong>={CFG.V6_STRONG_SCORE:.2f} contra_veto={CFG.V6_CONTRA_VETO:.2f} "
        f"min_net_rr={CFG.V6_MIN_NET_RR}R/{CFG.V6_MIN_NET_RR_STRONG}R(strong) target {CFG.V6_TARGET_BASE_R}-"
        f"{CFG.V6_TARGET_MAX_R}R zone_engine={CFG.V6_ZONE_ENGINE} tick_window={CFG.V6_TICK_SECONDS}s", C.YELLOW, "INFO")
    if CFG.V6_ENABLED and (not CFG.V5_ENABLED or CFG.V5_ENTRY_MODE != "confirm"):
        log("WARNING: V6 volume confirmation is wired through the V5 sentinel in 'confirm' mode. "
            "With V5 off, place_batch() will refuse every order (no volume read attached).", C.RED, "WARN")
    log(f"ARM & WATCH (V4.5): enabled={CFG.ARM_WATCH_ENABLED}  every signal is armed as a "
        f"pullback order and watched <= {CFG.ARM_WATCH_MAX_BARS} bars before release; cancelled "
        f"outright (not market-released) if a real displacement bar closes "
        f"{CFG.ARM_WATCH_INVALIDATION_ATR}xATR back through its own origin — this is the ONLY way "
        f"Arm&Watch can skip an already-qualified signal, and only on the market's own evidence.",
        C.YELLOW, "INFO")
    log(f"LIQUIDITY HIERARCHY (V4.5): a reversal sweep with a bigger untapped pool within "
        f"{CFG.LIQUIDITY_HIERARCHY_MAX_ATR}xATR beyond it needs the strong-trend confluence bar "
        f"({CFG.REVERSAL_MIN_CONFLUENCE_STRONG_TREND}/6), same as a fast or persistent trend.",
        C.YELLOW, "INFO")
    log(f"V5 SENTINEL: enabled={CFG.V5_ENABLED} entry={CFG.V5_ENTRY_MODE} min_net_rr={CFG.V5_MIN_NET_RR}R "
        f"risk={CFG.V5_RISK_PCT_EQUITY}% of equity (${CFG.V5_RISK_MIN_USD}-${CFG.RISK_PER_TRADE_USD}) cap "
        f"{CFG.V5_MAX_RISK_PCT_EQUITY}%  guard={CFG.V5_GUARD_ENABLED} (same-side {CFG.V5_SAMESIDE_MIN}m, "
        f"NO loss lock, NO daily halt — losses raise the volume bar instead)  "
        f"exits unchanged: SL or target only.", C.YELLOW, "INFO")
    log(f"vettor={CFG.VETTOR_ENABLED}  anti_chase={CFG.ANTI_CHASE_ENABLED}  "
        f"partial_tp={CFG.PARTIAL_TP_ENABLED}  debounce={CFG.DEBOUNCE_ENABLED}  "
        f"real_pnl_lookup={CFG.REAL_PNL_LOOKUP_ENABLED}", C.WHITE, "INFO")

    mt5c = MT5Client()
    if not mt5c.connect():
        return

    analyzer = Analyzer(mt5c)
    executor = Executor(mt5c)
    vettor   = SignalVettor(mt5c)
    batch    = BatchState()
    v5 = V5Sentinel(mt5c) if CFG.V5_ENABLED else None
    executor.v5 = v5
    if v5 is not None:
        log("V5 journal audit at startup:\n" + v5.journal.audit_text(), C.CYAN, "V5LOG")

    last_bar_time = None
    last_refresh  = datetime.min
    bar_fetch_fails = 0
    last_loop_ts = datetime.now()

    try:
        analyzer.refresh_structure()
        last_refresh = datetime.now()

        while not _stop:
            now = datetime.now()
            vf_heartbeat()
            stall = (now - last_loop_ts).total_seconds()
            if stall > CFG.V6_WATCHDOG_STALL_SEC:
                log(f"[WATCHDOG] main loop was silent for {stall:.0f}s (PC sleep / MT5 hang / network?). "
                    f"Open positions are protected by their broker SL/TP. Re-syncing now.", C.RED, "WARN")
            last_loop_ts = now

            if (now - last_refresh) >= timedelta(minutes=CFG.STRUCTURE_REFRESH_MIN):
                analyzer.refresh_structure()
                last_refresh = now

            bars = mt5c.get_bars(CFG.TF_ENTRY, 3)
            if bars is None or len(bars) < 2:
                bar_fetch_fails += 1
                if bar_fetch_fails >= CFG.V6_RECONNECT_AFTER_FAILS:
                    log(f"[WATCHDOG] {bar_fetch_fails} empty bar fetches in a row — re-initialising MT5", C.RED, "WARN")
                    try:
                        mt5.shutdown()
                        time.sleep(2)
                        mt5c.connect()
                    except Exception as e:
                        log(f"[WATCHDOG] reconnect attempt failed: {e}", C.RED, "ERROR")
                    bar_fetch_fails = 0
                time.sleep(CFG.POLL_SLEEP_SEC)
                continue
            bar_fetch_fails = 0

            newest_closed_time = bars["time"].iloc[-2]
            if last_bar_time is None:
                last_bar_time = newest_closed_time

            if newest_closed_time != last_bar_time:
                last_bar_time = newest_closed_time
                log(f"New M1 bar closed @ {newest_closed_time}  price={bars['close'].iloc[-2]:.3f}  "
                    f"spread={mt5c.spread_points()} pts",
                    C.WHITE, "DEBUG")

                # Section A1/A9/C2/E: manage() determines real closing PnL
                # itself (via history_deals_get) the moment a batch vanishes,
                # owns the anti-chase pending-order lifecycle and partial-TP,
                # and logs (never acts on) post-entry opposing signals.
                # V6.0: refresh bars + the full tick window + volume columns EVERY bar
                # (the exit manager's target-extension needs live volume too).
                try:
                    _refresh_market_data(mt5c, analyzer)
                except Exception as e:
                    log(f"V6 market-data refresh failed: {e}", C.YELLOW, "WARN")
                executor.manage(batch, analyzer, newest_closed_time)

                if not batch.active:
                    if executor.check_daily_limit():
                        time.sleep(CFG.POLL_SLEEP_SEC)
                        continue

                    # (m1 / m10 / ticks / volume columns were refreshed just above, once per bar)

                    m3_fresh = resample_ohlc(analyzer.structure_cache["m1"], 3)
                    if m3_fresh is not None and not m3_fresh.empty:
                        m3_fresh["atr"] = atr(m3_fresh, CFG.ATR_LEN)
                        for k in CFG.EMAS:
                            m3_fresh[f"ema{k}"] = ema(m3_fresh["close"], k)
                        m3_fresh["rsi"] = rsi(m3_fresh["close"], CFG.RSI_LEN)
                        analyzer.structure_cache["m3"] = m3_fresh
                        analyzer.structure_cache["sw_m3"] = find_swings(m3_fresh, CFG.FRACTAL_LEFT, CFG.FRACTAL_RIGHT)
                        analyzer.structure_cache["st_m3"] = structure_state(analyzer.structure_cache["sw_m3"])

                    armed_busy = False
                    if v5 is not None:
                        v5.update_shadows(analyzer.structure_cache.get("m1"))
                        if v5.armed is not None:
                            res = v5.step_armed(analyzer, executor, batch, newest_closed_time)
                            armed_busy = (res == "WAITING") or (res == "FIRED") or batch.active

                    sig = None if armed_busy else analyzer.detect()
                    if sig:
                        # Section D: the Signal Vettor — the richest pre-send
                        # check in the bot. CONFIRMS, FLIPS (to an
                        # independently-rescored opposite-side signal), or
                        # DROPS this bar's signal.
                        if CFG.VETTOR_ENABLED and sig.trig_kind not in ("vol-zone", "vol-surge"):
                            verdict, final_sig, note, _report = vettor.evaluate(sig, analyzer)
                        else:
                            verdict, final_sig, note = "CONFIRMED", sig, "vettor disabled"

                        if verdict == "DROPPED" or final_sig is None:
                            log(f"Vettor DROPPED signal: {note}", C.YELLOW, "WARN")
                        else:
                            block = executor.cooldown_blocks(final_sig, newest_closed_time)
                            if not block and v5 is not None:
                                v5dec = v5.gate(final_sig, datetime.now(), newest_closed_time, analyzer)
                                if v5dec.ok:
                                    log(f"V5 GATE {v5dec.summary()}", C.GREEN, "V5GATE")
                                else:
                                    block = "V5 GATE " + v5dec.summary()
                            if block:
                                log(f"Reject: {block}", C.YELLOW, "WARN")
                            else:
                                flip_tag = "[FLIPPED] " if verdict == "FLIPPED" else ""
                                log(f"*** SIGNAL CONFIRMED *** {flip_tag}{final_sig.kind.upper()} {final_sig.side.upper()} "
                                    f"score={final_sig.score:.2f} reason={final_sig.reason} "
                                    f"n_confirmations={final_sig.n_confirmations} sl_usd=${final_sig.sl_usd:.2f}  "
                                    f"regime={final_sig.regime_at_signal}  explosive={final_sig.explosive_flag}  "
                                    f"impulse_ext={final_sig.impulse_extension_atr:.2f}xATR",
                                    C.MAGENTA, "SIGNAL")

                                # V4.5 — ARM & WATCH, applied to EVERY
                                # confirmed signal (expansion or reversal),
                                # not just already-extended ones. Section C2's
                                # anti-chase mechanics (pullback-limit order,
                                # bar-counted timeout, guaranteed market
                                # release) are reused unchanged as the
                                # delivery mechanism; what's new is that it is
                                # no longer conditional on extension, and the
                                # watch loop now also checks for invalidation
                                # (see _check_arm_invalidation) rather than
                                # only fill-or-timeout. See the CFG.ARM_WATCH_*
                                # block for the full reasoning.
                                use_anti_chase = False
                                pullback_price = None
                                cache = analyzer.structure_cache
                                m1c = cache.get("m1") if cache else None
                                if CFG.ANTI_CHASE_ENABLED and m1c is not None and len(m1c) > 5:
                                    extended = final_sig.impulse_extension_atr >= CFG.EXPLOSIVE_IMPULSE_EXT_MIN
                                    forced_expansion = (final_sig.kind == "expansion" and final_sig.explosive_flag)
                                    atr_m1c = float(m1c["atr"].iloc[-1]) if pd.notna(m1c["atr"].iloc[-1]) else 0.0
                                    pullback_price = compute_pullback_level(final_sig.side, m1c, atr_m1c, cache)
                                    use_anti_chase = True
                                    log(f"Arm&Watch routing (V4.5, universal): extended={extended} "
                                        f"forced_expansion={forced_expansion} -> pullback={pullback_price:.3f}  "
                                        f"watch<= {CFG.ARM_WATCH_MAX_BARS} bars, invalidation beyond "
                                        f"{CFG.ARM_WATCH_INVALIDATION_ATR}xATR past origin {final_sig.origin_price:.3f} "
                                        f"cancels rather than releases at market",
                                        C.CYAN, "DEBUG")

                                if v5 is not None and CFG.V5_ENTRY_MODE == "confirm":
                                    v5.arm(final_sig, analyzer, newest_closed_time)
                                else:
                                    executor.place_batch(final_sig, batch, use_anti_chase, pullback_price)
                else:
                    pending_note = f", pending_mode={batch.pending_mode}" if batch.pending_mode else ""
                    log(f"Batch active ({len(batch.tickets)} tickets{pending_note}). No new signals scanned.",
                        C.GREY, "DEBUG")

            time.sleep(CFG.POLL_SLEEP_SEC)

    except Exception as e:
        log(f"FATAL: {e}\n{traceback.format_exc()}", C.RED, "ERROR")
    finally:
        mt5c.shutdown()
        banner("BOT STOPPED", C.YELLOW)


def _refresh_market_data(mt5c: MT5Client, analyzer: "Analyzer"):
    """V6.0 — one place that refreshes M1/M10 tails, the 75-minute tick window and
    the buy/sell volume columns + volume profile. Called once per closed M1 bar."""
    cache = analyzer.structure_cache
    if not cache:
        return
    ticks = mt5c.get_ticks(CFG.V6_TICK_SECONDS)
    cache["m1"] = _augment_tail(mt5c, cache.get("m1"), CFG.TF_ENTRY, ticks)
    cache["m10"] = _augment_tail(mt5c, cache.get("m10"), CFG.TF_STRUCT)
    vf_attach(cache, ticks)


def _augment_tail(mt5c: MT5Client, cached: Optional[pd.DataFrame], tf,
                  ticks: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    n = CFG.BARS_M1 if tf == CFG.TF_ENTRY else CFG.BARS_M10
    fresh = mt5c.get_bars(tf, n)
    if fresh is None:
        return cached
    fresh["atr"]  = atr(fresh, CFG.ATR_LEN)
    for k in CFG.EMAS:
        fresh[f"ema{k}"] = ema(fresh["close"], k)

    fresh["ma85"] = fresh["close"].rolling(window=CFG.MA_85).mean()
    fresh["ma160"] = fresh["close"].rolling(window=CFG.MA_160).mean()

    fresh["rsi"]  = rsi(fresh["close"], CFG.RSI_LEN)
    fresh["roc5"] = roc(fresh["close"], 5)
    if tf == CFG.TF_STRUCT:
        fresh["adx"]  = adx(fresh, CFG.ADX_LEN)
        _, _, _, bw = bollinger(fresh["close"], CFG.BB_LEN, CFG.BB_STD)
        fresh["bb_bw"] = bw
        fresh["vwap"] = session_vwap(fresh)
    else:
        fresh["vwap"] = session_vwap(fresh)
        if ticks is None:
            ticks = mt5c.get_ticks(CFG.V6_TICK_SECONDS)
        fresh["delta"] = bar_delta_from_ticks(ticks, fresh)
        fresh["cvd"]   = fresh["delta"].cumsum()
        fresh["cvd_roc"] = roc(fresh["cvd"].replace(0, np.nan).ffill().fillna(1.0), 5)
        fresh["slope21"] = slope(fresh["close"], 21)
    return fresh


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(1 if _v5_selftest() else 0)
    elif "--report" in sys.argv:
        _v5_report()
    else:
        main()