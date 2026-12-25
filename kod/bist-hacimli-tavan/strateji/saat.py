import yfinance as yf, pandas as pd, sys, time
u=pd.read_pickle('u.pkl'); T=sorted(u.symbol); k=int(sys.argv[1]); T=T[k::3]; out=[]
for i in range(0,len(T),35):
    b=T[i:i+35]
    for t in range(3):
        try:
            d=yf.download(b,period='729d',interval='1h',auto_adjust=False,progress=False,threads=6,group_by='column',timeout=30)
            if len(d): out.append(d[['Open','High','Low','Close','Volume']].astype('float32')); break
        except Exception as e: print(e)
        time.sleep(5)
    print(k,i,len(out),flush=True)
pd.concat(out,axis=1).to_pickle(f's{k}.pkl'); print('bitti',k)
