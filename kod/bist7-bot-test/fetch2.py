import yfinance as yf, pandas as pd, pickle
P=pickle.load(open('px.pkl','rb'))
for s in ["XOM","BRK-B","GE","JNJ","WFC","CVX","WMT","PG","JPM","V","UNH","HD","BAC","INTC","CSCO","PFE","T","VZ","KO","MRK","ORCL","IBM"]:
    d=yf.download(s,start='2013-01-01',end='2026-12-25',progress=False,auto_adjust=True)
    if isinstance(d.columns,pd.MultiIndex): d.columns=d.columns.get_level_values(0)
    P[s]=d['Close'].dropna()
pickle.dump(P,open('px.pkl','wb')); print('ok')
