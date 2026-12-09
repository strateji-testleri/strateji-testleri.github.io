# Test 9: Son 1 yıl, testere ve düşüş piyasası. Veri: ../7-ideal-bist30/backtest.py ile indirilen data_*.csv bu klasörde olmalı.
# Çalıştırma: python3 rejim_testi.py
import pandas as pd, numpy as np, itertools
T="AEFES AKBNK ASELS ASTOR BIMAS EKGYO ENKAI EREGL FROTO GARAN GUBRF ISCTR KCHOL KRDMD MGROS PETKM PGSUS SAHOL SASA SISE TAVHL TCELL THYAO TOASO TRALT TRMET TTKOM TUPRS VAKBN YKBNK".split()
D={t:pd.read_csv(f"data_{t}.csv",index_col=0,parse_dates=True).dropna() for t in T}
USD=pd.read_csv("data_USDTRY.csv",index_col=0,parse_dates=True).Close
COST=0.001  # yön başı %0,1 (komisyon+kayma)
def ema(s,n): return s.ewm(span=n,adjust=False).mean()
def atr(d,n):
    pc=d.Close.shift(); tr=pd.concat([d.High-d.Low,(d.High-pc).abs(),(d.Low-pc).abs()],axis=1).max(axis=1)
    return tr.ewm(alpha=1/n,adjust=False).mean()
def sig_ema(d,a,b): return (ema(d.Close,a)>ema(d.Close,b)).astype(int)
def sig_most(d,n,p):
    e=ema(d.Close,n).values; p/=100; st=np.zeros(len(e)); tr=np.ones(len(e),int)
    st[0]=e[0]*(1-p)
    for i in range(1,len(e)):
        if tr[i-1]==1:
            st[i]=max(st[i-1],e[i]*(1-p)); tr[i]=1
            if e[i]<st[i]: tr[i]=0; st[i]=e[i]*(1+p)
        else:
            st[i]=min(st[i-1],e[i]*(1+p)); tr[i]=0
            if e[i]>st[i]: tr[i]=1; st[i]=e[i]*(1-p)
    return pd.Series(tr,index=d.index)
def sig_st(d,n,m):
    a=atr(d,n).values; c=d.Close.values; h=(d.High.values+d.Low.values)/2
    up=h-m*a; dn=h+m*a; tr=np.ones(len(c),int); fu=up.copy(); fd=dn.copy()
    for i in range(1,len(c)):
        fu[i]=max(up[i],fu[i-1]) if c[i-1]>fu[i-1] else up[i]
        fd[i]=min(dn[i],fd[i-1]) if c[i-1]<fd[i-1] else dn[i]
        tr[i]=1 if c[i]>fd[i-1] else (0 if c[i]<fu[i-1] else tr[i-1])
    return pd.Series(tr,index=d.index)
def sig_don(d,a,b):
    hh=d.High.rolling(a).max().shift(); ll=d.Low.rolling(b).min().shift()
    s=pd.Series(np.nan,index=d.index); s[d.Close>hh]=1; s[d.Close<ll]=0
    return s.ffill().fillna(0).astype(int)
FAM={"EMA":(sig_ema,[(a,b) for a in (5,8,10,13,20,30) for b in (21,30,50,80,100,150,200) if a<b]),
     "MOST":(sig_most,[(n,p) for n in (3,5,8,13,21) for p in (2,3,4,5,6,8,10,12,15)]),
     "SUPERTREND":(sig_st,[(n,m) for n in (7,10,14,21) for m in (1.5,2,2.5,3,3.5,4,5)]),
     "DONCHIAN":(sig_don,[(a,b) for a in (10,20,40,55,80,120) for b in (5,10,20,40,60) if b<=a])}
def run(d,sig,start,end):
    """sinyal kapanışta, işlem ertesi gün açılışta; tam sermaye bileşik"""
    s=sig.shift(1).fillna(0)  # pozisyon o günün açılışında alınmış
    m=(d.index>=start)&(d.index<end); d=d[m]; s=s[m].values.copy(); s[0]=0
    o=d.Open.values; c=d.Close.values; tr=[]; eq=[1.0]; inpos=False
    for i in range(1,len(d)):
        if s[i]==1 and not inpos: ent=o[i]*(1+COST); inpos=True
        if s[i]==0 and inpos: tr.append(o[i]*(1-COST)/ent-1); inpos=False
        eq.append(eq[-1])
    if inpos: tr.append(c[-1]*(1-COST)/ent-1)
    tr=np.array(tr); tot=np.prod(1+tr)-1 if len(tr) else 0.0
    return len(tr),tot,tr
def bh(d,start,end):
    d=d[(d.index>=start)&(d.index<end)]; return d.Close.iloc[-1]/d.Open.iloc[0]-1
def usdchg(start,end):
    u=USD[(USD.index>=start)&(USD.index<end)]; return u.iloc[-1]/u.iloc[0]
SIG={}
def sig(t,f,p):
    k=(t,f,p)
    if k not in SIG: SIG[k]=FAM[f][0](D[t],*p)
    return SIG[k]

# AlgoMarket formüllerinin Python karşılıkları (orijinal C# koduna sadık; yalnız uzun: A=al, S/F=düz)

# ---------- İdeal fonksiyon karşılıkları ----------
def MA(x, typ, n):
    x = pd.Series(x).astype(float); t = typ.lower()
    if t == "simple": return x.rolling(n).mean()
    if t == "exp": return x.ewm(span=n, adjust=False).mean()
    if t == "variable": return VAR(x, n)
    if t == "hullma":
        w = lambda s, k: s.rolling(k).apply(lambda a: np.dot(a, np.arange(1, k + 1)) / np.arange(1, k + 1).sum(), raw=True)
        return w(2 * w(x, n // 2) - w(x, n), int(np.sqrt(n)))
    raise ValueError(typ)
def VAR(x, n, cmo_n=9):  # Tushar Chande VIDYA (İdeal "Variable")
    v = x.values; a = 2 / (n + 1); out = np.zeros(len(v)); d = np.diff(v, prepend=v[0])
    up = pd.Series(np.where(d > 0, d, 0)).rolling(cmo_n).sum().values; dn = pd.Series(np.where(d < 0, -d, 0)).rolling(cmo_n).sum().values
    cmo = np.nan_to_num(np.abs((up - dn) / (up + dn)))
    out[0] = v[0]
    for i in range(1, len(v)): out[i] = a * cmo[i] * v[i] + (1 - a * cmo[i]) * out[i - 1]
    return pd.Series(out, index=x.index)
def TR(d):
    pc = d.Close.shift(); return pd.concat([d.High - d.Low, (d.High - pc).abs(), (d.Low - pc).abs()], axis=1).max(axis=1)
def ATR(d, n): return TR(d).ewm(alpha=1 / n, adjust=False).mean()
def DMI(d, n):
    up = d.High.diff(); dn = -d.Low.diff()
    pdm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=d.index); ndm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=d.index)
    a = ATR(d, n); pdi = 100 * pdm.ewm(alpha=1 / n, adjust=False).mean() / a; ndi = 100 * ndm.ewm(alpha=1 / n, adjust=False).mean() / a
    adx = (100 * (pdi - ndi).abs() / (pdi + ndi)).ewm(alpha=1 / n, adjust=False).mean()
    return pdi, ndi, adx
