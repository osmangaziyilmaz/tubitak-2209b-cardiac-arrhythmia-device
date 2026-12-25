# simulator.py (Doğru İçerik)
import math
import time
import random
import threading

class SensorSimulator:
    def __init__(self, veri_isleyici_callback=None):
        self.veri_isleyici = veri_isleyici_callback
        self.calisiyor = False
        self.zaman = 0.0

    def baslat(self):
        self.calisiyor = True
        print("🧪 [SİMÜLATÖR] Sahte veri üretimi devrede...")
        threading.Thread(target=self._veri_uretme_dongusu, daemon=True).start()
        return True

    def durdur(self):
        self.calisiyor = False
        print("🛑 [SİMÜLATÖR] Durduruldu.")

    def _veri_uretme_dongusu(self):
        while self.calisiyor:
            v_ekg = 500 + 200 * math.sin(self.zaman * 5) + 50 * math.sin(self.zaman * 50)
            v_gsr = 500 + random.uniform(-10, 10)
            v_piezo = 500 + 300 * math.sin(self.zaman * 1.5)
            v_bpm = 80 + random.uniform(-2, 2)
            v_spo2 = 98 + random.randint(-1, 1)

            if self.veri_isleyici:
                self.veri_isleyici(v_ekg, v_gsr, v_piezo, v_bpm, v_spo2)

            self.zaman += 0.01 
            time.sleep(0.01)