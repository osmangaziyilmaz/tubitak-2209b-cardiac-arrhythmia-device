# Cardiac Arrhythmia Assessment Device

EKG, SpO2, nabız, cilt iletkenliği (GSR) ve solunumu birlikte izleyen, aritmi sınıflandırmasını buluta değil cihazın kendisine (Raspberry Pi) yaptıran teletıp prototipi. Eskişehir Osmangazi Üniversitesi Elektrik-Elektronik Mühendisliği bitirme projesi (2026), TÜBİTAK 2209-B destekli.

> **Uyarı:** Bu bir öğrenci prototipidir, tıbbi cihaz değildir. Teşhis ya da tedavi kararı için kullanılamaz.

| Prototip | Canlı EKG | Mobil uyarı |
|---|---|---|
| <img src="assets/hardware_prototype.jpg" height="260" alt="Prototip kartında gerilim ölçümü"> | <img src="assets/live_ekg_waveform.png" height="200" alt="Yerel arayüzde canlı EKG"> | <img src="assets/mobile_alert.png" height="260" alt="Mobil uygulamada kritik durum bildirimi"> |

## Sistem

![Sistem mimarisi](assets/system_architecture.png)

1. **Arduino Uno** sensörleri okur, 100 Hz hedefle `EKG,GSR,Piezo,Nabız,SpO2` satırı gönderir (USB seri, 115200 baud).
2. **Raspberry Pi** sinyali filtreler, iki 1D CNN modelini saniyede bir çalıştırır, kriz skorunu hesaplar ve yerel CSV kaydı tutar.
3. **Supabase** ölçümleri saklar. Bağlantı koparsa paketler bellekte bekler (en çok yaklaşık 1 saat), sonra ölçüm zamanlarıyla gönderilir.
4. **Web paneli** hasta ve hekime canlı değerleri ve geçmişi gösterir. (Mobil uygulamanın kodu bu depoda yok.)

Bağlantılar: [pin tablosu](hardware/pinout_table.md), [devre şeması](hardware/circuit_schematic.png).

## Neden iki pencere?

| Model | Pencere | Kullanıldığı karar | Gerekçe |
|---|---|---|---|
| `en_iyi_1d_cnn_modeli.h5` | 69 örnek | VF | Kısa pencere dalga biçimine (QRS morfolojisi) odaklanır |
| `dev_afib_model_300_sample.h5` | 300 örnek | AFib | Uzun pencere ritim bağlamını taşır |

Bir sınıfın olasılığı %60'ı geçerse aday alarm oluşur; art arda iki tahminde doğrulanmadan gösterilmez. Elektrot kopuksa sonuç "Normal" değil `SINYAL_YOK` olur.

Mimari (`.h5` dosyalarından okunmuştur):

- **69:** Conv1D 32×5 → Conv1D 64×3 → Conv1D 128×3 → Dense 128 → Dense 64 → 3 sınıf (138.371 parametre)
- **300:** Conv1D 32×7 → Conv1D 64×5 → Conv1D 128×3 → Dense 128 → 3 sınıf (593.731 parametre)

## Kriz Şiddet Skoru

0 (risk yok) ile 1 (en yüksek risk) arasında ağırlıklı toplam: [`crisis_scoring.py`](edge_inference/crisis_scoring.py)

| Ölçüm | Ağırlık | Risk 0 | Risk 1 |
|---|---|---|---|
| EKG sınıfı × güven | %50 | Normal | VF (AFib: 0,6) |
| SpO2 | %20 | ≥ %95 | ≤ %85 |
| Nabız | %15 | 60-100 | ≤ 40 veya ≥ 130 |
| Solunum | %10 | 12-20 | ≤ 5 veya ≥ 30 |
| GSR (ham ADC) | %5 | ≤ 400 | ≥ 700 |

Okunamayan sensör hesaptan çıkarılır, ağırlığı diğerlerine dağıtılır ve sonuçta "Eksik" olarak belirtilir. Eşikler klinik olarak doğrulanmamıştır.

## Çalıştırma

```bash
pip install -r requirements.txt
cd edge_inference
python main.py --sim     # Arduino olmadan, yapay veriyle
python main.py           # gerçek cihazla
```