def RSI(c, n=14):
    dd = c.diff(); u = dd.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); l = (-dd.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + u / l)
def MFI(d, n=14):
    tp = (d.High + d.Low + d.Close) / 3; rmf = tp * d.Volume
    pf = rmf.where(tp > tp.shift(), 0).rolling(n).sum(); nf = rmf.where(tp < tp.shift(), 0).rolling(n).sum()
    return 100 - 100 / (1 + pf / nf)
def CCI(d, n):
    tp = (d.High + d.Low + d.Close) / 3
    return (tp - tp.rolling(n).mean()) / (0.015 * tp.rolling(n).apply(lambda x: np.mean(np.abs(x - x.mean())), raw=True))
def WILLR(d, n): return (d.High.rolling(n).max() - d.Close) / (d.High.rolling(n).max() - d.Low.rolling(n).min()) * -100
def STOCHK(d, n): return (d.Close - d.Low.rolling(n).min()) / (d.High.rolling(n).max() - d.Low.rolling(n).min()) * 100
def MOM(c, n): return c / c.shift(n) * 100
def ULT(d, a=7, b=14, c_=28):
    c = d.Close; bp = c - pd.concat([d.Low, c.shift()], axis=1).min(axis=1); tr = TR(d)
    return 100 * (4 * bp.rolling(a).sum() / tr.rolling(a).sum() + 2 * bp.rolling(b).sum() / tr.rolling(b).sum() + bp.rolling(c_).sum() / tr.rolling(c_).sum()) / 7
def STOCHRSI(c, n=14):
    r = RSI(c, n); return (r - r.rolling(n).min()) / (r.rolling(n).max() - r.rolling(n).min()) * 100
def TRIX(c, n):
    e = ema(ema(ema(c, n), n), n); return e.pct_change() * 100
def PSAR(d, af0=0.02, afm=0.2):
    h = d.High.values; l = d.Low.values; n = len(h); ps = np.zeros(n); up = True; ep = h[0]; af = af0; ps[0] = l[0]
    for i in range(1, n):
        ps[i] = ps[i - 1] + af * (ep - ps[i - 1])
        if up:
            ps[i] = min(ps[i], l[i - 1], l[i - 2] if i > 1 else l[i - 1])
            if l[i] < ps[i]: up = False; ps[i] = ep; ep = l[i]; af = af0
            elif h[i] > ep: ep = h[i]; af = min(af + af0, afm)
        else:
            ps[i] = max(ps[i], h[i - 1], h[i - 2] if i > 1 else h[i - 1])
            if h[i] > ps[i]: up = True; ps[i] = ep; ep = h[i]; af = af0
            elif l[i] < ep: ep = l[i]; af = min(af + af0, afm)
    return pd.Series(ps, index=d.index)
def OTT(c, n, p, typ):  # İdeal Sistem.TTI = Anıl Özekşi OTT
    m = MA(c, typ, n).values; f = p / 100; ls = np.zeros(len(m)); ss = np.zeros(len(m)); dr = np.ones(len(m)); out = np.zeros(len(m))
    for i in range(len(m)):
        if np.isnan(m[i]): out[i] = np.nan; continue
        lsi = m[i] * (1 - f); ssi = m[i] * (1 + f)
        if i > 0 and not np.isnan(m[i - 1]):
            lsi = max(lsi, ls[i - 1]) if m[i] > ls[i - 1] else lsi
            ssi = min(ssi, ss[i - 1]) if m[i] < ss[i - 1] else ssi
            dr[i] = 1 if (dr[i - 1] == -1 and m[i] > ss[i - 1]) else (-1 if (dr[i - 1] == 1 and m[i] < ls[i - 1]) else dr[i - 1])
        ls[i] = lsi; ss[i] = ssi; mt = lsi if dr[i] == 1 else ssi
        out[i] = mt * (200 + p) / 200 if m[i] > mt else mt * (200 - p) / 200
    return pd.Series(out, index=c.index)
def QQE(c, n=14, sf=5, q=4.236):
    r = ema(RSI(c, n), sf); dar = ema(ema((r - r.shift()).abs(), 2 * n - 1), 2 * n - 1) * q
    rv = r.values; dv = dar.values; out = np.full(len(rv), np.nan); prev = np.nan
    for i in range(1, len(rv)):
        if np.isnan(rv[i]) or np.isnan(dv[i]): continue
        if np.isnan(prev): prev = rv[i]
        up = rv[i] - dv[i]; dn = rv[i] + dv[i]
        if rv[i - 1] > prev and rv[i] > prev: t = max(prev, up)
        elif rv[i - 1] < prev and rv[i] < prev: t = min(prev, dn)
        elif rv[i] > prev: t = up
        else: t = dn
        out[i] = t; prev = t
    return r, pd.Series(out, index=c.index)
def boll(x, n, k):
    m = x.rolling(n).mean(); s = x.rolling(n).std(ddof=0); return m + k * s, m, m - k * s

def to_pos(yon, idx):
    """Yön dizisi ('A','S','F','') -> uzun pozisyon 1/0"""
    s = pd.Series(np.nan, index=idx)
    for i, y in enumerate(yon):
        if y == "A": s.iloc[i] = 1
        elif y in ("S", "F"): s.iloc[i] = 0
    return s.ffill().fillna(0).astype(int)
def kalip(cond_a, cond_s, n, start=1):
    """İdeal'in standart 'Sinyal != SonYon' kalıbı; Sinyal döngüler arası kalıcı"""
    yon = [""] * n; son = ""; sin = ""
    for i in range(start, n):
        a = cond_a(i); s = cond_s(i)
        if a: sin = "A"
        if s: sin = s if isinstance(s, str) else "S"
        if sin != "" and sin != son: son = sin; yon[i] = son
    return yon

# ---------- Sistemler ----------
def p3_supertrend(d):  # id 3
    C = d.Close.values; MP = MA(d.Close, "Simple", 10).values; A = MA(TR(d), "Simple", 14).values; f = 2.4; n = len(C)
    STR = MP + f * A; STS = MP - f * A; FUB = np.zeros(n); FLB = np.zeros(n); ST = np.zeros(n)
    for i in range(1, n):
        if np.isnan(STR[i]): continue
        FUB[i] = STR[i] if (STR[i] < FUB[i - 1] or C[i - 1] > FUB[i - 1]) else FUB[i - 1]
        FLB[i] = STS[i] if (STS[i] > FLB[i - 1] or C[i - 1] < FLB[i - 1]) else FLB[i - 1]
        if ST[i - 1] == FUB[i - 1] and C[i] < FUB[i]: ST[i] = FUB[i]
        elif ST[i - 1] == FUB[i - 1] and C[i] > FUB[i]: ST[i] = FLB[i]
        elif ST[i - 1] == FLB[i - 1] and C[i] > FLB[i]: ST[i] = FLB[i]
        else: ST[i] = FUB[i]
    return to_pos(kalip(lambda i: C[i - 1] < ST[i - 1] and C[i] > ST[i], lambda i: C[i - 1] > ST[i - 1] and C[i] < ST[i], n), d.index)
