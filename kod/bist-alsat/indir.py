import yfinance as yf, pandas as pd, sys, os
K=list(pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','bist-hacimli-tavan','hisseler.csv')).iloc[:,0]); o=[]
for i in range(0,len(K),160): o.append(yf.download(K[i:i+160],start='2016-06-01',auto_adjust=False,progress=False,threads=8)[['Open','High','Low','Close','Volume','Adj Close']].astype('float64'))
d=pd.concat(o,axis=1); d.to_pickle('g.pkl'); x=yf.download('XU100.IS',start='2016-06-01',progress=False,auto_adjust=False)['Close']; (x.iloc[:,0] if hasattr(x,'columns') else x).to_pickle('xu.pkl'); print(d.shape,d['Close'].notna().sum(axis=1).iloc[[0,600,1200,1800,-2]].tolist())
