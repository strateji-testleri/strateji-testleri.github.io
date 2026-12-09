# Test 14 verisi: 2018 sonunun en büyük ~100 ABD şirketi (S&P 100 benzeri, yaklaşık; bugünkü kodlarla) + SPY, ve USDTRY.
# WBA ve BK Yahoo'da yok (testten düşer). Celgene, Allergan gibi birleşmeyle çıkanlar listede değil (hayatta kalma yanlılığı).
import yfinance as yf
T = """AAPL MSFT AMZN GOOGL META BRK-B JNJ JPM XOM V WMT BAC PG UNH VZ T INTC CVX PFE CSCO HD MRK KO WFC BA DIS PEP CMCSA MA ORCL C ABT MCD NFLX ABBV NKE ADBE AMGN PM IBM MDT HON UNP TXN CRM AVGO LLY ACN MMM PYPL NVDA COST TMO NEE RTX GILD SBUX BMY CVS LOW USB AXP MO BKNG CAT CHTR GS UPS QCOM COP DHR ELV MDLZ BLK LMT CI SPG MS GE DUK SO BIIB EXC WBA KHC F GM MET AIG FDX OXY EMR GD ALL KMI SLB TGT COF BK CL HAL EOG SPY""".split()
yf.download(T, start="2018-01-01", end="2026-12-10", auto_adjust=True, progress=False)["Close"].to_csv("abd_kapanis.csv")
yf.download("TRY=X", start="2018-01-01", end="2026-12-10", auto_adjust=True, progress=False)["Close"].to_csv("usdtry.csv")
