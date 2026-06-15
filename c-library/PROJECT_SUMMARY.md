# C Kütüphane Projesi Özet / C Library Project Summary

## 📦 Proje İçeriği / Project Contents

```
c-library/
├── power_measurement.h           ← Ana header dosyası / Main header
├── power_measurement.c           ← Kütüphane implementasyonu / Library implementation
├── example_basic.c               ← Temel örnek / Basic example  
├── example_device.c              ← Cihaz örneği / Device example
├── Makefile                      ← Make build sistemi
├── CMakeLists.txt               ← CMake build sistemi
├── README.md                     ← Kütüphane dokümantasyonu / Library documentation
├── DEVICE_INTEGRATION.md         ← Cihaz entegrasyonu / Device integration guide
└── (build artifacts after compilation)
    ├── build/                    ← Object dosyaları
    ├── lib/                      ← Generated libraries
    │   ├── libpower.a            ← Statik kütüphane / Static library
    │   └── libpower.so           ← Dinamik kütüphane / Shared library
    └── bin/                      ← Executable programlar
        ├── example_basic         ← Temel örnek program
        └── example_device        ← Cihaz entegrasyon örneği
```

---

## ✨ Ana Özellikler / Key Features

### ⚡ Fast Task (Hızlı Görev)
- **Amaç:** Gerçek zamanlı güç hesaplaması
- **Frekans:** 50+ Hz
- **İşlemler:**
  - RMS Voltaj/Akım hesabı
  - Aktif, Reaktif, Görünür Güç
  - Güç Faktörü
- **Gecikme:** < 5 ms

### 📝 Slow Task (Yavaş Görev)
- **Amaç:** Veri kaydı ve analiz
- **Frekans:** 5-10 Hz
- **İşlemler:**
  - CSV dosyasına kayıt
  - İstatistiksel analiz
  - Geçmiş veri depolaması (1000 kayıt)

### 🎛️ Task Scheduler
- Fast ve Slow task'ları koordine eder
- Multitasking desteği
- Durum yönetimi

---

## 🚀 Kullanım Şekliyle Başlama / Usage by Mode

### Mode 1: Hızlı Test / Quick Test

```bash
cd c-library
make all
make run-basic
```

**Çıktı:** Temel simülasyon, 5 periyod işleme

### Mode 2: Cihaz Simülasyonu / Device Simulation

```bash
cd c-library  
make run-device
```

**Çıktı:** 2 saniye boyunca multi-tasking simülasyonu

### Mode 3: Kendi Programınız / Your Own Program

```c
#include "power_measurement.h"

int main() {
    // Scheduler oluştur / Create scheduler
    TaskScheduler_t* sched = TaskScheduler_Create("my_log.log", 10);
    
    // Loop'ta:
    TaskScheduler_ProcessADCSample(sched, voltage, current);
    TaskScheduler_ExecuteFastTask(sched, &config);
    
    // Temizle / Cleanup
    TaskScheduler_Destroy(sched);
}
```

Derle:
```bash
gcc -I. -o myprogram myprogram.c power_measurement.c -lm
./myprogram
```

---

## 📊 Veri Akışı / Data Flow

```
Physical System
    ↓ (ADC Sampling @ 10 kHz)
Raw ADC Values
    ↓ (Convert to Float)
Voltage/Current Arrays
    ↓ (TaskScheduler_ProcessADCSample)
Fast Task Buffer
    ↓ (FastTask_ProcessCycle)
RMS Calculations
    ↓
Quick Power Metrics
    ├─ Active Power (W)
    ├─ Reactive Power (VAR)
    ├─ Apparent Power (VA)
    └─ Power Factor
    ↓ (Every N cycles)
Slow Task
    ├─ CSV Logging
    ├─ Statistics
    ├─ Alerts
    └─ Network Send
```

---

## 🔧 Derlemme Seçenekleri / Build Options

### Option 1: Make (Basit / Simple)

```bash
make              # Hepsini derle / Build all
make run-basic    # Temel örneği çalıştır
make run-device   # Cihaz örneğini çalıştır
make clean        # Temizle
```

### Option 2: CMake (Profesyonel / Professional)

```bash
mkdir build && cd build
cmake ..
make
make run_basic
make run_device
```

### Option 3: Manual (Hassas Kontrol / Fine Control)

```bash
# Statik kütüphane
gcc -c -fPIC -O2 power_measurement.c -o power_measurement.o
ar rcs libpower.a power_measurement.o

# Dinamik kütüphane  
gcc -shared -fPIC power_measurement.c -o libpower.so -lm

# Örnek program
gcc -I. example_basic.c power_measurement.c -o example_basic -lm
./example_basic
```

---

## 📈 Simülasyon Parametreleri / Simulation Parameters

### Temel Örnek / Basic Example
```
Örnekleme Hızı / Sampling Rate: 10 kHz
Şebeke Frekansı / Grid Frequency: 50 Hz
Periyodları / Cycles: 5
Voltaj Tepe / Voltage Peak: 325 V (230V RMS)
Akım Tepe / Current Peak: 14.1 A (10A RMS)
Faz Farkı / Phase Shift: 30°
```

