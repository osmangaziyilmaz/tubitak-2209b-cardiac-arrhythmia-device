# arduino_comm.py

import threading
import time

import serial

import config


class ArduinoComm:
    def __init__(self, veri_isleyici_callback=None):
        self.port = config.SERIAL_PORT
        self.baud = config.BAUD_RATE
        self.timeout = config.SERIAL_TIMEOUT
        self.ser = None
        self.calisiyor = False
        self.veri_isleyici = veri_isleyici_callback

    def baslat(self):
        try:
            # Sadece rakam girildiyse COM ekle (Windows), değilse direkt kullan (Linux/Raspberry)
            port_adi = f"COM{self.port}" if str(self.port).isdigit() else self.port
            self.ser = serial.Serial(port_adi, self.baud, timeout=self.timeout)
            self.calisiyor = True
            print(f"✅ Bağlantı Kuruldu: {port_adi} üzerinden sensörler dinleniyor...")
            threading.Thread(target=self._okuma_dongusu, daemon=True).start()
            return True
        except Exception as e:
            print(f"❌ SERİ PORT HATASI: Cihaz takılı mı veya başka bir program portu kullanıyor mu?\nDetay: {e}")
            return False

    def durdur(self):
        self.calisiyor = False
        time.sleep(0.5)
        if self.ser and self.ser.is_open:
            self.ser.close()
            print("🛑 Sensör dinlemesi durduruldu ve port kapatıldı.")

    def _okuma_dongusu(self):
        while self.calisiyor:
            try:
                # readline satır gelene kadar bekler (en çok SERIAL_TIMEOUT).
                # Ek bir sleep, gelen veriden yavaş kalıp örnek kaybına yol açar.
                satir = self.ser.readline().decode("utf-8").strip()
            except UnicodeDecodeError:
                continue  # bozuk satırı atla
            except serial.SerialException as e:
                if self.calisiyor:
                    print(f"⚠️ Seri port okunamıyor: {e}")
                    time.sleep(1)
                continue

            parcalar = satir.split(",")
            if len(parcalar) != 5:
                continue
            try:
                degerler = [float(p) for p in parcalar]
            except ValueError:
                continue

            # Sıra: EKG, GSR, Piezo, Nabız, SpO2
            if self.veri_isleyici:
                self.veri_isleyici(*degerler)