def p15_ornek1(d):
    C = d.Close; MOV = MA(C, "Simple", 3).values; TT = OTT(C, 3, 0.3, "Simple").values
    _, _, adx = DMI(d, 12); AVR = MA(adx, "Exp", 10).values; adx = adx.values; SAR = PSAR(d).values; c = C.values
    return to_pos(kalip(lambda i: c[i] > SAR[i] and adx[i] > AVR[i] and MOV[i] > TT[i], lambda i: c[i] < SAR[i] and adx[i] > AVR[i] and MOV[i] < TT[i], len(c), 2), d.index)
def p16_qqe(d):
    f, s = QQE(d.Close); f = f.values; s = s.values
    return to_pos(kalip(lambda i: f[i] > s[i], lambda i: f[i] < s[i], len(f), 2), d.index)
def p17_ornek3(d):
    sr = STOCHRSI(d.Close).values; T = TRIX(d.Close, 12); A = MA(T, "Simple", 9).values; T = T.values
    return to_pos(kalip(lambda i: T[i - 1] < A[i - 1] and T[i] > A[i] and sr[i] > 80, lambda i: T[i - 1] > A[i - 1] and T[i] < A[i] and sr[i] < 20, len(T), 10), d.index)
def p19_ornek5(d):
    C = d.Close.values; E1 = MA(d.Close, "Simple", 20).values; E2 = MA(d.Close, "Simple", 80).values
    yon = [""] * len(C); son = ""; sin = ""; fiyat = 0.0
    for i in range(10, len(C)):
        if E1[i - 1] < E2[i - 1] and E1[i] > E2[i]: sin = "A"
        if E1[i - 1] > E2[i - 1] and E1[i] < E2[i]: sin = "S"
        if son == "A" and C[i] < fiyat * 0.98: sin = "F"
        if son == "S" and C[i] > fiyat * 1.02: sin = "F"
        if sin != son and sin != "": son = sin; yon[i] = son; fiyat = C[i]
    return to_pos(yon, d.index)
def p29_dxatr(d):
    pdi, ndi, _ = DMI(d, 10); a = ATR(d, 6); am = MA(a, "Exp", 60).values; a = a.values; pdi = pdi.values; ndi = ndi.values
    H = d.High.rolling(2).max().values; L = d.Low.rolling(2).min().values
    # orijinal 500. bardan başlıyor; günlükte bu ~2 yıl veri kaybı demek -> 60. bardan başlatıldı
    return to_pos(kalip(lambda i: pdi[i] > ndi[i] and a[i] > am[i] and H[i] > H[i - 28], lambda i: "F" if (pdi[i] < ndi[i] and a[i] > am[i] and L[i] < L[i - 28]) else False, len(a), 60), d.index)
def p63_abcd(d):
    H = d.High.values; L = d.Low.values; n = len(H)
    top = d.High.rolling(13).max().values; bot = d.Low.rolling(13).min().values
    M1 = (top[-1] - bot[-1]) / top[-1]; K = 13 if M1 > 0.08 else 26   # orijinalde K son barın değeri (ileriye bakma hatası)
    HH = d.High.rolling(K).max().values; LL = d.Low.rolling(K).min().values
    BTP = np.zeros(n); BSD = np.zeros(n)
    for i in range(5, n): BTP[i] = 0 if HH[i] == H[i] else BTP[i - 1] + 1
    for i in range(1, n): BSD[i] = 0 if LL[i] == L[i] else BSD[i - 1] + 1
    F50 = (BTP - BSD) / 100 * 50; DP = np.r_[0, BTP[:-1] - BTP[1:]]
    return to_pos(kalip(lambda i: BSD[i] > BTP[i] and DP[i] > F50[i], lambda i: "F" if (BSD[i] < BTP[i] and DP[i] < F50[i]) else False, n), d.index)
def p64_macd(d):
    C = d.Close; e = {k: MA(C, "Exp", k) for k in (5, 8, 10, 14, 16, 17)}
    a = e[17] - e[14]; b = e[17] - e[8]; g = e[5] - e[10]
    BLUE = ((a - MA(a, "Exp", 5)) * 4.3).values; RED = (b - MA(b, "Exp", 5)).values; GREEN = (g - MA(g, "Exp", 5)).values
    return to_pos(kalip(lambda i: GREEN[i] > RED[i], lambda i: "F" if RED[i] < BLUE[i] else False, len(C), 13), d.index)
def p72_kurgu(d):
    C = d.Close.values; H = d.High.values; L = d.Low.values; n = len(C)
    M1 = MA(d.Close, "Exp", 50).values; M2 = MA(d.Close, "Exp", 100).values; M3 = MA(d.Close, "Exp", 200).values
    a1 = TR(d).values; MAv = MA(d.Close, "Variable", 100).values; CZ = np.zeros(n)
    for i in range(1, n):
        if MAv[i] >= MAv[i - 1]: CZ[i] = max(L[i] - 5 * a1[i], CZ[i - 1])
        else: CZ[i] = min(H[i] + 5 * a1[i], CZ[i - 1]) if CZ[i - 1] else H[i] + 5 * a1[i]
    pdi, _, _ = DMI(d, 30); sk = MA(STOCHK(d, 30), "Exp", 3)
    A1 = (CCI(d, 30) + MOM(d.Close, 30) + pdi + (RSI(d.Close, 30) - 50) + (sk - 50)) / 5
    A2 = MA(MA(A1, "Exp", 9), "Exp", 6); A3 = MA(A2, "Exp", 3).values; A2 = A2.values
    tp = (d.High + d.Low + d.Close) / 3; ku = MA(tp, "Simple", 7) + MA(d.High - d.Low, "Simple", 7); kl = MA(tp, "Simple", 7) - MA(d.High - d.Low, "Simple", 7)
    maku = MA(ku, "Exp", 5).values; makl = MA(kl, "Exp", 5).values
    yon = [""] * n; son = ""; flatonce = ""; flatf = 0.0; giris = 0.0; tepe = 0.0
    for i in range(1, n):
        al = M1[i] > M2[i] > M3[i] and L[i] > CZ[i] and A2[i] > A3[i] and C[i] > maku[i]
        st = M1[i] < M2[i] < M3[i] and H[i] < CZ[i] and A2[i] < A3[i] and C[i] < makl[i]
        if son == "A": tepe = max(tepe, C[i])
        izst = tepe * 0.97 if son == "A" else C[i]; karal = giris * 1.08 if son == "A" else C[i]
        y = ""
        if son == "F" and flatonce == "A" and C[i] > maku[i] and C[i] > CZ[i] and C[i] > flatf * 1.005: flatonce = ""; y = "A"
        elif son == "A" and (C[i] < izst or C[i] >= karal): flatonce = son; flatf = C[i]; y = "F"
        elif al and son != "A" and flatonce != "A": flatonce = ""; y = "A"
        elif st and son != "S" and flatonce != "S": flatonce = ""; y = "S"
        if y: son = y; yon[i] = y
        if y == "A": giris = C[i]; tepe = C[i]
    return to_pos(yon, d.index)
