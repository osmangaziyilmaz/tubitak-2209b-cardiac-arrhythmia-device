# spo2.py
from collections import deque

class SPO2Model:
    def __init__(self, buffer_size=200):
        # Sadece veriyi depolayan listeler (Grafik veya eksen yok)
        self.bpm_data = deque([0.0] * buffer_size, maxlen=buffer_size)
        self.spo2_data = deque([0.0] * buffer_size, maxlen=buffer_size)

    def add_data(self, bpm_val, spo2_val):
        """Orkestra şefinden gelen yeni Nabız ve SpO2 verisini hafızaya ekler."""
        self.bpm_data.append(bpm_val)
        self.spo2_data.append(spo2_val)

    def get_data(self):
        """Plotter (Arayüz) grafiği çizerken tüm listeyi topluca buradan çeker."""
        return list(self.bpm_data), list(self.spo2_data)

    def get_latest(self):
        """Arayüzdeki anlık text yazıları (örn: 'Nabız: 85') için sadece son veriyi döndürür."""
        return self.bpm_data[-1], self.spo2_data[-1]