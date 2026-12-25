# config.py
import os

# --- SERİ PORT AYARLARI ---
# Windows'ta '9' gibi numara, Linux/Raspberry'de '/dev/ttyUSB0' gibi isim kullanılır.
SERIAL_PORT = os.environ.get("SERIAL_PORT", "/dev/ttyUSB0")
BAUD_RATE = 115200
SERIAL_TIMEOUT = 1

# --- SİNYAL AYARLARI ---
SAMPLE_RATE_HZ = 100.0  # Arduino EKG örnekleme hızı (10 ms)
EKG_LOWPASS_HZ = 40.0   # 50 Hz şebeke gürültüsünü bastıran alçak geçiren filtre

# --- BULUT (SUPABASE) AYARLARI ---
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
DB_TABLE_NAME = "sensor_verileri"

# --- SİSTEM AYARLARI ---
HASTA_ID = 1
# Raspberry Pi sıcaklık limiti (Derece)
CPU_TEMP_LIMIT = 75.0

# --- VERİ GÖNDERİM HIZLARI ---
# Postacı ne sıklıkla buluta çıkacak?
CLOUD_SEND_INTERVAL = 1.0  # saniye
# Bağlantı yokken bellekte bekletilecek en fazla paket (1 paket ~ 1 saniye)
CLOUD_MAX_QUEUE = 3600