def p93_izleyen(d):
    C = d.Close.values; sr = STOCHRSI(d.Close).values; T = TRIX(d.Close, 12); A = MA(T, "Simple", 9).values; T = T.values
    yon = [""] * len(C); son = ""; sin = ""; giris = 0; tepe = 0
    for i in range(10, len(C)):
        if son == "A": tepe = max(tepe, C[i])
        if T[i - 1] < A[i - 1] and T[i] > A[i] and sr[i] > 80: sin = "A"
        if T[i - 1] > A[i - 1] and T[i] < A[i] and sr[i] < 20: sin = "S"
        if son == "A" and (C[i] < tepe * 0.985 or C[i] >= giris * 1.03): sin = "F"
        if sin != son and sin != "":
            son = sin; yon[i] = son
            if son == "A": giris = tepe = C[i]
    return to_pos(yon, d.index)
def p99_randevolution(d):
    C = d.Close.values; MOVv = MA(d.Close, "Variable", 20).values; O_ = OTT(d.Close, 20, 1, "Variable").values
    mf = MFI(d).values; r = RSI(d.Close).values; n = len(C); ks = np.zeros(n); us = np.zeros(n)
    for i in range(10, n):
        k = C[i] * 0.95; ks[i] = k if (k > ks[i - 1] or C[i - 1] < ks[i - 1]) else ks[i - 1]
        u = C[i] * 1.05; us[i] = u if (u < us[i - 1] or C[i - 1] > us[i - 1]) else us[i - 1]
    yon = [""] * n; son = ""; sin = ""
    for i in range(n):
        if C[i] > us[i] and MOVv[i] > O_[i] and mf[i] > 20 and r[i] > 30: sin = "A"
        if son == "A" and C[i] < ks[i] and MOVv[i] < O_[i] and mf[i] < 80 and r[i] < 70: sin = "F"
        if son != sin and sin in ("A", "F"): son = sin; yon[i] = sin
    return to_pos(yon, d.index)
def p130_zerolag(d):
    src = d.Close; m = MA(src, "Exp", 200); hj = np.maximum(src, m); lj = np.minimum(src, m); dif = hj / lj - 1
    BU, BM, _ = boll(dif, 200, 2.0); dv = dif.values; BU = BU.values; BM = BM.values; mv = m.values
    yon = [""] * len(dv); son = ""; sin = ""
    for i in range(1, len(dv)):
        if dv[i - 1] < BU[i - 1] and dv[i] > BU[i] and mv[i] > mv[i - 1] and son != "A": sin = "A"
        if dv[i - 1] < BU[i - 1] and dv[i] > BU[i] and mv[i] < mv[i - 1] and son != "S": sin = "S"
        if dv[i - 1] > BM[i - 1] and dv[i] < BM[i] and son != "F": sin = "F"
        if sin != "" and son != sin: son = sin; yon[i] = son
    return to_pos(yon, d.index)
def p139_volsurge(d):
    C = d.Close.values; H = d.High.values; L = d.Low.values; V = d.Volume.values; O_ = d.Open.values; n = len(C)
    tr = np.zeros(n); pdm = np.zeros(n); ndm = np.zeros(n)
    for i in range(1, n):
        tr[i] = max(H[i] - L[i], abs(H[i] - C[i - 1]), abs(L[i] - C[i - 1]))
        pdm[i] = max(H[i] - H[i - 1], 0) if (H[i] - H[i - 1]) > (L[i - 1] - L[i]) else 0
        ndm[i] = max(L[i - 1] - L[i], 0) if (L[i] - L[i]) > (H[i] - H[i - 1]) else 0   # orijinaldeki L[i]-L[i] hatası korundu
    with np.errstate(all="ignore"): dp = pd.Series(pdm / tr * 100); dn = pd.Series(ndm / tr * 100)
    sp = MA(dp, "Simple", 14).values; sn = MA(dn, "Simple", 14).values
    med = pd.Series(V).rolling(100).median().values; vma = pd.Series(V).rolling(100).mean().values
    up = (V > med * 2) & (sp > sn); dw = (V > med * 2) & (sn > sp); vc = V > vma * 2
    return to_pos(kalip(lambda i: vc[i - 1] and C[i - 1] > O_[i - 1] and up[i], lambda i: vc[i - 1] and C[i - 1] < O_[i - 1] and dw[i], n), d.index)
def p142_utbot(d):
    C = d.Close.values; a = ATR(d, 10).values; n = len(C); ts = np.zeros(n)
    for i in range(1, n):
        if C[i] > ts[i - 1] and C[i - 1] > ts[i - 1]: ts[i] = max(ts[i - 1], C[i] - a[i])
        elif C[i] < ts[i - 1] and C[i - 1] < ts[i - 1]: ts[i] = min(ts[i - 1], C[i] + a[i])
        elif C[i] > ts[i - 1]: ts[i] = C[i] - a[i]
        else: ts[i] = C[i] + a[i]
    return to_pos(kalip(lambda i: C[i - 1] < ts[i - 1] and C[i] > ts[i], lambda i: C[i - 1] > ts[i - 1] and C[i] < ts[i], n), d.index)
def p155_smaside(d):
    A = MA(d.Close, "Simple", 10).values; B = MA(d.Close, "Simple", 20).values; at = ATR(d, 14).values
    def up(i): return A[i] > B[i] and A[i] - A[i - 1] > 0 and B[i] - B[i - 1] > 0
    def dn(i): return A[i] < B[i] and A[i] - A[i - 1] < 0 and B[i] - B[i - 1] < 0
    return to_pos(kalip(lambda i: A[i - 1] < B[i - 1] and A[i] > B[i] and up(i) and not at[i] < 0.5,
                        lambda i: A[i - 1] > B[i - 1] and A[i] < B[i] and dn(i) and not at[i] < 0.5, len(A), 2), d.index)
def p177_ha_robot(d):
    O_, H, L, C = d.Open.values, d.High.values, d.Low.values, d.Close.values; n = len(C)
    hc = (O_ + H + L + C) / 4; ho = np.zeros(n); ho[0] = (O_[0] + C[0]) / 2
    for i in range(1, n): ho[i] = (ho[i - 1] + hc[i - 1]) / 2
    e9 = MA(pd.Series(hc), "Exp", 9).values; e21 = MA(pd.Series(hc), "Exp", 21).values
    _, _, adx = DMI(d, 14); adx = adx.values; at = ATR(d, 14).values
    yat = np.zeros(n)
    for i in range(14, n):
        s = (adx[i] < 13) + (at[i] < 10) + (abs(e9[i] - e21[i]) < C[i] * 0.002 and abs(e9[i] - e9[i - 1]) < C[i] * 0.0005 and abs(e21[i] - e21[i - 1]) < C[i] * 0.0005)
        yat[i] = 1 if s >= 3 else 0
    yon = [""] * n; son = "F"; once = ""; fiyat = 0
    for i in range(21, n):
        s = ""
        if son != "F" and yat[i] == 1 and yat[i - 1] == 0: s = "F"; once = son
        elif yat[i] == 0:
            if son in ("F", "S") and once != "A" and e9[i] > e21[i] and hc[i] > ho[i]: s = "A"
            elif son in ("F", "A") and once != "S" and e9[i] < e21[i] and hc[i] < ho[i]: s = "S"
            elif son == "A" and fiyat > 0 and (C[i] - fiyat) / fiyat * 100 >= 50: s = "F"; once = "A"
        if son != s and s != "":
            yon[i] = s; son = s
            if s in ("A", "S"): fiyat = C[i]; once = ""
    return to_pos(yon, d.index)
