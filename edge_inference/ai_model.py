# ai_model.py

import numpy as np
import os
from pathlib import Path
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
from tensorflow.keras.models import load_model

KLASOR = Path(__file__).parent  # modeller bu dosyanın yanında durur

class AritmiAI:
    def __init__(self, model_69_path="en_iyi_1d_cnn_modeli.h5", model_300_path="dev_afib_model_300_sample.h5"):
        print("🧠 [YZ MODÜLÜ] Konsültasyon Sistemi (Çift Model) Başlatılıyor...")
        
        try:
            # Modeller klasörden ayrı ayrı hafızaya alınıyor
            self.model_69 = load_model(KLASOR / model_69_path)
            self.model_300 = load_model(KLASOR / model_300_path)
            print("✅ Her iki uzman model de başarıyla yüklendi!")
        except Exception as e:
            print(f"❌ MODEL YÜKLEME HATASI:\n{e}")
            raise  # modelsiz izleme yapılmasın

        self.sonuc = "WAITING"
        self.guven = 0.0
        self.kriz_sayaci = 0

    def tahmin_et(self, ekg_data_69, ekg_data_300, ham_veri=None):
        try:
            # 1. VERİLERİ BİRBİRİNDEN TAMAMEN BAĞIMSIZ HALE GETİR
            veri_69 = np.array(ekg_data_69, dtype=np.float32)
            veri_300 = np.array(ekg_data_300, dtype=np.float32)

            ham = veri_300 if ham_veri is None else np.array(ham_veri, dtype=np.float32)
            fark = np.max(ham) - np.min(ham)
            # Arduino, elektrot koptuğunda (LO+/LO-) 0 gönderir
            kopuk_orani = np.mean(ham <= 0)

            # Sinyal yoksa veya elektrot koptuysa modele sorma; "Normal" de deme
            if fark < 10 or kopuk_orani > 0.10: 
                self.kriz_sayaci = 0
                return "SINYAL_YOK", 0.0 

            # Verileri KENDİ boyutlarına göre ayrı ayrı Standardize et (-2 ile +2 arasına çek)
            temiz_69 = (veri_69 - np.mean(veri_69)) / (np.std(veri_69) + 1e-8)
            temiz_300 = (veri_300 - np.mean(veri_300)) / (np.std(veri_300) + 1e-8)

            girdi_69 = temiz_69.reshape(1, 69, 1)
            girdi_300 = temiz_300.reshape(1, 300, 1)

            anlik_teshis = "N"
            anlik_guven = 0.0

            # ---------------------------------------------------------
            # UZMAN KONSÜLTASYONU (ESNEK EŞİKLER İLE)
            # ---------------------------------------------------------
            
            # Her iki modelden de bütün olasılıkları çek
            tahmin_69 = self.model_69.predict(girdi_69, verbose=0)[0]
            vf_olasiligi = float(tahmin_69[2]) 
            normal_olasiligi_69 = float(tahmin_69[0])
            
            tahmin_300 = self.model_300.predict(girdi_300, verbose=0)[0]
            afib_olasiligi = float(tahmin_300[1]) 
            normal_olasiligi_300 = float(tahmin_300[0])
            
            # Eşikleri tıbbi yapay zeka standartlarına (%60) çektik. Kriz varsa ezilmeyecek!
            if vf_olasiligi > 0.60: 
                anlik_teshis = "VF"
                anlik_guven = vf_olasiligi * 100
                
            elif afib_olasiligi > 0.60:
                anlik_teshis = "AFib"
                anlik_guven = afib_olasiligi * 100
                
            else:
                anlik_teshis = "N"
                # Normal'in güven skorunu her iki modelin en yüksek N skorundan al
                anlik_guven = max(normal_olasiligi_69, normal_olasiligi_300) * 100 

            # ---------------------------------------------------------
            # PANİK (YANLIŞ ALARM) ÖNLEYİCİ
            # ---------------------------------------------------------
            if anlik_teshis in ["VF", "AFib"]:
                self.kriz_sayaci += 1
            else:
                self.kriz_sayaci = 0 

            # Krizin arayüze/buluta yansıması için ard arda 2 kere doğrulanması lazım
            if self.kriz_sayaci >= 2:
                self.sonuc = anlik_teshis
                self.guven = anlik_guven
            else:
                self.sonuc = "N"
                # Kriz henüz doğrulanmadıysa da modelin gerçek Normal olasılığını yansıt
                self.guven = max(normal_olasiligi_69, normal_olasiligi_300) * 100

            return self.sonuc, self.guven

        except Exception as e:
            print(f"❌ AI Prediction Error: {e}")
            return "ERROR", 0.0