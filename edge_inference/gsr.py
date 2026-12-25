# gsr.py
from collections import deque

class GSRModel:
    def __init__(self, buffer_size=200):
        # Sadece veriyi tutar. (GSR değerleri genelde 500 civarı başlar)
        self.data = deque([500.0] * buffer_size, maxlen=buffer_size)

    def add_data(self, val):
        """Orkestra şefinden (main.py) gelen yeni iletkenlik verisini listeye ekler."""
        self.data.append(val)

    def get_data(self):
        """Plotter grafiği çizerken tüm listeyi çekmek için bu fonksiyonu kullanır."""
        return list(self.data)

    def get_latest(self):
        """Arayüzdeki anlık stres seviyesini (metin olarak) yazdırmak için son veriyi döndürür."""
        return self.data[-1]