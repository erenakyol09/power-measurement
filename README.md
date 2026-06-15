# 3-Fazlı Sistem Güç Hesaplama Simülatörü  
# Three-Phase Power Measurement Simulator

## 📋 Açıklama / Description

Bu projede 3-fazlı elektrik sistemlerinde ADC (Analog-to-Digital Converter) değerlerinden RMS ve güç hesaplamalarını simüle eden Python scriptleri bulunmaktadır.

This project contains Python scripts that simulate RMS and power calculations from ADC (Analog-to-Digital Converter) values in three-phase electrical systems.

---

## 🎯 Özellikler / Features

✅ **3-Fazlı Voltaj & Akım Simülasyonu**
- Parametrik ADC değer üretimi
- 120° faz ayrılması

✅ **RMS Hesaplamalar**
- Her faz için ayrı RMS değerleri
- Ortalama RMS değerleri

✅ **Güç Hesaplamalar**
- **Aktif Güç (P)** - Watt [W]
- **Reaktif Güç (Q)** - Volt-Amper Reactive [VAR]
- **Görünür Güç (S)** - Volt-Amper [VA]
- **Güç Faktörü (PF)** - 0 ile 1 arasında

✅ **Görselleştirme**
- Voltaj ve akım dalga formları
- Anlık güç grafikleri
- PNG formatında kayıt

---

## 📁 Dosyalar / Files

### 1. `three_phase_power_simulator.py` (Ana Modül / Main Module)
Ana simülatör sınıfını ve fonksiyonlarını içerir.

**Ana Bileşenler:**
- `ThreePhaseADCSimulator` - Simülatör sınıfı
- `generate_adc_values()` - ADC değerleri üret
- `calculate_rms()` - RMS hesapla
- `calculate_power()` - Güç parametrelerini hesapla
- `plot_waveforms()` - Grafikleri oluştur

**Kullanım:**
```python
from three_phase_power_simulator import ThreePhaseADCSimulator

# Simülatör oluştur
simulator = ThreePhaseADCSimulator(
    sampling_rate=10000,      # Hz
    frequency=50,             # Hz (şebeke frekansı)
    voltage_peak=325,         # V
    current_peak=14.1,        # A
    phase_shift=30            # Derece
)

# Simülasyonu çalıştır
results = simulator.simulate_and_calculate(cycles=5)
```

### 2. `examples.py` (Kullanım Örnekleri / Usage Examples)
Farklı senaryolarla örnek uygulamalar:

- **Örnek 1:** Dengeli Yük, 30° Faz Farkı (PF=0.866)
- **Örnek 2:** Birlik Güç Faktörü (PF=1.0) - Dirençsel Yük
- **Örnek 3:** 45° Faz Farkı (PF=0.707)
- **Örnek 4:** Yüksek Akım Durumu (20A RMS)
- **Örnek 5:** 60 Hz Sistem (Amerika)
- **Örnek 6:** Düşük Güç Faktörü (PF=0.259)
- **Senaryo Karşılaştırması:** Farklı PF değerleri

---

## 🚀 Kurulum / Installation

### Gereksinimler / Requirements
```bash
python3 >= 3.8
numpy >= 2.0
matplotlib >= 3.0
```

### Pip ile Kurulum / Install with Pip
```bash
pip3 install numpy matplotlib
```

---

## 💻 Çalıştırma / Usage

### Temel Kullanım / Basic Usage

**Ana simülatörü çalıştır:**
```bash
python3 three_phase_power_simulator.py
```

**Tüm örnekleri çalıştır:**
```bash
python3 examples.py
```

### Python İçinde Kullanım / Using in Python

```python
from three_phase_power_simulator import ThreePhaseADCSimulator, print_results

# Simülatör parametreleri
simulator = ThreePhaseADCSimulator(
    sampling_rate=10000,   # 10 kHz örnekleme
    frequency=50,          # 50 Hz şebeke
    voltage_peak=325,      # 230V RMS × √2
    current_peak=14.1,     # 10A RMS × √2
    phase_shift=30         # 30° faz farkı
)

# Simülasyonu çalıştır (5 periyod)
results = simulator.simulate_and_calculate(cycles=5)

# Sonuçları yazdır
print_results(results)

# ADC değerleri al
t, voltage_adc, current_adc = simulator.generate_adc_values(cycles=5)

# Güç hesapla
power_results = simulator.calculate_power(voltage_adc, current_adc)
print(f"Toplam Aktif Güç: {power_results['P_total']:.2f} W")
print(f"Güç Faktörü: {power_results['pf_total']:.3f}")
```

---

## 📊 Çıktılar / Outputs

