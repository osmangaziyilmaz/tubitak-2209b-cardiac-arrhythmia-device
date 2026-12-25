# main.py

import sys

from logger import SistemLoglayici
from veri_kaydedici import VeriKaydedici
from postaci import Postaci

from ekg import EKGModel
from spo2 import SPO2Model
from gsr import GSRModel
from piezo import PiezoModel

from plotter import ArayuzCizici

# REAL DEVICE
from arduino_comm import ArduinoComm

# SIMULATOR
from simulator import SensorSimulator


# LOG SYSTEM
sistem_log = SistemLoglayici()

sistem_log.bilgi(
    "Kardiyak Teletıp Sistemi Başlatılıyor..."
)

# ARCHIVE
arsiv = VeriKaydedici()

# CLOUD
bulut = Postaci()

# SENSOR MODELS
ekg_model = EKGModel()
spo2_model = SPO2Model()
gsr_model = GSRModel()
piezo_model = PiezoModel()


def veri_kapti(
    v_ekg,
    v_gsr,
    v_piezo,
    v_bpm,
    v_spo2
):

    # SENSOR DATA -> MODELS

    ekg_model.add_data(v_ekg)

    gsr_model.add_data(v_gsr)

    piezo_model.add_data(v_piezo)

    spo2_model.add_data(v_bpm, v_spo2)
    
    nefes_bpm = piezo_model.get_bpm()

    # SAVE CSV

    arsiv.veri_ekle(
        v_ekg,
        v_gsr,
        v_piezo,
        v_bpm,
        v_spo2
    )

    # GET AI RESULT

    aritmi_sonuc, aritmi_guven = (
        ekg_model.get_ai_result()
    )

    # SEND TO CLOUD

    bulut.add_data(
        v_ekg,
        v_gsr,
        nefes_bpm,
        v_bpm,
        v_spo2,
        aritmi_sonuc,
        aritmi_guven
    )


# --sim: Arduino olmadan yapay veriyle çalıştırır
if "--sim" in sys.argv:
    iletisim = SensorSimulator(veri_isleyici_callback=veri_kapti)
else:
    iletisim = ArduinoComm(veri_isleyici_callback=veri_kapti)

# GUI
arayuz = ArayuzCizici(
    ekg_model,
    spo2_model,
    gsr_model,
    piezo_model
)


if __name__ == '__main__':

    try:

        sistem_log.bilgi(
            "Background services starting..."
        )

        arsiv.baslat()

        bulut.baslat()
        ekg_model.baslat()

        baglanti_ok = iletisim.baslat()

        if baglanti_ok:

            sistem_log.bilgi(
                "Launching GUI..."
            )

            arayuz.baslat()

        else:

            sistem_log.hata(
                "Connection failed."
            )

            sys.exit()

    except KeyboardInterrupt:

        sistem_log.uyari(
            "System shutting down..."
        )

    finally:

        iletisim.durdur()

        arsiv.durdur()

        bulut.durdur()
        ekg_model.durdur()

        sistem_log.bilgi(
            "System safely stopped."
        )