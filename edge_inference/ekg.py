# ekg.py

import threading
import time
from collections import deque

import scipy.signal as signal

import config


class EKGModel:
    def __init__(self, ai=None, buffer_size=300):
        # Tek havuz yeter: 69'luk pencere, 300'lük pencerenin son 69 örneğidir.
        self.data_300 = deque([350.0] * buffer_size, maxlen=buffer_size)

        # 50 Hz şebeke gürültüsü: 100 Hz örneklemede 50 Hz tam Nyquist sınırıdır,
        # notch filtre kurulamaz. Bu yüzden 40 Hz alçak geçiren filtre kullanılır.
        self.sos = signal.butter(
            4, config.EKG_LOWPASS_HZ, btype="low", fs=config.SAMPLE_RATE_HZ, output="sos"
        )

        if ai is None:
            from ai_model import AritmiAI
            ai = AritmiAI()
        self.ai = ai
        self.aritmi_sonucu = "WAITING"
        self.aritmi_guven = 0.0

        self._kilit = threading.Lock()
        self._calisiyor = False

    def baslat(self):
        # Tahmin ayrı thread'de çalışır; seri port okumasını bekletmez.
        self._calisiyor = True
        threading.Thread(target=self._tahmin_dongusu, daemon=True).start()

    def durdur(self):
        self._calisiyor = False

    def add_data(self, val):
        with self._kilit:
            self.data_300.append(val)

    def _tahmin_dongusu(self):
        while self._calisiyor:
            time.sleep(1.0)
            self.tahmin_yap()

    def tahmin_yap(self):
        with self._kilit:
            ham = list(self.data_300)
        self.aritmi_sonucu, self.aritmi_guven = self.ai.tahmin_et(
            self.get_filtered_data(ham[-69:]), self.get_filtered_data(ham), ham
        )

    def get_filtered_data(self, ham_liste=None):
        if ham_liste is None:
            with self._kilit:
                ham_liste = list(self.data_300)
        if len(ham_liste) > 15:
            return list(signal.sosfiltfilt(self.sos, ham_liste))
        return ham_liste

    def get_latest_raw(self):
        return self.data_300[-1]

    def get_ai_result(self):
        return self.aritmi_sonucu, self.aritmi_guven
