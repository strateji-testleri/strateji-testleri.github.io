// =====================================================================
//  PACAL_PORTFOY – ROBOT (30 hisse, ortak bütçe)
//  Strateji Testleri arşivi, Test 10 (Aralık 2026)
//
//  Ne yapar:
//   Her hisse için PACAL_RSI30 sisteminin günlük grafikte DÜNKÜ kapanıştaki
//   birim sayısını okur ve hesaptaki pozisyonu ona eşitler:
//     - birim arttıysa: eklenen birim x (BirimTL / son fiyat) lot ALIŞ
//     - birim 0 olduysa: o hissedeki tüm lotları SATIŞ
//   Toplam açık birim x BirimTL, Sermaye'yi aşacaksa yeni alım yapılmaz
//   (Python testindeki "nakit yetmiyorsa sinyal atlanır" kuralı).
//
//  Kurulum:
//   1. Önce PACAL_RSI30 sistemini kaydedin.
//   2. Robot olarak bu kodu kaydedin; Sermaye ve BirimOran'ı kendinize göre girin.
//   3. ÖNCE SANAL MODDA en az birkaç hafta çalıştırın.
//   4. Robot seans açıkken (10:00-18:00) belirli aralıklarla çalışır;
//      sinyal dünkü kapanıştan geldiği için emirler sabah ilk çalışmada gider.
//
//  Notlar:
//   - Emir anahtarları "PACAL_PORTFOY,<sembol>" ve "...,_BIRIM". Elle işlem
//     yaparsanız robot bunu bilmez; pozisyon tablosunu elle düzeltin.
//   - BirimTL sabittir. Sermaye değiştikçe parametreyi güncelleyin.
//   - Robot yalnız kendi açtığı pozisyonları yönetir; açığa satış yapmaz.
// =====================================================================

var SistemAdi      = "PACAL_RSI30";
var GrafikPeriyodu = "G";          // günlük
double Sermaye     = 100000;       // robota ayrılan toplam TL
double BirimOran   = 0.05;         // her birim sermayenin %5i
double BirimTL     = Sermaye * BirimOran;

var Hisseler = new List<string> {
    "AEFES","AKBNK","ASELS","ASTOR","BIMAS","EKGYO","ENKAI","EREGL","FROTO","GARAN",
    "GUBRF","ISCTR","KCHOL","KRDMD","MGROS","PETKM","PGSUS","SAHOL","SASA","SISE",
    "TAVHL","TCELL","THYAO","TOASO","TRALT","TRMET","TTKOM","TUPRS","VAKBN","YKBNK" };

// Seans dışında ve hafta sonu hiçbir şey yapma
bool HaftaIci  = DateTime.Now.DayOfWeek != DayOfWeek.Saturday && DateTime.Now.DayOfWeek != DayOfWeek.Sunday;
bool SeansAcik = HaftaIci && Sistem.Saat.CompareTo("10:00:00") >= 0 && Sistem.Saat.CompareTo("17:59:59") <= 0;
if (SeansAcik)
{

// 1) Şu an açık toplam birim (bütçe kontrolü için)
double toplamBirim = 0;
foreach (var h in Hisseler)
{
    var anahtarB = "PACAL_PORTFOY," + "IMKBH'" + h + ",_BIRIM";
    toplamBirim += Sistem.PozisyonKontrolOku(anahtarB);
}

// 2) Her hisse için hedef birimi oku ve pozisyonu eşitle
foreach (var h in Hisseler)
{
    var Sembol   = "IMKBH'" + h;
    var Anahtar  = "PACAL_PORTFOY," + Sembol;
    var AnahtarB = Anahtar + ",_BIRIM";

    var MySistem = Sistem.SistemGetir(SistemAdi, Sembol, GrafikPeriyodu);
    if (MySistem == null || MySistem.SayiListesi.Count < 2) continue;

    // Son bar bugünün tamamlanmamış barı; dünkü kapanıştaki hedefi kullan
    double hedefBirim = MySistem.SayiListesi[MySistem.SayiListesi.Count - 2];

    double IslemFiyat = 0;
    DateTime IslemTarih;
    var Lot       = Sistem.PozisyonKontrolOku(Anahtar, out IslemFiyat, out IslemTarih);
    var EldeBirim = Sistem.PozisyonKontrolOku(AnahtarB);

    var SonFiyat = Sistem.SonFiyat(Sembol);
    if (SonFiyat <= 0) continue;

    double Miktar = 0;
    double yeniBirim = EldeBirim;

    if (hedefBirim == 0 && Lot > 0)
    {
        Miktar = -Lot;                     // tüm pozisyonu kapat
        yeniBirim = 0;
    }
    else if (hedefBirim > EldeBirim)
    {
        double eklenecek = hedefBirim - EldeBirim;
        if ((toplamBirim + eklenecek) * BirimTL > Sermaye) continue;   // bütçe dolu: sinyali atla
        Miktar = Math.Floor(eklenecek * BirimTL / SonFiyat);
        if (Miktar <= 0) continue;
        yeniBirim = hedefBirim;
        toplamBirim += eklenecek;
    }

    if (Miktar == 0) continue;

    var Islem = Miktar > 0 ? "ALIS" : "SATIS";
    Sistem.PozisyonKontrolGuncelle(Anahtar, Lot + Miktar, SonFiyat, Islem);
    Sistem.PozisyonKontrolGuncelle(AnahtarB, yeniBirim);
    if (yeniBirim == 0) toplamBirim -= EldeBirim;

    Sistem.EmirSembol  = Sembol;
    Sistem.EmirIslem   = Islem;
    Sistem.EmirMiktari = Math.Abs(Miktar);
    Sistem.EmirTipi    = "Piyasa";
    Sistem.EmirSuresi  = "KIE";
    Sistem.EmirGonder();
}
}
