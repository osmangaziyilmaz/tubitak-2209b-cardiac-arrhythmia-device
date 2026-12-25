# logger.py
import logging
import os
from datetime import datetime

class SistemLoglayici:
    def __init__(self):
        # Logların tutulacağı klasörü oluştur
        self.klasor = "loglar"
        if not os.path.exists(self.klasor):
            os.makedirs(self.klasor)
            
        # Her gün için ayrı bir log dosyası oluştur (Örn: sistem_2026-05-07.log)
        bugun = datetime.now().strftime("%Y-%m-%d")
        log_dosyasi = f"{self.klasor}/sistem_{bugun}.log"
        
        # Loglama motorunun temel ayarları
        logging.basicConfig(
            filename=log_dosyasi,
            level=logging.INFO, # INFO, WARNING ve ERROR seviyelerini kaydet
            format="%(asctime)s - [%(levelname)s] - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # Sadece dosyaya yazmasın, aynı zamanda VS Code terminaline de renkli/düzenli bassın
        self.konsol = logging.StreamHandler()
        self.konsol.setLevel(logging.INFO)
        formatter = logging.Formatter("%(asctime)s - [%(levelname)s] - %(message)s")
        self.konsol.setFormatter(formatter)
        
        # Eğer daha önce konsol eklenmediyse ekle (çift yazmayı engeller)
        # FileHandler da bir StreamHandler alt sınıfıdır, o yüzden ayrıca elenir
        konsol_var = any(
            isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
            for h in logging.getLogger().handlers
        )
        if not konsol_var:
            logging.getLogger().addHandler(self.konsol)

    def bilgi(self, mesaj):
        """Normal durum bildirimleri için (Örn: Port açıldı, Buluta veri gitti)"""
        logging.info(mesaj)

    def uyari(self, mesaj):
        """Tehlikeli ama sistemi çökertmeyen durumlar için (Örn: SpO2 sensörü okuyamıyor)"""
        logging.warning(mesaj)

    def hata(self, mesaj):
        """Kritik sistem çökmeleri ve bağlantı kopmaları için (Örn: İnternet gitti, COM port koptu)"""
        logging.error(mesaj)