### Konsol Çıktısı / Console Output
```
============================================================
3-FAZLI SISTEM GÜÇ HESAPLAMA SİMÜLATÖRÜ
============================================================

RMS DEĞERLERİ:
  Faz A Voltajı: 229.69 V
  Faz B Voltajı: 229.87 V
  Faz C Voltajı: 229.87 V

AKTİF GÜÇ (Watt):
  Faz A: 1982.30 W
  Faz B: 1984.28 W
  Faz C: 1986.26 W
  Toplam: 5952.84 W

GÜÇ FAKTÖRÜ:
  Faz A: 0.866
  Faz B: 0.866
  Faz C: 0.866
  Toplam: 0.866
```

### Grafik Çıktısı / Graph Output
- **Dosya:** `waveforms.png`
- **İçerik:**
  - Voltaj dalga formları (3 faz)
  - Akım dalga formları (3 faz)
  - Anlık güç (3 faz)

---

## 📐 Matematiksel Formüller / Mathematical Formulas

### RMS (Root Mean Square)
$$V_{RMS} = \sqrt{\frac{1}{n}\sum_{i=1}^{n} v_i^2}$$

### Aktif Güç (Real Power)
$$P = \sum_{i=1}^{3} \frac{1}{T}\int_0^T v_i(t) \cdot i_i(t) \, dt$$

### Görünür Güç (Apparent Power)
$$S = V_{RMS} \times I_{RMS}$$

### Reaktif Güç (Reactive Power)
$$Q = \sqrt{S^2 - P^2}$$

### Güç Faktörü (Power Factor)
$$PF = \frac{P}{S} = \cos(\phi)$$

Burada $\phi$ voltaj ve akım arasındaki faz açısıdır.

---

## 🔧 Parametreler / Parameters

### ThreePhaseADCSimulator Parametreleri

| Parametre | Varsayılan | Açıklama |
|-----------|-----------|----------|
| `sampling_rate` | 10000 | ADC örnekleme frekansı (Hz) |
| `frequency` | 50 | Şebeke frekansı (Hz) |
| `voltage_peak` | 325 | Voltaj tepe değeri (V) |
| `current_peak` | 14.1 | Akım tepe değeri (A) |
| `phase_shift` | 30 | Faz farkı (Derece) |

### Faz Farkı ve Güç Faktörü İlişkisi
| Faz Farkı | Güç Faktörü | Yük Türü |
|-----------|-----------|----------|
| 0° | 1.000 | Dirençsel |
| 18° | 0.951 | Hafif Endüktif |
| 30° | 0.866 | Orta Endüktif |
| 45° | 0.707 | Ağır Endüktif |
| 60° | 0.500 | Çok Endüktif |

---

## 📝 Örnek Uygulamalar / Example Applications

### Uygulamalar I: Yük Analizi
```python
# Makine yükünü analiz et
simulator = ThreePhaseADCSimulator(
    voltage_peak=325,
    current_peak=28.3,  # 20A RMS
    phase_shift=35      # Endüktif yük
)
results = simulator.simulate_and_calculate(cycles=10)
```

### Uygulama II: Enerji Kalitesi Kontrolü
```python
# Enerji kalitesini kontrol et
PF_targets = [0.90, 0.95, 1.00]
for target_pf in PF_targets:
    phase_shift = np.arccos(target_pf) * 180 / np.pi
    # Simülasyon yap...
```

### Uygulama III: Periyodik Ölçüm
```python
# 5 periyod üzerinde ölçüm yap ve ortalama al
results = simulator.simulate_and_calculate(cycles=5)
avg_power = results['P_total'] / 5
```

---

## 🐛 Hata Ayıklama / Troubleshooting

### Matplotlib Grafikleri Gösterilmiyor
```python
import os
os.environ['MPLBACKEND'] = 'Agg'
```

### NumPy/Matplotlib Yüklü Değil
```bash
pip3 install numpy matplotlib --user
```

### ADC Değerleri Anormal
- Parametreleri kontrol edin
- `sampling_rate` en az şebeke frekansının 10 katı olmalı

---

## 📚 Referanslar / References

- IEC 61000-4-30: Power Quality Measurement Methods
- IEEE 1459-2010: Reactive Power Measurement
- EN 61000-2-2: Electromagnetic Compatibility

---

## 📄 Lisans / License

Bu proje açık kaynaktır ve eğitim amaçlıdır.

---

## 👤 Hazırlayan / Author

Eren Akyol  
Tarih / Date: Haziran 2026 / June 2026

---

## 🤝 Katkılar / Contributions

Sorular ve öneriler için benimle iletişime geçin.

For questions and suggestions, please contact me.
