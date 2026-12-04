import yfinance as yf, pandas as pd, pickle, sys
NDX = """AAPL MSFT NVDA AMZN META GOOGL GOOG AVGO TSLA COST NFLX TMUS ASML CSCO AMD PEP LIN ADBE INTU QCOM TXN ISRG AMGN BKNG HON CMCSA AMAT PDD PANW ADP VRTX GILD MU ADI SBUX LRCX MELI KLAC INTC MDLZ CTAS PYPL CDNS SNPS CRWD MAR REGN ORLY CEG FTNT DASH MRVL CSX ABNB WDAY ADSK ROP NXPI PCAR CPRT CHTR MNST PAYX TTD FANG KDP ROST AEP ODFL FAST BKR EA KHC VRSK CTSH EXC XEL GEHC IDXX DDOG CCEP TEAM LULU ZS AZN CSGP ON TTWO ANSS DXCM CDW MCHP WBD BIIB GFS MDB ARM PLTR APP MSTR AXON SHOP""".split()
BIST = """AKBNK ALARK ASELS ASTOR BIMAS EKGYO ENKAI EREGL FROTO GARAN GUBRF HEKTS ISCTR KCHOL KONTR KOZAL KRDMD MGROS ODAS OYAKC PETKM PGSUS SAHOL SASA SISE TCELL THYAO TOASO TUPRS YKBNK""".split()
COIN = """BTC ETH BNB XRP SOL ADA DOGE TRX AVAX LINK DOT LTC BCH XLM ATOM ETC XMR FIL HBAR VET ALGO NEAR ICP AAVE UNI EOS XTZ MKR THETA SAND MANA AXS CHZ ZEC DASH NEO QTUM ZIL ENJ BAT CRV SNX COMP KSM WAVES IOTA EGLD FTM RUNE GRT""".split()
def dl(tickers, **kw):
    out={}
    for t in tickers:
        try:
            d=yf.download(t,progress=False,auto_adjust=True,**kw)
            if isinstance(d.columns,pd.MultiIndex): d.columns=d.columns.get_level_values(0)
            d=d[['Open','High','Low','Close']].dropna()
            d=d[(d>0).all(axis=1)]
            if len(d)>300: out[t]=d
        except Exception as e: print('fail',t,e,file=sys.stderr)
    print(len(out),'/',len(tickers)); return out
data={
 'ABD':dl(NDX,start='2015-01-01',end='2026-12-04'),
 'QQQ':dl(['QQQ'],start='2015-01-01',end='2026-12-04'),
 'BIST':dl([t+'.IS' for t in BIST],start='2015-01-01',end='2026-12-04'),
 'XU100':dl(['XU100.IS'],start='2015-01-01',end='2026-12-04'),
 'Kripto':dl([c+'-USD' for c in COIN],start='2018-01-01',end='2026-12-04'),
 'Kripto1h':dl([c+'-USD' for c in COIN],period='729d',interval='1h'),
}
pickle.dump(data,open('data.pkl','wb'))
