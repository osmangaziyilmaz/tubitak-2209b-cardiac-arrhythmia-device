# piezo.py

import time
import numpy as np
from collections import deque
from scipy.signal import find_peaks

class PiezoModel:
    def __init__(self, buffer_size=2000):
        # 2000 samples at 100Hz holds about 20 seconds of data 
        # (Plenty of time to catch 4-5 breaths)
        self.data = deque(maxlen=buffer_size)
        
        self.son_bpm = 16.0 
        self.son_hesaplama_zamani = 0
        
        # Pre-fill the buffer with safe empty data so it doesn't crash on startup
        su_an = time.time()
        for i in range(buffer_size):
            self.data.append((su_an - (buffer_size - i) * 0.01, 0.0))

    def add_data(self, val):
        """Saves both the raw voltage AND the exact time it arrived."""
        self.data.append((time.time(), val))

    def get_data(self):
        """Returns only the voltages for the Plotter GUI."""
        return [d[1] for d in self.data]

    def get_latest(self):
        """Returns the immediate raw voltage for the Plotter GUI text."""
        return self.data[-1][1]

    def get_bpm(self):
        """Analyzes the raw wave to calculate Breaths Per Minute."""
        su_an = time.time()
        
        # Only do the heavy math once per second to save CPU
        if su_an - self.son_hesaplama_zamani < 1.0:
            return self.son_bpm

        self.son_hesaplama_zamani = su_an

        # Extract times and voltages
        zamanlar = np.array([d[0] for d in self.data])
        sinyal = np.array([d[1] for d in self.data])

        # 1. Smooth the signal (15-point moving average to remove static noise)
        pencere = 15
        yumusak_sinyal = np.convolve(sinyal, np.ones(pencere)/pencere, mode='valid')
        zamanlar_gecerli = zamanlar[pencere-1:]

        # 2. Calculate dynamic sampling rate (Hz)
        gecen_sure = zamanlar_gecerli[-1] - zamanlar_gecerli[0]
        if gecen_sure <= 0: return self.son_bpm
        hz = len(zamanlar_gecerli) / gecen_sure

        # 3. Breaths are slow: require at least 1.2 seconds between peaks (Max 50 BPM)
        min_mesafe = int(1.2 * hz)

        # 4. Find the peaks (prominence=10 ensures we ignore tiny voltage twitches)
        tepeler, _ = find_peaks(yumusak_sinyal, distance=min_mesafe, prominence=10)

        # 5. Calculate BPM based on the time between peaks
        if len(tepeler) >= 2:
            tepe_zamanlari = zamanlar_gecerli[tepeler]
            zaman_farklari = np.diff(tepe_zamanlari)
            ortalama_saniye = np.mean(zaman_farklari)
            
            if ortalama_saniye > 0:
                hesaplanan_bpm = 60.0 / ortalama_saniye
                # Clamp it to realistic human bounds (0 to 40)
                self.son_bpm = max(0.0, min(40.0, hesaplanan_bpm))

        return self.son_bpm