# veri_kaydedici.py
import csv
import os
import time
import threading
from datetime import datetime

class VeriKaydedici:
    def __init__(self, dosya_adi_prefix="hasta_kayit"):
        self.klasor = "arsiv"
        
        # Eğer "arsiv" adında bir klasör yoksa otomatik oluştur
        if not os.path.exists(self.klasor):
            os.makedirs(self.klasor)
        
        # Dosya adını o anki tarih ve saat ile oluştur (Örn: hasta_kayit_2026-05-07_14-30-00.csv)
        zaman = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.dosya_yolu = f"{self.klasor}/{dosya_adi_prefix}_{zaman}.csv"
        
        self.buffer = []
        self.calisiyor = False
        
        # CSV dosyasının en üstüne başlıkları (Header) yaz
        with open(self.dosya_yolu, mode='w', newline='') as f:
            yazici = csv.writer(f)
            yazici.writerow(["Zaman", "EKG", "GSR", "Piezo", "Nabiz", "SpO2"])
            
    def baslat(self):
        self.calisiyor = True
        print(f"📁 [ARŞİV] Çevrimdışı yedekleme başladı. Dosya: {self.dosya_yolu}")
        # Diski dondurmamak için yazma işlemini arka plana (thread) atıyoruz
        threading.Thread(target=self._yazma_dongusu, daemon=True).start()

    def durdur(self):
        self.calisiyor = False
        print("🛑 [ARŞİV] Yedekleme durduruldu.")

    def veri_ekle(self, ekg, gsr, piezo, bpm, spo2):
        """Orkestra şefi her yeni veriyi yakaladığında bu kutuya atacak."""
        # Saliseye (milisaniye) kadar hassas zaman damgası al
        zaman_damgasi = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self.buffer.append([zaman_damgasi, ekg, gsr, piezo, bpm, spo2])

    def _yazma_dongusu(self):
        """Kutuda biriken verileri 2 saniyede bir topluca hard diske (CSV) yazar."""
        while self.calisiyor:
            time.sleep(2) # SSD/HDD ömrünü yememek için 2 saniye bekle
            
            if len(self.buffer) > 0:
                # O anki birikmiş veriyi al ve ana kutuyu hemen boşalt
                kopya_buffer = self.buffer.copy()
                self.buffer.clear()
                
                try:
                    # Topluca CSV dosyasına yaz
                    with open(self.dosya_yolu, mode='a', newline='') as f:
                        yazici = csv.writer(f)
                        yazici.writerows(kopya_buffer)
                except Exception as e:
                    # Dosya o an kullanıcı tarafından Excel'de açık unutulmuşsa program çökmez
                    print(f"⚠️ [ARŞİV UYARISI] Dosyaya yazılamadı. Dosya açık olabilir mi? Detay: {e}")