`--sim` verisi gerçek EKG değil, sinüs dalgasıdır; yalnızca veri akışını ve arayüzü denemek içindir. Bu modda görülen "VF" sonucu anlam taşımaz.

Bulut için `SUPABASE_URL` ve `SUPABASE_KEY` ortam değişkenlerini tanımlayın ([örnek](edge_inference/.env.example)); tanımlı değilse sistem yalnızca yerel çalışır. Arduino kodu "MAX30100lib" kütüphanesini ister.

Web paneli: `web_dashboard/index.html` içindeki iki Supabase değerini doldurun, Supabase Auth'ta kullanıcı açın ve [erişim kurallarını](docs/supabase_rls.sql) uygulayın.

Testler (donanım gerekmez): `python -m unittest discover tests`. Model kontrolü: `python edge_inference/check_models.py`

## Doğrulama bulguları ve bilinen sınırlar

- **Model başarısı belgelenmedi.** Eğitim defteri, veri bölmesi ve Confusion Matrix/F1 sonuçları bu depoda yok. Tezdeki "near-perfect" ve posterdeki "high-accuracy", "validated in the field" ifadeleri bu nedenle ölçülmüş bir başarı oranı olarak okunmamalıdır.
- **AFib için ön işleme uyumu gerekiyor.** 300 örneklik model eldeki AFib örneğini ham sinyalde %77 olasılıkla tanıyor, cihazdaki standardizasyondan sonra ise tanımıyor. Eğitim ile cihazdaki ön işlemenin eşleştirilmesi sıradaki adımdır.
- **VF yanlış alarmı yüksek görünüyor.** Prototip kayıtlarından alınan 1.276 pencerenin %27'si VF çıktı (eski filtreyle %25). Kayıtların klinik etiketi yok. Olası neden, modelin kalp atımına hizalı pencerelerle eğitilip kayan pencerelerle kullanılması.
- **Örnekleme hızı.** Prototiple alınan 49 kayıtta gerçek hız 26-88 Hz (medyan 71 Hz) çıktı; hedef 100 Hz. Okuma döngüsündeki bekleme kaldırıldı ve model tahmini ayrı thread'e alındı. Düzeltilen sürüm donanımda henüz ölçülmedi.
- **Eğitim ve cihaz hızı farkı.** MIT-BIH kayıtları 360 Hz, cihaz 100 Hz'dir. Kodda yeniden örnekleme yok; aynı sayıda örnek farklı süreye karşılık gelir.
- **Filtre.** Tezdeki 50 Hz notch filtre 100 Hz örneklemede kurulamaz (50 Hz Nyquist sınırıdır). Yerine 40 Hz alçak geçiren filtre kullanılıyor.
- **Gecikme.** Tezdeki 50 ms altı çıkarım süresi için Raspberry Pi ölçüm kaydı yok. Bir Windows bilgisayarda (yalnız CPU) iki modelin art arda tahmini yaklaşık 175 ms sürdü.
- **Hareket ve temas.** EKG hareket artefaktlarından etkilenir; MAX30100 parmak teması bozulunca 0 gönderir.
- **Güvenlik.** RLS kuralları örnektir. Cihaz ortak anahtarla veri ekler; ürün için cihaz başına kimlik gerekir.

Tez ve poster prototipin Haziran 2026 hâlini anlatır; kodla ayrıştıkları yerde bu sayfa günceldir. Ekran görüntüleri de o döneme aittir.

**Sıradaki adım:** modelleri cihazın örnekleme hızı ve ön işlemesiyle yeniden eğitmek, hasta bazında ayrılmış test kümesinde sınıf başına duyarlılık ve F1 raporlamak.

## Belgeler ve ekip

[Bitirme tezi](docs/Graduation_Thesis.pdf) · [Poster](docs/Project_Poster.pdf) · [Web paneli ekranı](assets/web_dashboard.png) · [Mobil uygulama ekranı](assets/mobile_app.png)

Cengizhan Gişi, Osman Gazi Yılmaz, Dijar Nushi. Danışman: Dr. Öğr. Üyesi Faruk Dirisağlık.

Ekip projenin tüm aşamalarında birlikte çalıştı; tezdeki iş paketi tablosu kişisel katkıların tam dökümü değildir.