def p179_mum(d):
    C, O_, H, L = d.Close.values, d.Open.values, d.High.values, d.Low.values; n = len(C)
    og = np.mean(np.abs(C[1:21] - O_[1:21]))  # orijinal: serinin İLK 20 mumu
    yon = [""] * n; son = ""
    for i in range(5, n - 1):
        s = ""; g = abs(C[i] - O_[i]); ag = min(O_[i], C[i]) - L[i]; ug = H[i] - max(O_[i], C[i])
        if ag >= g * 1.5 and ug <= g * 0.7 and g > 0 and C[i - 1] > C[i - 2]: s = "A"
        if not s and ug >= g * 1.5 and ag <= g * 0.7 and g > 0 and C[i - 1] < C[i - 2]: s = "S"
        if not s:
            if C[i - 1] < O_[i - 1] and C[i] > O_[i] and C[i] > O_[i - 1] and O_[i] < C[i - 1] and g > abs(C[i - 1] - O_[i - 1]) * 1.2: s = "A"
            if C[i - 1] > O_[i - 1] and C[i] < O_[i] and C[i] < O_[i - 1] and O_[i] > C[i - 1] and g > abs(C[i - 1] - O_[i - 1]) * 1.2: s = "S"
        if not s and C[i - 2] < O_[i - 2] and abs(C[i - 1] - O_[i - 1]) < og * 0.5 and C[i] > O_[i] and C[i] > (O_[i - 2] + C[i - 2]) / 2: s = "A"
        if not s and C[i - 2] > O_[i - 2] and abs(C[i - 1] - O_[i - 1]) < og * 0.5 and C[i] < O_[i] and C[i] < (O_[i - 2] + C[i - 2]) / 2: s = "S"
        if not s and C[i] > O_[i] and C[i - 1] > O_[i - 1] and C[i - 2] > O_[i - 2] and C[i] > C[i - 1] > C[i - 2] and O_[i] > O_[i - 1] > O_[i - 2]: s = "A"
        if s and s != son: son = s; yon[i] = s
    return to_pos(yon, d.index)
def p198_tke(d):
    t = (MA(STOCHK(d, 14), "Simple", 6) + RSI(d.Close) + CCI(d, 14) + MFI(d) + WILLR(d, 14) + MOM(d.Close, 12) + ULT(d)) / 7
    e = MA(t, "Exp", 9); t = t.values; e = e.values   # KesismeTara: yukarı kesişim A, aşağı S
    return to_pos(kalip(lambda i: t[i - 1] <= e[i - 1] and t[i] > e[i], lambda i: t[i - 1] >= e[i - 1] and t[i] < e[i], len(t)), d.index)
def p200_gauss(d, period=25, order=5, fdev=1.0, fp=10):
    C = d.Close.values; n = len(C); FP = C.copy(); GF = C.copy(); FO = C.copy()
    import math
    w = 2 * math.pi / period; b = (1 - math.cos(w)) / (1.414 ** (2 / order) - 1); al = -b + math.sqrt(b * b + 2 * b)
    co = [(math.comb(order, r), al ** r, (1 - al) ** r) for r in range(order + 1)]
    yon = [""] * n; son = ""
    for i in range(max(fp, order) + 1, n):
        src = C[i]; win = C[i - fp + 1:i + 1]
        if abs(src - FP[i - 1]) < fdev * win.std(): src = FP[i - 1]
        FP[i] = src
        f = src * co[order][1]; sg = 1
        for r in range(1, order + 1): f += sg * co[r][0] * co[r][2] * GF[i - r]; sg *= -1
        GF[i] = f; out = f; wo = GF[i - fp + 1:i + 1]
        if abs(out - FO[i - 1]) < fdev * wo.std(): out = FO[i - 1]
        FO[i] = out
        if FO[i] > FO[i - 1] and FO[i - 1] <= FO[i - 2] and son != "A": son = "A"; yon[i] = "A"
        elif FO[i] < FO[i - 1] and FO[i - 1] >= FO[i - 2] and son != "S": son = "S"; yon[i] = "S"
    return to_pos(yon, d.index)
def p204_angle(d):
    C, H, L = d.Close.values, d.High.values, d.Low.values; n = len(C)
    a5 = ATR(d, 5).values; a10 = ATR(d, 10).values; TL = C.copy(); it = np.ones(n); son = ""; yon = [""] * n
    for i in range(100, n):
        w = C[i - 20:i + 1]; sma = w.mean(); sd = w.std(); bs = 1 if C[i] > sma + sd else (-1 if C[i] < sma - sd else 0)
        cur = TL[i - 1]
        if bs == 1: cur = max(L[i] - a5[i], TL[i - 1])
        elif bs == -1: cur = min(H[i] + a5[i], TL[i - 1])
        TL[i] = cur; pt = it[i - 1]; ct = pt
        if cur > TL[i - 1]: ct = 1
        if cur < TL[i - 1]: ct = -1
        it[i] = ct
        ang = np.degrees(np.arctan((cur - TL[i - 8]) / (a10[i] or 1e-4)))
        if son == "A" and ang < 0: yon[i] = "F"; son = "F"
        elif son == "S" and ang > 0: yon[i] = "F"; son = "F"
        elif pt < 0 and ct > 0 and son != "A": yon[i] = "A"; son = "A"
        elif pt > 0 and ct < 0 and son != "S": yon[i] = "S"; son = "S"
    return to_pos(yon, d.index)
def p32_turtle(d):  # Turtle spot robotu: 20 gün tepe kırılımı al, 10 gün dip kırılımı ya da 2N stop sat (piramitleme hariç)
    H, L, C = d.High.values, d.Low.values, d.Close.values; hh = d.High.rolling(20).max().values; ll = d.Low.rolling(10).min().values
    N = ATR(d, 20).values; pos = np.zeros(len(C), int); stop = 0
    for i in range(21, len(C)):
        pos[i] = pos[i - 1]
        if pos[i - 1] == 0 and C[i] > hh[i - 1]: pos[i] = 1; stop = C[i] - 2 * N[i]
        elif pos[i - 1] == 1 and (C[i] < ll[i - 1] or C[i] <= stop): pos[i] = 0
    return pd.Series(pos, index=d.index)