### Cihaz Örneği / Device Example
```
Örnekleme Hızı: 10 kHz
Şebeke Frekansı: 50 Hz
Çalışma Süresi / Run Time: 2 saniye
Fast Task Hızı: 50 Hz
Slow Task Aralığı: Her 5. fast task
```

---

## 💡 Güç Hesaplama Formülleri / Power Calculation Formulas

### Temel Denklemler / Basic Equations

```
RMS Voltaj = Peak Voltaj / √2
RMS Akım = Peak Akım / √2

Aktif Güç (P) = V_RMS × I_RMS × cos(φ)   [Watt]
Reaktif Güç (Q) = V_RMS × I_RMS × sin(φ)  [VAR]
Görünür Güç (S) = V_RMS × I_RMS            [VA]
Güç Faktörü (PF) = P / S = cos(φ)          [0-1]

3-Fazlı Toplam:
P_total = P_A + P_B + P_C
Q_total = Q_A + Q_B + Q_C
S_total = √(P_total² + Q_total²)
```

### Örnek Değerler / Example Values

```
50 Hz, 230V RMS, 10A RMS, 30° faz farkı:

V_peak = 230 × √2 ≈ 325 V
I_peak = 10 × √2 ≈ 14.1 A

P = 230 × 10 × cos(30°) ≈ 1991 W (faz başına)
Q = 230 × 10 × sin(30°) ≈ 1150 VAR
S = √(1991² + 1150²) ≈ 2300 VA
PF = cos(30°) ≈ 0.866

3-Fazlı Toplam:
P_total ≈ 5973 W
Q_total ≈ 3450 VAR
S_total ≈ 6900 VA
PF_total ≈ 0.866
```

---

## 📋 API Özeti / API Summary

### Başlıkça / By Header Section

#### ADC Simulator
```c
ADCSimulator_t* ADCSimulator_Create(config, cycles);
void ADCSimulator_GenerateValues(sim);
void ADCSimulator_Destroy(sim);
```

#### Fast Task
```c
FastTask_t* FastTask_Create();
void FastTask_ProcessCycle(task, config);
PowerResults_t* FastTask_GetResults(task);
void FastTask_Destroy(task);
```

#### Slow Task
```c
SlowTask_t* SlowTask_Create(filename);
void SlowTask_LogMeasurement(task, results);
float SlowTask_GetAveragePower(task);
void SlowTask_Destroy(task);
```

#### Task Scheduler
```c
TaskScheduler_t* TaskScheduler_Create(log_file, interval);
void TaskScheduler_ExecuteFastTask(sched, config);
void TaskScheduler_ExecuteSlowTask(sched);
void TaskScheduler_PrintStatus(sched);
```

---

## 🎓 Eğitim Kaynakları / Learning Resources

### Seviye 1: Temel / Beginner
1. [README.md](README.md) - Kütüphane dokümantasyonu
2. Örneği çalıştır: `make run-basic`
3. Çıktı dosyasını incele

### Seviye 2: Orta / Intermediate
1. [example_basic.c](example_basic.c) - Kodu oku
2. Parametreleri değiştir ve yeniden derle
3. Farklı faz farkları dene

### Seviye 3: İleri / Advanced
1. [DEVICE_INTEGRATION.md](DEVICE_INTEGRATION.md) - Gerçek cihaz entegrasyonu
2. STM32/Arduino örneklerini uyarlayın
3. Multi-threading ekleyin

---

## 🐛 Yaygın Sorunlar / Common Issues

### Sorun 1: "fatal error: power_measurement.h: No such file"
**Çözüm:** Kütüphane dizininde olduğunuzdan emin olun
```bash
cd c-library
gcc -I. -o myprogram myprogram.c power_measurement.c -lm
```

### Sorun 2: "undefined reference to `sqrt'"
**Çözüm:** -lm flag'ini ekleyin
```bash
gcc ... -lm
```

### Sorun 3: Hesaplamalar çok düşük
**Çözüm:** ADC conversiyon formülünü kontrol edin

### Sorun 4: Slow task hiç çalışmıyor
**Çözüm:** Fast task sayısı slow_task_interval'den büyük olmalı

---

## 🚀 Sonraki Adımlar / Next Steps

1. ✅ **Temel örnekleri çalıştır** - Done with `make run`
2. ⭕ **Kendi ADC verilerinizi entegre edin** - See DEVICE_INTEGRATION.md
3. ⭕ **Network iletişimi ekleyin** - UDP/TCP desteği
4. ⭕ **Alarm sistemleri** - PF < 0.95 uyarıları
5. ⭕ **Harmonik analizi** - Gelecek sürüm
6. ⭕ **Web dashboard** - Remote monitoring

---

## 📞 Destek / Support

- **Hata Buldum:** Issue açın
- **Soru Sorum Var:** Discussion aç
- **Katkı Yapmak İstiyorum:** Pull Request gönder

---

## 📄 Lisans / License

MIT License - Özgürce kullanabilirsiniz

---

**Hazırlayan / Prepared:** Power Measurement Library Team  
**Son Güncelleme / Last Update:** June 2026  
**Sürüm / Version:** 1.0.0
