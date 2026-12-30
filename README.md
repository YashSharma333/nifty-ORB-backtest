# Nifty 50 Opening Range Breakout Backtest

## Goal
Test a simple intraday strategy with trading costs and check whether the results hold up.

## Data
| Item | Detail |
|---|---|
| Index | Nifty 50 spot |
| Candle size | 5 minutes |
| Source | Yahoo Finance (`yfinance`) |
| Period | 30 Sep to 29 Dec 2026 (60 trading days) |
| Data gap | 15 Oct, 11:45 to 11:55 (3 candles) |
| Saved file | `nifty_5min.csv` |
| Backtest cut-off | Data up to 29 Dec 2026 |

## Strategy rules
| Item | Rule |
|---|---|
| Opening range | High and low of the first 15 minutes (main rule) |
| Buy | A candle closes above the range high |
| Sell (short) | A candle closes below the range low |
| Entry price | Next candle's open |
| Stop loss | Other side of the range |
| Exit | Stop loss, or the 15:15 open |
| Trades | Maximum 1 per day |

## Assumptions
| Item | Value |
|---|---|
| Position size | 1 lot = 65 units |
| Starting capital | ₹3,00,000 |
| Cost | 5 points (₹325) per trade, buy and sell together |
| Slippage | Not modelled separately |

## Main results (15-minute range)
| Measure | Value |
|---|---|
| Trades | 59 (33 buy, 26 sell) |
| Gross P&L | ₹94,786 |
| Total cost | ₹19,175 |
| Net P&L | ₹75,611 |
| Return on capital | 25.2% in 60 days |
| Win rate | 52.5% |
| Average win / average loss | ₹8,770 / -₹7,010 |
| Win/loss ratio | 1.25 |
| Profit factor | 1.39 |
| Average R | 0.12 |
| Max drawdown | ₹42,409 (11.5%) |
| Recovery factor | 1.78 |
| Longest win / loss streak | 6 / 5 |
| Lowest capital | ₹2,80,848 |

## Where the strategy loses
| Group | Trades | Net P&L |
|---|---|---|
| Stop loss exits | 22 | -₹1,72,952 |
| Time exits | 37 | +₹2,48,563 |
| Buy trades | 33 | +₹51,425 |
| Sell trades | 26 | +₹24,186 |

It made ₹89,833 in the first 40 days and **lost ₹14,222 in the last 20 days**.

## Comparison: opening range (5-point cost)
| Minutes | 10 | 15 (main) | 20 | 30 | 45 |
|---|---|---|---|---|---|
| Trades | 60 | 59 | 59 | 59 | 57 |
| Net P&L (₹) | 63,612 | 75,611 | 1,06,613 | 1,14,247 | 87,740 |
| Return | 21.2% | 25.2% | 35.5% | 38.1% | 29.2% |
| Win rate | 50.0% | 52.5% | 54.2% | 57.6% | 59.6% |
| Profit factor | 1.31 | 1.39 | 1.62 | 1.81 | 1.71 |
| Average R | 0.11 | 0.12 | 0.16 | 0.15 | 0.08 |
| Max drawdown (₹) | 44,359 | 42,409 | 42,409 | 28,542 | 26,793 |
| First 40 days (₹) | 86,043 | 89,833 | 1,14,058 | 1,08,767 | 77,363 |
| Last 20 days (₹) | -22,431 | -14,222 | -7,445 | 5,480 | 10,378 |

## Comparison: cost per trade (net P&L in ₹)
| Points | 10 min | 15 min | 20 min | 30 min | 45 min |
|---|---|---|---|---|---|
| 0 | 83,112 | 94,786 | 1,25,788 | 1,33,422 | 1,06,265 |
| 5 | 63,612 | 75,611 | 1,06,613 | 1,14,247 | 87,740 |
| 10 | 44,112 | 56,436 | 87,438 | 95,072 | 69,215 |
| 20 | 5,112 | 18,086 | 49,088 | 56,722 | 32,165 |
| 30 | -33,888 | -20,264 | 10,738 | 18,372 | -4,885 |
| 40 | -72,888 | -58,614 | -27,612 | -19,978 | -41,935 |

## How I checked
| Check | Result |
|---|---|
| Duplicate rows, missing values | None |
| Candles outside market hours, invalid candles | None |
| 15 Oct data gap | Trades were entered before it, and nearby prices were over 300 points above the stop |
| Downloading the data again | The 60-day window moved by 2 days, and 15-minute net P&L changed from ₹89,872 to ₹75,611 |
| 6 Nov BUY, checked on Kite 5-minute chart | Entry, stop and time matched |
| 4 Dec SELL, checked on Kite | Entry and side matched. Stop was 25,683.85 (Yahoo) against 25,699.6 (Kite), so the 10:10 stop-out does not occur on Kite data. It was hit at 10:15 instead |

## Conclusion
The main rule was profitable over 60 days, but it lost money in the last 20 days and becomes a loss between 20 and 30 points of cost. Longer ranges did better, but I saw this only after testing, so it is not proof. This is not a proven strategy.

## Limitations
- Only 60 days of data
- Spot index used; rupee figures approximate 1 futures lot. Options would give very different results
- No separate slippage
- Drawdown counts closed trades only
- Results depend on the data source: Yahoo and Kite prices differ, which can change stop-loss time and loss

## Files
| File | Purpose |
|---|---|
| `downloader.py` | Adds new candles to the saved data |
| `results.xlsx` | Summary and trades for each range |
| `data_validate.py` | Checks the data |
| `backtest.py` | Runs the strategy |
| `trade_log_*.csv` | Every trade, one file per range |
| `requirements.txt` | Libraries needed |

## How to run
```bash
pip install -r requirements.txt
python data_validate.py
python backtest.py
```

To add newer candles, run `python downloader.py`. The backtest still uses data up to 29 Dec 2026, so the results above stay the same. Remove that date filter in `backtest.py` to test newer data.