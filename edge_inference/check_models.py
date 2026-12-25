# check_models.py
"""İki modeli etiketli altı EKG örneğiyle dener: ham sinyal ve cihazdaki ön işleme.

Bu bir duman testidir; altı örnek başarı oranı hesaplamak için yeterli değildir.
"""
import json
from pathlib import Path

import numpy as np
from tensorflow.keras.models import load_model

KLASOR = Path(__file__).parent
SINIFLAR = ["N", "AFib", "VF"]
MODELLER = {"69": "en_iyi_1d_cnn_modeli.h5", "300": "dev_afib_model_300_sample.h5"}

ornekler = json.loads((KLASOR / "ornek_ekg.json").read_text(encoding="utf-8"))

print(f"{'Model':<6}{'Girdi':<8}{'Ön işleme':<12}{'Tahmin':<8}N / AFib / VF")
for boyut, dosya in MODELLER.items():
    model = load_model(KLASOR / dosya, compile=False)
    for etiket, veri in ornekler[boyut].items():
        ham = np.array(veri, dtype=np.float32)
        standart = (ham - ham.mean()) / (ham.std() + 1e-8)  # ai_model.py ile aynı
        for ad, x in (("ham", ham), ("cihaz", standart)):
            p = model.predict(x.reshape(1, -1, 1), verbose=0)[0]
            print(f"{boyut:<6}{etiket:<8}{ad:<12}{SINIFLAR[p.argmax()]:<8}"
                  + " / ".join(f"{v:.2f}" for v in p))
