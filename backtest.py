import pandas as pd
from datetime import time

df = pd.read_csv("nifty_5min.csv", parse_dates=["Datetime"])
df = df[df["Datetime"].dt.strftime("%Y-%m-%d") <= "2026-12-29"]

EXIT_TIME = time(15, 15)
LOT_SIZE = 65
COST_POINTS = 5          # assumed cost per trade, in points
START_CAPITAL = 300000   # assumption
RANGES = [2, 3, 4, 6, 9]   # candles: 10, 15, 20, 30, 45 minutes
COSTS = [0, 5, 10, 20, 30, 40]   # points per trade
# MAIN_RANGE = 3           # 3 candles = 15 minutes (main rule)


# 1. Strategy for one day
def trade_one_day(day, n):
    # Opening range = first n candles
    range_high = day.iloc[:n]["High"].max()
    range_low  = day.iloc[:n]["Low"].min()

    # ENTRY: wait for a candle to close outside the range
    for i in range(n, len(day) - 1):
        close = day.iloc[i]["Close"]
        nxt = day.iloc[i + 1]          # we enter on this candle

        if nxt["Datetime"].time() >= EXIT_TIME:
            return None                # too late to enter

        if close > range_high:
            side, stop = "BUY", range_low
        elif close < range_low:
            side, stop = "SELL", range_high
        else:
            continue                   # no signal, check next candle

        entry = nxt["Open"]

        # EXIT: check each candle from entry onwards
        for j in range(i + 1, len(day)):
            c = day.iloc[j]

            if c["Datetime"].time() >= EXIT_TIME:
                exit_price, reason = c["Open"], "Time exit"
                break
            if side == "BUY" and c["Low"] <= stop:
                exit_price, reason = min(stop, c["Open"]), "Stop loss"
                break
            if side == "SELL" and c["High"] >= stop:
                exit_price, reason = max(stop, c["Open"]), "Stop loss"
                break
        else:                          # data ended early
            exit_price, reason = day.iloc[-1]["Close"], "Data end"

        points = exit_price - entry if side == "BUY" else entry - exit_price

        return {"date": nxt["Datetime"].date(), "side": side,
                "entry_time": nxt["Datetime"].time(), "entry": entry,
                "stop": stop,
                "exit_time": c["Datetime"].time(), "exit": exit_price,
                "reason": reason, "points": points}

    return None                        # no breakout that day


# 2. Run the strategy on every day
def run_backtest(n):
    trades = []
    for date, day in df.groupby(df["Datetime"].dt.date):
        result = trade_one_day(day, n)
        if result:
            trades.append(result)

    log = pd.DataFrame(trades)

    log["gross_rs"] = log["points"] * LOT_SIZE
    log["cost_rs"] = COST_POINTS * LOT_SIZE
    log["net_rs"] = log["gross_rs"] - log["cost_rs"]
    log["total_rs"] = log["net_rs"].cumsum()
    log["drawdown"] = log["total_rs"] - log["total_rs"].cummax().clip(lower=0)
    log["risk_rs"] = (log["entry"] - log["stop"]).abs() * LOT_SIZE
    log["R"] = log["net_rs"] / log["risk_rs"]

    return log


# 3. Streaks, capital and risk ratios
def extra_stats(log):
    win = log["net_rs"] > 0
    group = (win != win.shift()).cumsum()
    streaks = log.groupby(group)["net_rs"].agg(["count", "sum"])
    win_s = streaks[streaks["sum"] > 0]
    loss_s = streaks[streaks["sum"] < 0]

    equity = START_CAPITAL + log["net_rs"].cumsum()
    peak = equity.cummax().clip(lower=START_CAPITAL)
    dd_pct = (equity - peak) / peak * 100

    net = log["net_rs"].sum()
    gains = log.loc[win, "net_rs"].sum()
    losses = abs(log.loc[~win, "net_rs"].sum())

    return {
        "start_capital": START_CAPITAL,
        "end_capital": round(START_CAPITAL + net),
        "return_pct": round(net / START_CAPITAL * 100, 1),
        "lowest_capital": round(min(equity.min(), START_CAPITAL)),
        "max_drawdown_pct": round(dd_pct.min(), 1),
        "longest_win_streak": win_s["count"].max(),
        "longest_loss_streak": loss_s["count"].max(),
        "best_streak_gain_rs": round(win_s["sum"].max()),
        "worst_streak_loss_rs": round(loss_s["sum"].min()),
        "profit_factor": round(gains / losses, 2),
        "recovery_factor": round(net / abs(log["drawdown"].min()), 2),
    }


# 4. Compare different opening ranges
summary = []
with pd.ExcelWriter("results.xlsx") as writer:
    for n in RANGES:
        log = run_backtest(n)
        log.to_excel(writer, sheet_name=f"Range_{n * 5}mins", index=False)

        wins = log.loc[log["net_rs"] > 0, "net_rs"]
        losses = log.loc[log["net_rs"] < 0, "net_rs"]

        summary.append({
            "range_minutes": n * 5,
            "trades": len(log),
            "long_pct": round((log["side"] == "BUY").mean() * 100, 1),
            "short_pct": round((log["side"] == "SELL").mean() * 100, 1),
            "gross_pnl": round(log["gross_rs"].sum(), 2),
            "total_cost": round(log["cost_rs"].sum(), 2),
            "net_pnl": round(log["net_rs"].sum(), 2),
            "win_rate": round((log["net_rs"] > 0).mean() * 100, 1),
            "avg_win_rs": round(wins.mean(), 2),
            "avg_loss_rs": round(losses.mean(), 2),
            "win_loss_ratio": round(wins.mean() / abs(losses.mean()), 2),
            "avg_risk_rs": round(log["risk_rs"].mean(), 2),
            "avg_R": round(log["R"].mean(), 2),
            "profit_per_rs_risked": round(log["net_rs"].sum() / log["risk_rs"].sum(), 2),
            "max_total_profit": round(log["total_rs"].max(), 2),
            "max_drawdown": round(log["drawdown"].min(), 2),
            **extra_stats(log)
        })

    table = pd.DataFrame(summary)
    table.to_excel(writer, sheet_name="Summary", index=False)

print(table.T)


# 5. Trade log, cost test and loss breakdown for every range
for n in RANGES:
    log = run_backtest(n)
    log.to_csv(f"trade_log_{n * 5}min.csv", index=False)

    print(f"\n===== {n * 5}-minute opening range =====")

    print("\nCost test")
    for cost in COSTS:
        net = ((log["points"] - cost) * LOT_SIZE).sum()
        print(cost, "points -> Rs", round(net))

    print("\nBy exit reason")
    print(log.groupby("reason")["net_rs"].agg(["count", "sum"]))

    print("\nBy side")
    print(log.groupby("side")["net_rs"].agg(["count", "sum"]))

dates = sorted(df["Datetime"].dt.date.unique())
cut = dates[40]                 # first 40 days vs last 20

print("\n===== Held-out test =====")
for n in RANGES:
    log = run_backtest(n)
    first = log[log["date"] < cut]["net_rs"].sum()
    last = log[log["date"] >= cut]["net_rs"].sum()
    print(f"{n * 5} min | first 40 days: {round(first)} | last 20 days: {round(last)}")