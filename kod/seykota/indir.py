import yfinance as yf, pandas as pd
G={'hisse endeksi':'SPY QQQ IWM EFA EEM EWJ TUR','tahvil':'TLT IEF LQD','emtia':'GLD SLV USO UNG DBA DBB','döviz':'UUP FXE FXY','gayrimenkul/sektör':'VNQ XLE XLF XLK XLV XLU'}
T=[x for v in G.values() for x in v.split()]+['BIL','BTC-USD']
d=yf.download(T,start='2005-01-01',auto_adjust=True,progress=False)[['Open','High','Low','Close']]; d=d[d['Close']['SPY'].notna()]; d.to_pickle('etf.pkl'); print(d['Close'].apply(lambda x:x.first_valid_index().date()).to_dict(), len(d))
P="AAPL XOM GOOGL MSFT BRK-B GE JNJ WMT CVX WFC PG JPM IBM AMZN META BAC T V UNH TSLA NVDA LLY AVGO MA HD INTC CSCO PFE KO PEP ORCL VZ MRK DIS C COST NFLX AMD MCD ABT NKE BA CAT MMM HON UNP GS MS AXP AMGN GILD QCOM TXN ADBE CRM COP SLB F GM UPS LOW SBUX TGT CVS MO PM MDT BMY DE LMT DUK SO EXC HAL FCX X AA NEM KHC".split()
s=yf.download(P,start='2005-01-01',auto_adjust=True,progress=False)[['Open','High','Low','Close']]; s=s[s['Close']['MSFT'].notna()]; s.to_pickle('abd.pkl'); print('ABD hisse',s['Close'].notna().any().sum())
