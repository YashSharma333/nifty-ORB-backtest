import os
import pandas as pd
import yfinance as yf

FILE = "nifty_5min.csv"

# 1. Ask Yahoo for the last 60 days
new = yf.Ticker("^NSEI").history(period="60d", interval="5m")

# stop safely if nothing came back
if new.empty:
    raise SystemExit("Yahoo returned no data. Try again later.")

new.index.name = "Datetime"
new = new.reset_index()

# 2. Skip a candle that is still forming
now = pd.Timestamp.now(tz="Asia/Kolkata")
new = new[new["Datetime"] + pd.Timedelta(minutes=5) <= now]

# 3. Add only new candles to the saved file
if os.path.exists(FILE):
    old = pd.read_csv(FILE, parse_dates=["Datetime"])
    old["Datetime"] = old["Datetime"].dt.tz_convert("Asia/Kolkata")
    last = old["Datetime"].max()

    if new["Datetime"].min() > last:
        print("Warning: there is a gap between old and new data")

    new = new[new["Datetime"] > last]      # only candles after the last saved one
    df = pd.concat([old, new])
else:
    df = new

df.to_csv(FILE, index=False)
print("Added:", len(new), " Total rows:", len(df))