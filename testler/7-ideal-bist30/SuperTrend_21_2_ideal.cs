// =====================================================================
//  SuperTrend(21, 2) – sadece al / düz (açığa satış yok), günlük grafik
//  Strateji Testleri arşivi, Test 7 (Aralık 2026)
//
//  UYARI: Bu, testte "en az kötü" çıkan ayardır, kazandıran bir sistem
//  değildir. 2025-26 ileri testinde 30 BIST30 hissesinde medyan -%2,4
//  getirdi; aynı dönemde alıp tutmak medyan +%6,7 verdi. Gerçek parayla
//  çalıştırmadan önce İdeal'de kağıt üzerinde (otomatik emir KAPALI) izleyin.
//
//  Göstergeler bilerek elle hesaplandı: İdeal'in hazır SuperTrend/ATR
//  fonksiyonlarının imzasına bağlı kalmamak ve Python testindeki
//  sonucun aynısını almak için. Yalnızca şu İdeal çağrıları kullanılıyor:
//    Sistem.GrafikVerileri, V[i].Open/High/Low/Close, Sistem.Yon,
//    Sistem.Cizgiler[0].Deger
//  Bu adlar İdeal sürümünüzde farklıysa derleyici hatası verir; o
//  satırları İdeal'in sistem yardım sayfasındaki adlarla değiştirin.
// =====================================================================

var V = Sistem.GrafikVerileri;
int N = V.Count;

int   Periyot = 21;     // ATR periyodu
float Carpan  = 2.0f;   // ATR çarpanı

var ATR   = new float[N];
var Ust   = new float[N];   // son alt bant (yükseliş trendinde stop)
var Alt   = new float[N];   // son üst bant (düşüş trendinde tetik)
var Trend = new int[N];     // 1 = yükseliş, 0 = düşüş
var Cizgi = new List<float>();

// --- ATR (Wilder) ---
ATR[0] = V[0].High - V[0].Low;
for (int i = 1; i < N; i++)
{
    float onceki = V[i - 1].Close;
    float tr = Math.Max(V[i].High - V[i].Low,
               Math.Max(Math.Abs(V[i].High - onceki), Math.Abs(V[i].Low - onceki)));
    ATR[i] = ATR[i - 1] + (tr - ATR[i - 1]) / Periyot;
}

// --- SuperTrend ---
float orta0 = (V[0].High + V[0].Low) / 2;
Ust[0] = orta0 - Carpan * ATR[0];
Alt[0] = orta0 + Carpan * ATR[0];
Trend[0] = 1;
Cizgi.Add(Ust[0]);

for (int i = 1; i < N; i++)
{
    float orta = (V[i].High + V[i].Low) / 2;
    float temelUst = orta - Carpan * ATR[i];
    float temelAlt = orta + Carpan * ATR[i];

    Ust[i] = (V[i - 1].Close > Ust[i - 1]) ? Math.Max(temelUst, Ust[i - 1]) : temelUst;
    Alt[i] = (V[i - 1].Close < Alt[i - 1]) ? Math.Min(temelAlt, Alt[i - 1]) : temelAlt;

    if (V[i].Close > Alt[i - 1])      Trend[i] = 1;
    else if (V[i].Close < Ust[i - 1]) Trend[i] = 0;
    else                              Trend[i] = Trend[i - 1];

    Cizgi.Add(Trend[i] == 1 ? Ust[i] : Alt[i]);
}

// --- Sinyaller: A = al, F = pozisyonu kapat (düz) ---
// Python testinde işlem, sinyal gününün ertesi açılışında yapıldı;
// İdeal'in performans ekranı sinyal barının kapanışını kullanabilir.
string son = "";
for (int i = Periyot; i < N; i++)
{
    string s = "";
    if (Trend[i] == 1 && Trend[i - 1] == 0) s = "A";
    if (Trend[i] == 0 && Trend[i - 1] == 1) s = "F";
    if (s != "" && s != son) { Sistem.Yon[i] = s; son = s; }
}

Sistem.Cizgiler[0].Deger = Cizgi;