PORTS = {
    "Super Trend (#3)": p3_supertrend, "Örnek Sistem 1: PSAR+ADX+TTI (#15)": p15_ornek1, "Örnek Sistem 2: QQE (#16)": p16_qqe,
    "Örnek Sistem 3: TRIX+StochRSI (#17)": p17_ornek3, "Örnek Sistem 5: SMA20/80 + %2 stop (#19)": p19_ornek5,
    "DX_ATR_HLV (#29)": p29_dxatr, "SistemABCD (#63)": p63_abcd, "SistemMacd (#64)": p64_macd,
    "Örnek Sistem Kurgusu (#72)": p72_kurgu, "İzleyen Stop Kullanma (#93)": p93_izleyen, "Randevolution (#99)": p99_randevolution,
    "ZeroLag Volatility Breakout (#130)": p130_zerolag, "Volume Surge Analysis (#139)": p139_volsurge, "UT Bot Alerts (#142, #151)": p142_utbot,
    "SMA & Sideways Filter (#155)": p155_smaside, "Heikin Ashi + yatay filtre robotu (#177)": p177_ha_robot,
    "Mum Formasyonları (#179)": p179_mum, "TKE (#198)": p198_tke, "N-pole Gaussian filter (#200)": p200_gauss,
    "angle attack (#204)": p204_angle, "Turtle spot robotu (#32)": p32_turtle,
}

def sma(s,n): return s.rolling(n).mean()
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); l=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean()
    return 100-100/(1+u/l)
def state(buy,sell,idx):
    s=pd.Series(np.nan,index=idx); s[sell.fillna(False)]=0; s[buy.fillna(False)]=1
    return s.ffill().fillna(0).astype(int)
def cross_up(a,b): return (a>b)&(a.shift()<=b.shift())
def cross_dn(a,b): return (a<b)&(a.shift()>=b.shift())
def s_supertrend(d): return sig_st(d,10,3)
def utbot(d,key=1,n=10,src=None):
    c=(d.Close if src is None else src).values; a=atr(d,n).values*key; ts=np.zeros(len(c)); pos=np.zeros(len(c),int)
    ts[0]=c[0]
    for i in range(1,len(c)):
        if c[i]>ts[i-1] and c[i-1]>ts[i-1]: ts[i]=max(ts[i-1],c[i]-a[i])
        elif c[i]<ts[i-1] and c[i-1]<ts[i-1]: ts[i]=min(ts[i-1],c[i]+a[i])
        elif c[i]>ts[i-1]: ts[i]=c[i]-a[i]
        else: ts[i]=c[i]+a[i]
        pos[i]=1 if (c[i-1]<ts[i-1] and c[i]>ts[i-1]) else (0 if (c[i-1]>ts[i-1] and c[i]<ts[i-1]) else pos[i-1])
    return pd.Series(pos,index=d.index)
def heikin(d):
    hc=(d.Open+d.High+d.Low+d.Close)/4; ho=hc.copy(); ho.iloc[0]=(d.Open.iloc[0]+d.Close.iloc[0])/2
    v=ho.to_numpy().copy(); h=hc.to_numpy()
    for i in range(1,len(v)): v[i]=(v[i-1]+h[i-1])/2
    return pd.Series(v,index=d.index),hc
def s_utbot_ha(d): return utbot(d,src=heikin(d)[1])
def s_turtle20(d): return sig_don(d,20,10)
def s_turtle55(d): return sig_don(d,55,20)
def s_darvas(d,n=5):
    # kutu: n günlük tepe + n gün aşılmadıysa üst; dip benzer. Üst kırılım al, alt kırılım sat.
    h=d.High.values; l=d.Low.values; c=d.Close.values; top=np.nan; bot=np.nan; pos=np.zeros(len(c),int); ct=0; cand=None
    for i in range(n,len(c)):
        hh=h[i-n:i].max()
        if h[i-n]==hh and h[i-n]>=h[i-n+1:i+1].max(): cand=h[i-n]; bt=l[i-n:i+1].min(); top,bot=cand,bt
        pos[i]=pos[i-1]
        if not np.isnan(top) and c[i]>top and pos[i-1]==0: pos[i]=1
        if not np.isnan(bot) and c[i]<bot: pos[i]=0
    return pd.Series(pos,index=d.index)
def s_ichimoku(d):
    tk=(d.High.rolling(9).max()+d.Low.rolling(9).min())/2; kj=(d.High.rolling(26).max()+d.Low.rolling(26).min())/2
    sa=((tk+kj)/2).shift(26); sb=((d.High.rolling(52).max()+d.Low.rolling(52).min())/2).shift(26)
    top=pd.concat([sa,sb],axis=1).max(axis=1)
    return state(cross_up(tk,kj)&(d.Close>top), cross_dn(tk,kj)|(d.Close<pd.concat([sa,sb],axis=1).min(axis=1)), d.index)
def s_qqe(d,n=14,sf=5,q=4.236):
    r=ema(rsi(d.Close,n),sf); dar=ema(ema((r-r.shift()).abs(),2*n-1),2*n-1)*q
    rv=r.values; dv=dar.values; tl=np.zeros(len(rv)); tl[:]=np.nan; t=rv[0] if not np.isnan(rv[0]) else 50
    out=[]
    for i in range(len(rv)):
        if np.isnan(rv[i]) or np.isnan(dv[i]): out.append(np.nan); continue
        up=rv[i]-dv[i]; dn=rv[i]+dv[i]; prev=out[-1] if out and not np.isnan(out[-1]) else rv[i]
        pr=rv[i-1]
        if pr>prev and rv[i]>prev: t=max(prev,up)
        elif pr<prev and rv[i]<prev: t=min(prev,dn)
        elif rv[i]>prev: t=up
        else: t=dn
        out.append(t)
    tl=pd.Series(out,index=d.index)
    return state(cross_up(r,tl),cross_dn(r,tl),d.index)
def s_macd(d):
    m=ema(d.Close,12)-ema(d.Close,26); s=ema(m,9); return (m>s).astype(int)
def s_psar(d,af0=0.02,afm=0.2):
    h=d.High.values;l=d.Low.values; n=len(h); ps=np.zeros(n); up=True; ep=h[0]; af=af0; ps[0]=l[0]; pos=np.zeros(n,int)
    for i in range(1,n):
        ps[i]=ps[i-1]+af*(ep-ps[i-1])
        if up:
            ps[i]=min(ps[i],l[i-1],l[i-2] if i>1 else l[i-1])
            if l[i]<ps[i]: up=False; ps[i]=ep; ep=l[i]; af=af0
            elif h[i]>ep: ep=h[i]; af=min(af+af0,afm)
        else:
            ps[i]=max(ps[i],h[i-1],h[i-2] if i>1 else h[i-1])
            if h[i]>ps[i]: up=True; ps[i]=ep; ep=h[i]; af=af0
            elif l[i]<ep: ep=l[i]; af=min(af+af0,afm)
        pos[i]=int(up)
    return pd.Series(pos,index=d.index)
def adx(d,n=14):
    up=d.High.diff(); dn=-d.Low.diff()
    pdm=pd.Series(np.where((up>dn)&(up>0),up,0.0),index=d.index); ndm=pd.Series(np.where((dn>up)&(dn>0),dn,0.0),index=d.index)
    a=atr(d,n); pdi=100*pdm.ewm(alpha=1/n,adjust=False).mean()/a; ndi=100*ndm.ewm(alpha=1/n,adjust=False).mean()/a
    dx=100*(pdi-ndi).abs()/(pdi+ndi); return dx.ewm(alpha=1/n,adjust=False).mean()
