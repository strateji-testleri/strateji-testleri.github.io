import yfinance as yf, pandas as pd, sys
T=list(pd.read_csv('../bist-hacimli-tavan/hisseler.csv')['symbol'])
d=yf.download(T,start='2026-02-25',end='2026-07-05',interval='60m',auto_adjust=False,progress=False,threads=8,prepost=False); d.index=d.index.tz_convert('Europe/Istanbul') if d.index.tz else d.index; d.to_pickle('s.pkl'); print(d.shape,d.index[:10].tolist(),d['Close'].notna().any().sum())
