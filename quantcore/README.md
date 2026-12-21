# quantcore

Research-only core for strategy studies. It reads public Bybit market data and
simulates locally. It has no account access and no order route, and it does
not touch the gateway, the paper workers or their databases.

```sh
python -m pip install numpy pandas
python -B -m unittest quantcore.test_quantcore
python -m quantcore fetch --end 2026-12-19     # frozen snapshot with a SHA-256 manifest
python -m quantcore check                      # verify digests, count data problems
python -m quantcore study trend cross funding carry
python -m quantcore study trend cross funding carry   # second pass: all trials counted
python -m quantcore combine
```

- `data.py` downloads daily bars for every USDT perpetual including closed
  contracts, funding for point-in-time universe members, and BTC/ETH spot.
- `engine.py` fills target weights at a later open with fee, spread, impact,
  funding, lot steps, exchange minimums, a gross limit and a liquidation test.
  Skipped and reduced orders are recorded as events.
- `strategies.py` holds four rule classes behind one `weights(panel)` interface.
- `stats.py` reports the metrics, a stationary bootstrap, deflated Sharpe,
  overfitting probability and walk-forward selection.
- `registry.py` appends every simulated variant to `registry.jsonl` and seals
  all bars from 2025-12-19. Opening them needs a written reason.
- `lifecycle.py` defines the stage gates. Code can advance a strategy to
  LIVE_CANDIDATE at most; real-money stages need a recorded human decision.

## Result on development bars (2021-01-01 to 2025-12-18, 500 USDC)

No rule passes the backtest gate. Trend 0.28 net Sharpe with a 24% drawdown,
cross-sectional momentum 0.12, cross-sectional funding -0.40. The BTC/ETH
cash-and-carry earns about 3.9% a year with nine trades. No bootstrap sample
of any family reaches 6.18% a month.

## Limits

Daily bars only. A fill at the next open equals the decision price in a 24/7
market, so the one-day-late stress is the honest lower bound. Spread and
impact are assumptions, not observed books. Current lot filters are applied
to the past. The carry Sharpe ratio is inflated: both legs are marked at
daily closes and venue, basis-gap and collateral risks are not simulated.
The deflated Sharpe hurdle pools unrelated families and is therefore too
high for the carry family. Earlier studies in this repository already
looked at 2023 to 2026 for trend rules.
