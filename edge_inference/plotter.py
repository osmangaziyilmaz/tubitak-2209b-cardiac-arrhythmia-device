# plotter.py

import tkinter as tk
import matplotlib.animation as animation

from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg
)

from matplotlib.figure import Figure

import numpy as np


class ArayuzCizici:

    def __init__(
        self,
        ekg_model,
        spo2_model,
        gsr_model,
        piezo_model
    ):

        self.ekg_model = ekg_model
        self.spo2_model = spo2_model
        self.gsr_model = gsr_model
        self.piezo_model = piezo_model

        self.window = tk.Tk()

        self.window.title(
            "Kardiyak Teletıp İzleme Merkezi"
        )

        self.window.geometry("1400x800")

        self.fig = Figure(
            figsize=(12, 8),
            dpi=100
        )

        self.fig.patch.set_facecolor('#f4f4f4')

        self.ax_ekg = self.fig.add_subplot(221)
        self.ax_spo2 = self.fig.add_subplot(222)
        self.ax_gsr = self.fig.add_subplot(223)
        self.ax_piezo = self.fig.add_subplot(224)

        self._eksenleri_hazirla()

        self.canvas = FigureCanvasTkAgg(
            self.fig,
            master=self.window
        )

        self.canvas.get_tk_widget().pack(
            side=tk.RIGHT,
            fill=tk.BOTH,
            expand=True
        )

        self.fig.tight_layout()

        self.ani = animation.FuncAnimation(
            self.fig,
            self._grafikleri_guncelle,
            interval=50,
            blit=False
        )

    def _eksenleri_hazirla(self):

        # EKG

        self.ax_ekg.set_ylim(0, 1000)

        self.ax_ekg.set_title(
            "EKG",
            fontsize=12,
            weight='bold'
        )

        self.line_ekg, = self.ax_ekg.plot(
            [],
            [],
            color='#007ACC',
            linewidth=1.5
        )

        self.txt_ekg = self.ax_ekg.text(
            0.02,
            0.90,
            "",
            transform=self.ax_ekg.transAxes,
            color='#007ACC',
            weight='bold'
        )

        self.txt_ai = self.ax_ekg.text(
            0.02,
            0.82,
            "",
            transform=self.ax_ekg.transAxes,
            color='red',
            weight='bold'
        )

        # SPO2

        self.ax_spo2.set_ylim(0, 150)

        self.ax_spo2.set_title(
            "Nabız ve SpO2",
            fontsize=12,
            weight='bold'
        )

        self.line_bpm, = self.ax_spo2.plot(
            [],
            [],
            color='#E74C3C',
            linewidth=1.5,
            label="BPM"
        )

        self.line_spo2, = self.ax_spo2.plot(
            [],
            [],
            color='#3498DB',
            linewidth=1.5,
            label="SpO2"
        )

        self.ax_spo2.legend(loc="upper right")

        self.txt_spo2 = self.ax_spo2.text(
            0.02,
            0.85,
            "",
            transform=self.ax_spo2.transAxes,
            color='#E74C3C',
            weight='bold'
        )

        # GSR

        self.ax_gsr.set_ylim(0, 1023)

        self.ax_gsr.set_title(
            "GSR",
            fontsize=12,
            weight='bold'
        )

        self.line_gsr, = self.ax_gsr.plot(
            [],
            [],
            color='red',
            linewidth=1.5
        )

        self.txt_gsr = self.ax_gsr.text(
            0.02,
            0.90,
            "",
            transform=self.ax_gsr.transAxes,
            color='red',
            weight='bold'
        )

        # PIEZO

        self.ax_piezo.set_ylim(0, 500)

        self.ax_piezo.set_title(
            "Respiration",
            fontsize=12,
            weight='bold'
        )

        self.line_piezo, = self.ax_piezo.plot(
            [],
            [],
            color='#1ABC9C',
            linewidth=1.5
        )

        self.txt_piezo = self.ax_piezo.text(
            0.02,
            0.90,
            "",
            transform=self.ax_piezo.transAxes,
            color='#1ABC9C',
            weight='bold'
        )

    def _grafikleri_guncelle(self, i):

        # EKG

        ekg_data = self.ekg_model.get_filtered_data()

        self.line_ekg.set_data(
            np.arange(len(ekg_data)),
            ekg_data
        )

        self.ax_ekg.set_xlim(
            0,
            max(len(ekg_data), 1)
        )

        self.txt_ekg.set_text(
            f"Value: "
            f"{self.ekg_model.get_latest_raw():.0f}"
        )

        sonuc, guven = (
            self.ekg_model.get_ai_result()
        )

        self.txt_ai.set_text(
            f"AI: {sonuc} | %{guven:.1f}"
        )

        # SPO2

        bpm_data, spo2_data = (
            self.spo2_model.get_data()
        )

        self.line_bpm.set_data(
            np.arange(len(bpm_data)),
            bpm_data
        )

        self.line_spo2.set_data(
            np.arange(len(spo2_data)),
            spo2_data
        )

        self.ax_spo2.set_xlim(
            0,
            max(len(bpm_data), 1)
        )

        son_bpm, son_spo2 = (
            self.spo2_model.get_latest()
        )

        self.txt_spo2.set_text(
            f"BPM: {son_bpm:.0f} | "
            f"SpO2: %{son_spo2:.0f}"
        )

        # GSR

        gsr_data = self.gsr_model.get_data()

        self.line_gsr.set_data(
            np.arange(len(gsr_data)),
            gsr_data
        )

        self.ax_gsr.set_xlim(
            0,
            max(len(gsr_data), 1)
        )

        self.txt_gsr.set_text(
            f"GSR: "
            f"{self.gsr_model.get_latest():.0f}"
        )

        # PIEZO

        piezo_data = self.piezo_model.get_data()

        self.line_piezo.set_data(
            np.arange(len(piezo_data)),
            piezo_data
        )

        self.ax_piezo.set_xlim(
            0,
            max(len(piezo_data), 1)
        )

        self.txt_piezo.set_text(
            f"Signal: "
            f"{self.piezo_model.get_latest():.0f}"
        )

        return (
            self.line_ekg,
            self.line_bpm,
            self.line_spo2,
            self.line_gsr,
            self.line_piezo
        )

    def baslat(self):

        self.window.mainloop()