def s_sma_side(d): return ((d.Close>sma(d.Close,50))&(adx(d)>20)).astype(int)
def s_ha(d):
    o,c=heikin(d); g=(c>o); gp=g.shift(fill_value=False).astype(bool); return state(g&gp,(~g)&(~gp),d.index)
def s_tke(d,n=14):
    c,h,l,v=d.Close,d.High,d.Low,d.Volume
    mom=c/c.shift(n)*100; tp=(h+l+c)/3; cci=(tp-sma(tp,n))/(0.015*tp.rolling(n).apply(lambda x: np.mean(np.abs(x-x.mean())),raw=True))
    r=rsi(c,n); wr=(h.rolling(n).max()-c)/(h.rolling(n).max()-l.rolling(n).min())*-100
    st=(c-l.rolling(n).min())/(h.rolling(n).max()-l.rolling(n).min())*100
    bp=c-pd.concat([l,c.shift()],axis=1).min(axis=1); tr=pd.concat([h,c.shift()],axis=1).max(axis=1)-pd.concat([l,c.shift()],axis=1).min(axis=1)
    uo=100*(4*bp.rolling(7).sum()/tr.rolling(7).sum()+2*bp.rolling(14).sum()/tr.rolling(14).sum()+bp.rolling(28).sum()/tr.rolling(28).sum())/7
    rmf=tp*v; pf=rmf.where(tp>tp.shift(),0).rolling(n).sum(); nf=rmf.where(tp<tp.shift(),0).rolling(n).sum(); mfi=100-100/(1+pf/nf)
    t=(mom+cci+r+wr+st+uo+mfi)/7; e=ema(t,5)
    return state(cross_up(t,e)&(t<20+10), cross_dn(t,e)&(t>80-10), d.index)
def run_pacal(d,start,end,lim=0.05):
    """RSI 30'u yukarı kestikçe 1 birim al; ort. maliyetin %5 üstünde hepsini sat. Getiri: kullanılan azami sermayeye göre."""
    r=rsi(d.Close); x=cross_up(r,pd.Series(30,index=d.index)).shift(1).fillna(False)
    m=(d.index>=start)&(d.index<end); dd=d[m]; x=x[m].values; o=dd.Open.values; hi=dd.High.values
    units=[]; pnl=0; maxu=0; trades=0
    for i in range(len(dd)):
        if units:
            avg=np.mean(units)
            if hi[i]>=avg*(1+lim):
                px=max(o[i],avg*(1+lim)); pnl+=sum(px*(1-COST)/u/(1+COST)-1 for u in units); trades+=1; units=[]
        if x[i]: units.append(o[i]); maxu=max(maxu,len(units))
    if units: pnl+=sum(dd.Close.values[-1]*(1-COST)/u/(1+COST)-1 for u in units)
    return trades, pnl/max(maxu,1), maxu
STRAT={"SuperTrend (10,3)":s_supertrend,"UT Bot (1,10)":lambda d:utbot(d),"UT Bot Heikin Ashi":s_utbot_ha,
 "Turtle 20/10":s_turtle20,"Turtle 55/20":s_turtle55,"Darvas Box":s_darvas,"Ichimoku":s_ichimoku,"QQE (14,5,4.236)":s_qqe,
 "MACD (12,26,9)":s_macd,"Parabolic SAR":s_psar,"SMA50 + ADX>20 yatay filtre":s_sma_side,"Heikin Ashi renk":s_ha,"TKE":s_tke}

import warnings; warnings.filterwarnings("ignore")
D["XU030"]=pd.read_csv("data_XU030.csv",index_col=0,parse_dates=True).dropna()
Y0,Y1="2025-12-09","2027-01-01"; B0,B1="2026-05-11","2026-11-26"
ret1={t:D[t].Close[D[t].index>=Y0].iloc[-1]/D[t].Close[D[t].index>=Y0].iloc[0]-1 for t in T}
DUS=[t for t in T if ret1[t]<=-0.10]; TES=[t for t in T if -0.10<ret1[t]<0.10]; YUK=[t for t in T if ret1[t]>=0.10]
GRUP={"Düşüş hisseleri (son 1 yıl)":(DUS,Y0,Y1),"Testere hisseleri (son 1 yıl)":(TES,Y0,Y1),"XU030 endeksi (son 1 yıl, testere)":(["XU030"],Y0,Y1),
      "XU030 düşüş dönemi, 30 hisse (11.05–25.11.2026)":(T,B0,B1),"Yükseliş hisseleri (son 1 yıl, kıyas)":(YUK,Y0,Y1)}
def eqdd(d,sig,a,b):
    s=sig.shift(1).fillna(0); m=(d.index>=a)&(d.index<b); dd=d[m]; p=s[m].values.copy(); p[0]=0
    o=dd.Open.values; c=dd.Close.values; e=1.0; eq=[1.0]
    for i in range(len(dd)-1):
        if p[i]==1 and (i==0 or p[i-1]==0): e*=1-COST
        if p[i]==1: e*=o[i+1]/o[i]
        if p[i]==1 and p[i+1]==0: e*=1-COST
        eq.append(e)
    eq=np.array(eq); return (eq/np.maximum.accumulate(eq)-1).min()
def bhdd(d,a,b):
    c=d.Close[(d.index>=a)&(d.index<b)]; return (c/c.cummax()-1).min()
def pacal_dd(d,a,b): return np.nan
S={}  # isim -> fonksiyon(t, a) -> pozisyon serisi  (a = pencere başı; optimizasyonlar a'dan önceki veriyle)
cache={}
def fixed(fn):
    def f(t,a):
        k=(fn,t)
        if k not in cache: cache[k]=fn(D[t])
        return cache[k]
    return f
S["T7 · SuperTrend (21,2) — İdeal adayı"]=fixed(lambda d: sig_st(d,21,2.0))
def opt_stock(t,a):
    best=None
    for f,(fn,grid) in FAM.items():
        for p in grid:
            k=(f,p,t)
            if k not in cache: cache[k]=fn(D[t],*p)
            n,g,_=run(D[t],cache[k],"2022-04-01",a)
            if 12<=n<=40 and (best is None or g>best[0]): best=(g,k)
    return cache[best[1]] if best else pd.Series(0,index=D[t].index)
S["T7 · Hisse başı optimize (videodaki yöntem, ileri test)"]=opt_stock
def opt_common(a):
    best=None
    for f,(fn,grid) in FAM.items():
        for p in grid:
            g=np.median([run(D[t],cache.setdefault((f,p,t),fn(D[t],*p)),"2022-04-01",a)[1] for t in T])
            if best is None or g>best[0]: best=(g,f,p)
    return best
CB={}
def common(t,a):
    if a not in CB: CB[a]=opt_common(a); print("  ortak en iyi",a,CB[a][1:],flush=True)
    f,p=CB[a][1:]; k=(f,p,t)
    if k not in cache: cache[k]=FAM[f][0](D[t],*p)
    return cache[k]
