"""Türkçe metin yardımcıları: sayıları yazıya çevirme, TTS için normalizasyon, hece sayımı."""
import re

_ONES = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz']
_TENS = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan']
_BIG = [(10 ** 9, 'milyar'), (10 ** 6, 'milyon'), (1000, 'bin')]


def sayi_yaz(n: int) -> str:
    if n == 0:
        return 'sıfır'
    if n < 0:
        return 'eksi ' + sayi_yaz(-n)
    parts = []
    for val, name in _BIG:
        if n >= val:
            q, n = divmod(n, val)
            if not (val == 1000 and q == 1):
                parts.append(sayi_yaz(q))
            parts.append(name)
    if n >= 100:
        h, n = divmod(n, 100)
        if h > 1:
            parts.append(_ONES[h])
        parts.append('yüz')
    if n >= 10:
        parts.append(_TENS[n // 10]); n %= 10
    if n:
        parts.append(_ONES[n])
    return ' '.join(parts)


def _num_token(m: re.Match) -> str:
    s = m.group(0)
    pct = s.startswith('%')
    s = s.lstrip('%')
    if ',' in s:
        a, b = s.split(',', 1)
        out = sayi_yaz(int(a.replace('.', ''))) + ' virgül ' + ' '.join(sayi_yaz(int(d)) if d != '0' else 'sıfır' for d in b) if len(b) > 2 else sayi_yaz(int(a.replace('.', ''))) + ' virgül ' + sayi_yaz(int(b))
    else:
        out = sayi_yaz(int(s.replace('.', '')))
    return ('yüzde ' + out) if pct else out


def tr_lower(s: str) -> str:
    return s.replace('I', 'ı').replace('İ', 'i').lower()


def tr_upper(s: str) -> str:
    return s.replace('i', 'İ').replace('ı', 'I').upper()


UNITS = {'km/s': 'kilometre bölü saat', 'km': 'kilometre', 'm/s': 'metre bölü saniye', 'kg': 'kilogram', '°C': 'santigrat derece', 'cm': 'santimetre'}


def for_tts(text: str, vocab: str = 'abcdefghijklmnoprstuvyzçöüğış', punct: str = "!'(),-.:;? ") -> str:
    """Konuşma motoru için: sayılar yazıya, birimler açık, küçük harf, sözlük dışı karakterler atılır."""
    t = text
    for k, v in UNITS.items():
        t = re.sub(r'(?<=\d)\s*' + re.escape(k) + r'\b', ' ' + v, t)
    t = re.sub(r'%?\d[\d.]*(,\d+)?', _num_token, t)
    t = t.replace('’', "'").replace('…', '...').replace('—', ', ').replace('–', ', ').replace('"', '').replace('“', '').replace('”', '')
    t = t.replace("'", '')  # 1997'de -> "bin dokuz yüz doksan yedide", Türkiye'nin -> türkiyenin
    t = tr_lower(t)
    t = t.replace('â', 'a').replace('î', 'i').replace('û', 'u').replace('q', 'k').replace('w', 'v').replace('x', 'ks')
    allowed = set(vocab + punct.replace("'", ''))
    t = ''.join(ch for ch in t if ch in allowed)
    return re.sub(r'\s+', ' ', t).strip()


def hece(word: str) -> int:
    """Türkçede hece sayısı = sesli harf sayısı. Sayılar okunuşa göre sayılır."""
    w = word
    if re.search(r'\d', w):
        w = for_tts(w)
    n = sum(1 for ch in tr_lower(w) if ch in 'aeıioöuüâîû')
    return max(1, n)
