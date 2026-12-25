#include <Wire.h>
#include "MAX30100_PulseOximeter.h"

PulseOximeter pox;
uint32_t tsLastReport = 0;

// Sensörlerin son okunma zamanları (ms)
uint32_t ekgZaman = 0;
uint32_t gsrZaman = 0;
uint32_t piezoZaman = 0;

// Verileri tutacağımız kutular
int ekg_val = 0;
int gsr_val = 0;
int piezo_val = 0;
float hr_val = 0;
int spo2_val = 0;

// Analog pinler (EKG: A0)
const int GSR_PIN = A2; 
const int PIEZO_PIN = A3;

// Çarpıntı (Beat) yazısını sildik, Python'u yormasın
void onBeatDetected() {
    // İçi boş, sadece ritim algılandığını kütüphane bilsin yeter
}

void setup() {
    // Ortak hızımız: 115200 (SpO2'nin hatrına)
    Serial.begin(115200);

    // EKG Setup
    pinMode(10, INPUT); // Setup for leads off detection LO +
    pinMode(11, INPUT); // Setup for leads off detection LO -

    // SpO2 Setup
    if (!pox.begin()) {
        Serial.println("HATA");
        for(;;);
    } else {
        Serial.println("HAZIR");
    }
    pox.setOnBeatDetectedCallback(onBeatDetected);
}

void loop() {
    // Bu kod asla durmamalı, o yüzden delay kullanmıyoruz
    pox.update();

    uint32_t suAn = millis();

    // 1. EKG GÜNCELLEMESİ (10 ms = 100 Hz)
    if (suAn - ekgZaman >= 10) {
        if((digitalRead(10) == 1)||(digitalRead(11) == 1)){
            ekg_val = 0;
        } else {
            ekg_val = analogRead(A0);
        }
        // Sabit adım: döngü gecikmesi birikip hızı 100 Hz altına düşürmesin.
        // Uzun duraklamada arayı kapatmaya çalışma, zamanı yeniden başlat.
        ekgZaman += 10;
        if (suAn - ekgZaman >= 10) ekgZaman = suAn;
        
        // EKG en hızlı veri olduğu için, paketlemeyi ve Python'a göndermeyi 
        // EKG'nin hızına bağladık ki grafik jilet gibi aksın.
        // Satır biçimi: EKG,GSR,Piezo,Nabız,SpO2
        Serial.print(ekg_val);
        Serial.print(",");
        Serial.print(gsr_val);
        Serial.print(",");
        Serial.print(piezo_val);
        Serial.print(",");
        Serial.print(hr_val);
        Serial.print(",");
        Serial.println(spo2_val);
    }

    // 2. GSR GÜNCELLEMESİ (20 ms)
    if (suAn - gsrZaman >= 20) {
        gsr_val = analogRead(GSR_PIN);
        gsrZaman = suAn;
    }

    // 3. PIEZO GÜNCELLEMESİ (50 ms)
    if (suAn - piezoZaman >= 50) {
        piezo_val = analogRead(PIEZO_PIN);
        piezoZaman = suAn;
    }

    // 4. SPO2 GÜNCELLEMESİ (1000 ms)
    if (suAn - tsLastReport > 1000) {
        hr_val = pox.getHeartRate();
        spo2_val = pox.getSpO2();
        tsLastReport = suAn;
    }
}