# postaci.py

import threading
import time
from collections import deque
from datetime import datetime, timezone

import requests

import config
from crisis_scoring import kriz_skoru


class Postaci:
    def __init__(self):
        self.hasta_id = config.HASTA_ID
        self.aktif = bool(config.SUPABASE_URL and config.SUPABASE_KEY)
        self.endpoint = f"{config.SUPABASE_URL}/rest/v1/{config.DB_TABLE_NAME}"
        self.headers = {
            "apikey": config.SUPABASE_KEY,
            "Authorization": f"Bearer {config.SUPABASE_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal",
        }

        self.ekg_buffer = []
        # Store and forward: gönderilemeyen paketler bağlantı gelene kadar bekler
        self.kuyruk = deque(maxlen=config.CLOUD_MAX_QUEUE)
        self.son = {"gsr": None, "solunum": None, "nabiz": None, "spo2": None}
        self.aritmi = "WAITING"
        self.guven = 0.0
        self.calisiyor = False

    def add_data(self, ekg, gsr, solunum, nabiz, spo2, aritmi, guven):
        self.ekg_buffer.append(int(ekg))
        self.son = {"gsr": gsr, "solunum": solunum, "nabiz": nabiz, "spo2": spo2}
        self.aritmi = aritmi
        self.guven = guven

    def baslat(self):
        if not self.aktif:
            print("☁️ [CLOUD] SUPABASE_URL/SUPABASE_KEY tanımlı değil, bulut gönderimi kapalı.")
            return
        self.calisiyor = True
        print("🚀 [CLOUD] Started")
        threading.Thread(target=self._gonderim_dongusu, daemon=True).start()

    def durdur(self):
        self.calisiyor = False

    def paket_hazirla(self):
        """Biriken EKG örneklerini tek pakete çevirip kuyruğa ekler."""
        ekg, self.ekg_buffer = self.ekg_buffer, []
        if not ekg:
            return
        skor, eksik = kriz_skoru(self.aritmi, self.guven, **self.son)
        skor_metni = "--" if skor is None else f"{skor:.2f}"
        durum = f"{self.aritmi} (%{self.guven:.1f}) | Skor: {skor_metni}"
        if eksik:
            durum += f" | Eksik: {', '.join(eksik)}"
        self.kuyruk.append({
            # Ölçüm zamanı; geç gönderilen paket de doğru zamana yazılır
            "created_at": datetime.now(timezone.utc).isoformat(),
            "hasta_id": self.hasta_id,
            "ekg_raw": ",".join(map(str, ekg)),
            "spo2": int(self.son["spo2"]),
            "nabiz": int(self.son["nabiz"]),
            "solunum": int(self.son["solunum"]),
            "cilt_iletkenligi": int(self.son["gsr"]),
            "aritmi_durumu": durum,
        })

    def kuyrugu_gonder(self):
        """Paketleri sırayla gönderir; ilk hatada durur ve paketi kuyrukta tutar."""
        while self.kuyruk:
            paket = self.kuyruk[0]
            try:
                res = requests.post(self.endpoint, headers=self.headers, json=paket, timeout=5)
            except requests.RequestException as e:
                print(f"⚠️ Connection Error: {e} (bekleyen paket: {len(self.kuyruk)})")
                return
            if not res.ok:
                print(f"❌ Supabase Error: {res.status_code} {res.text} (bekleyen paket: {len(self.kuyruk)})")
                return
            self.kuyruk.popleft()

    def _gonderim_dongusu(self):
        while self.calisiyor:
            time.sleep(config.CLOUD_SEND_INTERVAL)
            self.paket_hazirla()
            self.kuyrugu_gonder()
