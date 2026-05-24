from fastapi import FastAPI
import yfinance as yf
import pandas as pd

app = FastAPI()

WATCHLIST = ["FMG.AX","BHP.AX","CBA.AX","ANZ.AX","TLS.AX","VAS.AX","AAPL","TSLA","MSFT"]

def signal(df):
    df["MA20"] = df["Close"].rolling(20).mean()
    df["MA50"] = df["Close"].rolling(50).mean()

    last = df.iloc[-1]
    price = last["Close"]

    ma20 = last["MA20"]
    ma50 = last["MA50"]

    if pd.isna(ma20) or pd.isna(ma50):
        return "HOLD"

    if price > ma20 > ma50:
        return "BUY"
    elif price < ma20 < ma50:
        return "SELL"
    return "HOLD"

@app.get("/stocks")
def stocks():
    result = []

    for s in WATCHLIST:
        data = yf.download(s, period="6mo", interval="1d", progress=False)

        if data.empty:
            continue

        price = float(data["Close"].iloc[-1])
        sig = signal(data)

        result.append({
            "symbol": s,
            "price": round(price, 2),
            "signal": sig,
            "target": round(price * 1.05, 2),
            "stop": round(price * 0.97, 2)
        })

    return result