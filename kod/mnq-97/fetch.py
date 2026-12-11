import yfinance as yf, pandas as pd, datetime as dt
end=dt.datetime(2026,12,11); parts=[]
for k in range(5):
    e=end-dt.timedelta(days=7*k); s=e-dt.timedelta(days=7)
    d=yf.download('NQ=F',start=s,end=e,interval='1m',progress=False)
    if len(d): 
        if isinstance(d.columns,pd.MultiIndex): d.columns=d.columns.get_level_values(0)
        parts.append(d)
m1=pd.concat(parts).sort_index(); m1=m1[~m1.index.duplicated()][['Open','High','Low','Close','Volume']]
m1.index=m1.index.tz_convert('America/New_York'); m1.to_pickle('nq1m.pkl'); print('1m',m1.shape,m1.index[0],m1.index[-1])
for iv in ['2m','5m']:
    d=yf.download('NQ=F',period='60d',interval=iv,progress=False)
    if isinstance(d.columns,pd.MultiIndex): d.columns=d.columns.get_level_values(0)
    d.index=d.index.tz_convert('America/New_York'); d[['Open','High','Low','Close','Volume']].to_pickle(f'nq{iv}.pkl'); print(iv,d.shape,d.index[0])
