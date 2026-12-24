import yfinance as yf, pandas as pd, pickle
syms=["AAPL","MSFT","GOOGL","AMZN","NVDA","META","TSLA","AVGO","AMD","NFLX","SPY","QQQ","GLD","BIL",
      "THYAO.IS","ASELS.IS","TUPRS.IS","KCHOL.IS","AKBNK.IS","BIMAS.IS","FROTO.IS","XU100.IS","TRY=X","GC=F"]
out={}
for s in syms:
    d=yf.download(s,start='2013-01-01',end='2026-12-25',progress=False,auto_adjust=True)
    if isinstance(d.columns,pd.MultiIndex): d.columns=d.columns.get_level_values(0)
    out[s]=d['Close'].dropna(); print(s,len(out[s]),out[s].index[0].date(),out[s].index[-1].date())
pickle.dump(out,open('px.pkl','wb'))
