# Test 12 verisi: Yahoo'dan ETF/kripto kapanışları ve USDTRY. XU030 için ../7-ideal-bist30/backtest.py çıktısındaki data_XU030.csv gerekir.
import yfinance as yf
T = "SPY QQQ IWM EFA EEM VGK EWJ INDA EWZ FXI SMH XLE TLT GLD SLV USO DBC TQQQ UPRO SOXL BTC-USD ETH-USD SOL-USD BNB-USD XRP-USD DOGE-USD".split()
yf.download(T, start="2018-01-01", end="2026-12-10", auto_adjust=True, progress=False)["Close"].to_csv("kapanis.csv")
yf.download("TRY=X", start="2018-01-01", end="2026-12-10", auto_adjust=True, progress=False)["Close"].to_csv("usdtry.csv")
