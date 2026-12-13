"""Replay the actual ETH paper account using public quarter-hour observations."""

import argparse
import math
from pathlib import Path

import pandas as pd
from paper_core import HOUR, SLIP, Broker, account
from phase2_study import CONTROL, START, fetch, history


def replay_paper(frame, start, monthly):
    hourly = (
        frame.resample("1h")
        .agg({"o": "first", "h": "max", "l": "min", "c": "last", "fund": "sum"})
        .rename(columns={"fund": "funding"})
    )
    hourly["t"] = [t.value // 10**6 for t in hourly.index]
    candles = hourly.to_dict("records")
    begin = frame.index.get_loc(start)
    state = account(start.value // 10**6, monthly)
    market = frame.to_numpy()
    halt = ""
    max_dd = slippage = trades = 0
    logs = []
    last = 100.0
    for i in range(begin, len(frame) + 1):
        now = state["started"] + (i - begin) * HOUR // 4
        final = i == len(frame)
        price = market[i - 1, 3] if final else market[i, 0]
        broker = Broker(state, now, price, price)
        if state["position"]:
            o, h, l = market[i - 1, :3]
            broker.protect(l, h, o)
        if final and state["position"]:
            broker.trade(-state["position"], "end")
        if i > begin and i % 96 == 0:
            equity = state["cash"] + state["position"] * (
                market[i - 1, 3] - state["entry"]
            )
            net = equity - (i - begin) / 96 * monthly * 12 / 365
            logs.append(
                {
                    "utc": frame.index[i - 1].date(),
                    "daily_pnl": net - last,
                    "net": net,
                    "trading": equity,
                    "trades": trades,
                }
            )
            last = net
        if final or state["halt"]:
            broker.mark()
        else:
            review = i % 4 == 0
            j = i // 4
            broker.step(
                candles[j - (500 if review else 1) : j],
                rate=market[i, 4],
                review=review,
                retrospective=False,
            )
            if state["halt"]:
                halt = str(pd.Timestamp(now, unit="ms"))
        for order in broker.orders:
            price_before = order["price"] / (1 + math.copysign(SLIP, order["quantity"]))
            slippage += abs(order["quantity"] * price_before) * SLIP
            trades += order["reason"] == "Einstieg"
        max_dd = max(max_dd, state["drawdown"])
    days = pd.DataFrame(logs)
    targets = (days.daily_pnl >= days.trading.shift(fill_value=100) * 0.002).sum()
    return {
        "start": start.date(),
        "days": len(days),
        "monthly": monthly,
        "halt_utc": halt,
        "gross_end": state["equity"] + state["fees"] + slippage + state["funding"],
        "fees": state["fees"],
        "slippage": slippage,
        "funding": state["funding"],
        "trading_end": state["equity"],
        "overhead": state["overhead"],
        "net_end": state["net"],
        "max_drawdown_pct": -100 * max_dd,
        "economic_daily_pct": 100 * ((state["net"] / 100) ** (1 / len(days)) - 1)
        if state["net"] > 0
        else None,
        "target_days": targets,
        "trades": trades,
    }, days


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/phase2study"))
    parser.add_argument("--out", type=Path, default=Path("results/phase2study"))
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    fetch(args.data, "ETHUSDT")
    frame = history(args.data, "ETHUSDT")
    reports = []
    for start in [START, CONTROL]:
        for monthly in [0, 1]:
            row, daily = replay_paper(frame, start, monthly)
            reports.append(row)
            if start == START and monthly == 1:
                daily.to_csv(args.out / "paper_daily.csv", index=False)
    report = pd.DataFrame(reports)
    report.to_csv(args.out / "paper_replay.csv", index=False, float_format="%.9g")
    print(report.to_string(index=False))


if __name__ == "__main__":
    main()
