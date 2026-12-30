import pandas as pd

df = pd.read_csv("nifty_5min.csv", parse_dates=["Datetime"])
df = df[df["Datetime"].dt.strftime("%Y-%m-%d") <= "2026-12-29"]
t = df["Datetime"].dt.strftime("%H:%M")

print("Duplicate rows:", df["Datetime"].duplicated().sum())
print("Missing values:", df[["Open", "High", "Low", "Close"]].isna().sum().sum())
print("Outside market hours:", ((t < "09:15") | (t > "15:25")).sum())
print("Bad candles:", ((df["High"] < df[["Open", "Close"]].max(axis=1)) |
                       (df["Low"] > df[["Open", "Close"]].min(axis=1))).sum())
count = df.groupby(df["Datetime"].dt.date).size()
print("Days without 75 candles:\n", count[count != 75])

day = df[df["Datetime"].dt.strftime("%Y-%m-%d") == "2026-10-15"]
full = pd.date_range("2026-10-15 09:15", "2026-10-15 15:25",
                     freq="5min", tz=day["Datetime"].dt.tz)
print("Missing:", full.difference(day["Datetime"]).strftime("%H:%M").tolist())