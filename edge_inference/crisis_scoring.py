# crisis_scoring.py
"""Kriz Şiddet Skoru (CSS): çoklu sensörden 0-1 arası ağırlıklı risk skoru.

Okunamayan sensör (None) "yüksek risk" sayılmaz: hesaptan çıkarılır ve kalan
ağırlıklar toplamı 1 olacak şekilde yeniden dağıtılır.
"""

AGIRLIKLAR = {"ekg": 0.50, "spo2": 0.20, "nabiz": 0.15, "solunum": 0.10, "gsr": 0.05}
SINIF_AGIRLIKLARI = {"N": 0.0, "AFib": 0.6, "VF": 1.0}


def _sinirla(deger):
    return max(0.0, min(1.0, deger))


def _aralik_riski(deger, alt, ust, alt_kritik, ust_kritik):
    """[alt, ust] aralığında 0; kritik sınıra yaklaştıkça doğrusal olarak 1."""
    if deger > ust:
        return _sinirla((deger - ust) / (ust_kritik - ust))
    if deger < alt:
        return _sinirla((alt - deger) / (alt - alt_kritik))
    return 0.0


def kriz_skoru(ekg_sinifi, ekg_guveni, spo2=None, nabiz=None, solunum=None, gsr=None):
    """(skor, eksik_sensorler) döndürür. Hiç geçerli ölçüm yoksa skor None olur.

    ekg_sinifi "N", "AFib", "VF" dışındaysa (ör. "SINYAL_YOK") EKG eksik sayılır.
    MAX30100 parmak yokken nabız ve SpO2 için 0 gönderir; bu da eksik sayılır.
    """
    riskler = {
        "ekg": SINIF_AGIRLIKLARI[ekg_sinifi] * (ekg_guveni / 100.0)
        if ekg_sinifi in SINIF_AGIRLIKLARI else None,
        "spo2": _sinirla((95.0 - spo2) / 10.0) if spo2 else None,
        "nabiz": _aralik_riski(nabiz, 60.0, 100.0, 40.0, 130.0) if nabiz else None,
        "solunum": _aralik_riski(solunum, 12.0, 20.0, 5.0, 30.0) if solunum is not None else None,
        "gsr": _sinirla((gsr - 400.0) / 300.0) if gsr is not None else None,
    }
    gecerli = {ad: risk for ad, risk in riskler.items() if risk is not None}
    eksik = [ad for ad in riskler if ad not in gecerli]
    if not gecerli:
        return None, eksik
    toplam_agirlik = sum(AGIRLIKLAR[ad] for ad in gecerli)
    skor = sum(AGIRLIKLAR[ad] * risk for ad, risk in gecerli.items()) / toplam_agirlik
    return skor, eksik