S["T7 · Tek ortak ayar (geçmişin en iyisi, ileri test)"]=common
for n,fn in STRAT.items(): S["T8/1 · "+n]=fixed(fn)
for n,fn in PORTS.items(): S["T8/2 · "+n]=fixed(fn)
S["T8 · Paçal (#91)"]="pacal"
rows=[]
for name,fn in S.items():
    for g,(TT,a,b) in GRUP.items():
        r=[];bb=[];dd=[];bd=[]
        for t in TT:
            if fn=="pacal": x=run_pacal(D[t],a,b); r.append(x[1]); dd.append(np.nan)
            else:
                sg=fn(t,a); r.append(run(D[t],sg,a,b)[1]); dd.append(eqdd(D[t],sg,a,b))
            bb.append(bh(D[t],a,b)); bd.append(bhdd(D[t],a,b))
        rows.append(dict(strateji=name,grup=g,n=len(TT),medyan=np.median(r)*100,bh=np.median(bb)*100,gecen=int(sum(x>y for x,y in zip(r,bb))),
                         dd=np.nanmedian(dd)*100 if not all(np.isnan(dd)) else np.nan,bh_dd=np.median(bd)*100))
    print(name,flush=True)
R=pd.DataFrame(rows); R.to_csv("rejim_sonuc.csv",index=False)
print("DUS",DUS); print("TES",TES); print("YUK",YUK)

rows=[]
for name,fn in S.items():
    r=[];bb=[];ex=[]
    for t in T:
        if fn=="pacal": r.append(run_pacal(D[t],Y0,Y1)[1]); ex.append(np.nan)
        else:
            sg=fn(t,Y0); r.append(run(D[t],sg,Y0,Y1)[1]); m=(sg.index>=Y0); ex.append(sg[m].mean())
        bb.append(bh(D[t],Y0,Y1))
    rows.append(dict(strateji=name,tum30_medyan=np.median(r)*100,bh=np.median(bb)*100,gecen=int(sum(x>y for x,y in zip(r,bb))),piyasada_kalma=np.nanmean(ex)*100))
A=pd.DataFrame(rows).sort_values("tum30_medyan",ascending=False); A.round(1).to_csv("son1yil_tum30.csv",index=False)
pd.set_option("display.width",200); print(A.round(1).to_string(index=False))
# XU030 üzerinde yıl yıl
print("\nXU030 yıl yıl getiri (strateji - alıp tut, puan)")
X=D["XU030"]; sel={k:S[k] for k in ["T8/1 · Parabolic SAR","T7 · SuperTrend (21,2) — İdeal adayı","T8/1 · UT Bot Heikin Ashi","T8/1 · Heikin Ashi renk","T8/2 · SistemMacd (#64)","T8/2 · TKE (#198)"]}
out=[]
for k,fn in sel.items():
    sg=fn("XU030","2019-01-01"); row={"strateji":k}
    for y in range(2019,2027):
        a,b=f"{y}-01-01",f"{y+1}-01-01"; row[str(y)]=round((run(X,sg,a,b)[1]-bh(X,a,b))*100,1)
    row["son1yıl"]=round((run(X,sg,Y0,Y1)[1]-bh(X,Y0,Y1))*100,1); out.append(row)
O=pd.DataFrame(out); print(O.to_string(index=False)); O.to_csv("xu030_yillik.csv",index=False)

# ---- Paçal ve angle attack: 2019-26 tüm hisse-yılları (savun.py) ----
ANG={t:p204_angle(D[t]) for t in T}
def pacal_detay(d,a,b,lim=0.05):
    r=RSI(d.Close); x=((r>30)&(r.shift()<=30)).shift(1).fillna(False)
    m=(d.index>=a)&(d.index<b); dd=d[m]; x=x[m].values; o=dd.Open.values; hi=dd.High.values; c=dd.Close.values
    units=[]; pnl=0; maxu=0; trades=0; days_in=0; worst=0
    for i in range(len(dd)):
        if units:
            avg=np.mean(units)
            if hi[i]>=avg*(1+lim):
                px=max(o[i],avg*(1+lim)); pnl+=sum(px*(1-COST)/u/(1+COST)-1 for u in units); trades+=1; units=[]
        if x[i]: units.append(o[i]); maxu=max(maxu,len(units))
        if units: days_in+=1; worst=min(worst,sum(c[i]/u-1 for u in units)/max(maxu,1))
    acik=sum(c[-1]*(1-COST)/u/(1+COST)-1 for u in units) if units else 0
    return dict(ret=(pnl+acik)/max(maxu,1), realized=pnl/max(maxu,1), acik=acik/max(maxu,1), acik_var=bool(units), maxu=maxu, trades=trades, gun=days_in/len(dd), worst=worst)
rows=[]
for t in T:
    for y in range(2019,2027):
        a,b=f"{y}-01-01",f"{y+1}-01-01"; d=D[t]; m=(d.index>=a)&(d.index<b)
        if m.sum()<150: continue
        r=bh(d,a,b); rej="düşüş" if r<=-0.10 else ("testere" if r<0.10 else "yükseliş")
        p=pacal_detay(d,a,b); g=run(d,ANG[t],a,b)[1]; u=usdchg(a,b)
        rows.append(dict(t=t,yil=y,rejim=rej,bh=r*100,pacal=p["ret"]*100,pacal_acik_zarar=p["acik"]*100,pacal_acik=p["acik_var"],pacal_gun=p["gun"]*100,pacal_worst=p["worst"]*100,angle=g*100,usd=(u-1)*100))
R=pd.DataFrame(rows); R.to_csv("savun.csv",index=False)
print(R.groupby("rejim").size())
for rej in ["düşüş","testere","yükseliş"]:
    x=R[R.rejim==rej]
    print(f"\n== {rej}: {len(x)} hisse-yılı | alıp tut medyan {x.bh.median():.1f}")
    for s in ["pacal","angle"]:
        print(f"  {s:6} medyan {x[s].median():6.1f} | artıda biten oran {(x[s]>0).mean()*100:5.1f}% | alıp tutmayı geçen {(x[s]>x.bh).mean()*100:5.1f}% | en kötü {x[s].min():6.1f} | 10. yüzdelik {x[s].quantile(.1):6.1f}")
    print(f"  paçal: yıl sonunda elde zararda pozisyon kalan oran {((x.pacal_acik)&(x.pacal_acik_zarar<0)).mean()*100:.0f}% | sermaye bağlı gün medyan %{x.pacal_gun.median():.0f} | yıl içi en kötü anlık zarar medyan {x.pacal_worst.median():.1f}, en kötü {x.pacal_worst.min():.1f}")
print("\nSon 1 yıl hisse hisse:")
Y0="2025-12-09"
for t in T:
    p=pacal_detay(D[t],Y0,"2027-01-01"); g=run(D[t],ANG[t],Y0,"2027-01-01")[1]
    print(f"{t:6} B&H {bh(D[t],Y0,'2027-01-01')*100:6.1f} | paçal {p['ret']*100:6.1f} (gerçekleşen {p['realized']*100:5.1f}, açık {p['acik']*100:6.1f}, işlem {p['trades']}, en çok birim {p['maxu']}) | angle {g*100:6.1f}")
