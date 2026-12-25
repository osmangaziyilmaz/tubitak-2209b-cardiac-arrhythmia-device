# Pin bağlantıları (Arduino Uno)

| Modül | Modül pini | Arduino pini |
|---|---|---|
| AD8232 (EKG) | OUTPUT | A0 |
| AD8232 | LO+ | D10 |
| AD8232 | LO- | D11 |
| AD8232 | 3.3V / GND | 3.3V / GND |
| MAX30100 (SpO2, nabız) | SDA | A4 |
| MAX30100 | SCL | A5 |
| MAX30100 | VIN / GND | 3.3V / GND |
| GSR | SIG | A2 |
| GSR | VCC / GND | 5V / GND |
| Piezo (solunum) | S | A3 |
| Piezo | + / - | 5V / GND |

Arduino → Raspberry Pi: USB seri, 115200 baud. Satır biçimi: `EKG,GSR,Piezo,Nabız,SpO2`
Kaynak: bitirme tezi, Tablo 1-4.
