"""Donanım, model ve internet gerektirmeyen testler.

Çalıştırma (repo kökünden): python -m unittest discover tests
"""
import math
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "edge_inference"))

import requests

import arduino_comm
import config
from crisis_scoring import kriz_skoru
from ekg import EKGModel
from postaci import Postaci

NORMAL = dict(spo2=98, nabiz=75, solunum=16, gsr=300)


class KrizSkoru(unittest.TestCase):
    def test_saglikli_sifir_en_kotu_bir(self):
        self.assertEqual(kriz_skoru("N", 100, **NORMAL), (0.0, []))
        skor, _ = kriz_skoru("VF", 100, spo2=80, nabiz=150, solunum=35, gsr=900)
        self.assertAlmostEqual(skor, 1.0)

    def test_agirliklar(self):
        self.assertAlmostEqual(kriz_skoru("VF", 100, **NORMAL)[0], 0.50)
        self.assertAlmostEqual(kriz_skoru("AFib", 100, **NORMAL)[0], 0.30)

    def test_kopuk_sensor_skoru_yukseltmez(self):
        skor, eksik = kriz_skoru("N", 100, spo2=0, nabiz=0, solunum=16, gsr=300)
        self.assertEqual(skor, 0.0)
        self.assertEqual(eksik, ["spo2", "nabiz"])

    def test_sinyal_yoksa_ekg_eksik(self):
        self.assertIn("ekg", kriz_skoru("SINYAL_YOK", 0, **NORMAL)[1])
        self.assertIsNone(kriz_skoru("ERROR", 0)[0])


class Bulut(unittest.TestCase):
    def setUp(self):
        self.p = Postaci()

    def _olcum(self, ekg):
        self.p.add_data(ekg, 300, 16, 75, 98, "N", 99.0)
        self.p.paket_hazirla()

    def test_baglanti_kopunca_paket_kaybolmaz(self):
        self._olcum(1)
        self._olcum(2)
        with mock.patch("postaci.requests.post", side_effect=requests.ConnectionError):
            self.p.kuyrugu_gonder()
        self.assertEqual(len(self.p.kuyruk), 2)
        with mock.patch("postaci.requests.post", return_value=mock.Mock(ok=True)) as post:
            self.p.kuyrugu_gonder()
        self.assertEqual([c.kwargs["json"]["ekg_raw"] for c in post.call_args_list], ["1", "2"])
        self.assertEqual(len(self.p.kuyruk), 0)


class Filtre(unittest.TestCase):
    def _kazanc(self, hz):
        fs = config.SAMPLE_RATE_HZ
        x = [math.sin(2 * math.pi * hz * i / fs + 0.7) for i in range(300)]
        y = EKGModel(ai=object()).get_filtered_data(x)
        return max(map(abs, y[50:250])) / max(map(abs, x[50:250]))

    def test_50hz_bastirilir_ekg_bandi_korunur(self):
        self.assertLess(self._kazanc(50), 0.01)
        self.assertGreater(self._kazanc(10), 0.95)


class SeriOkuma(unittest.TestCase):
    def test_bozuk_satirlar_atlanir(self):
        comm = arduino_comm.ArduinoComm()
        alinan = []
        satirlar = iter([b"HAZIR\r\n", b"1,2\r\n", b"\xff\xfe\r\n", b"a,b,c,d,e\r\n", b"350,300,5,75.0,98\r\n"])

        def readline():
            satir = next(satirlar, None)
            if satir is None:
                comm.calisiyor = False
                return b""
            return satir

        comm.veri_isleyici = lambda *d: alinan.append(d)
        comm.ser = mock.Mock(readline=readline)
        comm.calisiyor = True
        comm._okuma_dongusu()
        self.assertEqual(alinan, [(350.0, 300.0, 5.0, 75.0, 98.0)])


if __name__ == "__main__":
    unittest.main()
