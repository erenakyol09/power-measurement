# 3-Fazlı Sistem Güç Ölçümü Kütüphanesi (C)
# 3-Phase Power Measurement Library (C)

C dilinde yazılmış, 3-fazlı elektrik sistemlerinde gerçek zamanlı güç ölçümü ve analizi için kütüphane.

A C library for real-time power measurement and analysis in three-phase electrical systems.

---

## 🎯 Özellikler / Features

✅ **Gerçek Zamanlı Güç Hesaplamaları (Fast Task)**
- RMS değeri hesaplama
- Aktif Güç (P) - Watt
- Reaktif Güç (Q) - VAR
- Görünür Güç (S) - VA
- Güç Faktörü (PF)
- ⏱️ Düşük gecikme (low latency)

✅ **Veri Kaydı ve Analiz (Slow Task)**
- Otomatik ölçüm kaydı
- CSV formatında log dosyası
- Geçmiş veri depolaması (1000 kayıt)
- İstatistiksel analiz

✅ **Multitasking Desteği**
- Fast Task: Yüksek öncelik, gerçek zamanlı
- Slow Task: Düşük öncelik, arka planda
- Task Scheduler: Görevleri yönetme

✅ **ADC Simülatörü**
- 3-fazlı sinyal üretimi
- Ayarlanabilir parametreler
- 120° faz ayrılması

---

## 📁 Dosya Yapısı / File Structure

```
c-library/
├── power_measurement.h          # Ana header dosyası
├── power_measurement.c          # Kütüphane implementasyonu
├── example_basic.c              # Temel örnek program
├── example_device.c             # Cihaz entegrasyon örneği
├── Makefile                     # Build dosyası
└── README.md                    # Bu dosya
```

---

## 🚀 Kurulum / Installation

### Gereksinimler / Requirements
- GCC veya benzer C compiler
- Make
- Standard C library (glibc)
- Math library (libm)

### macOS'te Derleme / Compile on macOS

```bash
# Xcode Command Line Tools kurulu olmalı
xcode-select --install

# Proje dizinine git
cd c-library

# Build et
make all

# Veya yapı dosyalarını gör
make help
```

### Linux'te Derleme / Compile on Linux

```bash
# Sistem paketlerini yükle
sudo apt-get install build-essential  # Debian/Ubuntu
sudo yum install gcc make             # CentOS/RHEL

# Proje dizinine git
cd c-library

# Build et
make all
```

---

## 💻 Kullanım / Usage

### Temel Örnek / Basic Example

Basit bir simülasyon çalıştırmak:

```bash
make run-basic
```

Çıktı:
```
⚙️ KONFIGÜRASYON / CONFIGURATION:
├─ Örnekleme Hızı: 10000 Hz
├─ Şebeke Frekansı: 50 Hz
├─ Voltaj Tepe: 325.0 V
├─ Akım Tepe: 14.1 A
└─ Faz Farkı: 30.0°

✓ Simülatör oluşturuldu
✓ Task Scheduler oluşturuldu
🔄 Simülasyon çalışıyor...
...
```

### Cihaz Entegrasyon Örneği / Device Integration Example

Gerçek zamanlı multi-tasking simülasyonu:

```bash
make run-device
```

Bu örnek:
- Fast Task ile hızlı güç hesaplama işlemi yapıyor
- Slow Task ile eş zamanlı veri kaydı yapıyor
- Tüm ölçümleri `power_device.log` dosyasına kaydediyor

### Kod Yazma / Writing Code

Kütüphaneler statik (`libpower.a`) ve dinamik (`libpower.so`) olarak derlenmiştir.

**C kodunuzda kullanma:**

```c
#include "power_measurement.h"
#include <stdio.h>

int main() {
    // ADC Simülatör konfigürasyonu
    ADCSimulator_Config_t config = {
        .sampling_rate = 10000,
        .frequency = 50,
        .voltage_peak = 325.0f,
        .current_peak = 14.1f,
        .phase_shift = 0.523599f  // 30 derece
    };
    
    // Task Scheduler oluştur
    TaskScheduler_t* scheduler = TaskScheduler_Create("mylog.log", 10);
    
    // Fast Task: Güç hesaplama
    float voltage[3] = {230.0f, 230.0f, 230.0f};
    float current[3] = {10.0f, 10.0f, 10.0f};
    
    TaskScheduler_ProcessADCSample(scheduler, voltage, current);
    TaskScheduler_ExecuteFastTask(scheduler, &config);
    
    // Sonuçları al
    PowerResults_t* results = FastTask_GetResults(scheduler->fast_task);
    if (results) {
        printf("Toplam Aktif Güç: %.2f W\n", results->P_total);
        printf("Güç Faktörü: %.3f\n", results->pf_total);
    }
    
    // Temizle
    TaskScheduler_Destroy(scheduler);
    
    return 0;
}
```

**Derleme:**

```bash
gcc -I. -o myprogram myprogram.c power_measurement.c -lm
```

---

## 📊 Ana Veri Yapıları / Main Data Structures

### ADCSimulator_Config_t
```c
typedef struct {
    uint32_t sampling_rate;     // Hz
    float frequency;            // Hz (50 or 60)
    float voltage_peak;         // V
    float current_peak;         // A
    float phase_shift;          // Radians
} ADCSimulator_Config_t;
```

### PowerResults_t
```c
typedef struct {
    float V_rms[3];         // RMS Voltajlar
    float I_rms[3];         // RMS Akımlar
    float P_phase[3];       // Aktif Güç (her faz)
    float P_total;          // Toplam Aktif Güç
    float Q_phase[3];       // Reaktif Güç (her faz)
    float Q_total;          // Toplam Reaktif Güç
    float S_phase[3];       // Görünür Güç (her faz)
    float S_total;          // Toplam Görünür Güç
    float pf_phase[3];      // Güç Faktörü (her faz)
    float pf_total;         // Toplam Güç Faktörü
    uint64_t timestamp_ms;  // Ölçüm zamanı
} PowerResults_t;
```

---

## ⚡ Fast Task vs Slow Task

### Fast Task (Hızlı Görev)
- **Amaç:** Anlık güç hesaplamaları
- **Öncelik:** Yüksek
- **Frekans:** 50+ Hz
- **Gecikme:** Minimum
- **İşlevler:**
  - `FastTask_ProcessCycle()` - Periyod başına hesapla
  - `FastTask_GetResults()` - Son sonuçları al

### Slow Task (Yavaş Görev)
- **Amaç:** Veri kaydı ve analiz
- **Öncelik:** Düşük
- **Frekans:** 1-10 Hz (ayarlanabilir)
- **Işlevler:**
  - `SlowTask_LogMeasurement()` - Ölçümü kaydet
  - `SlowTask_GetAveragePower()` - Ortalama hesapla
  - `SlowTask_GetPeakPower()` - Tepe değeri hesapla

### Task Scheduler
```c
// Scheduler oluştur (slow task her 10 fast task'tan sonra çalışır)
TaskScheduler_t* scheduler = TaskScheduler_Create("log.csv", 10);

// ADC örneğini işle (fast task)
TaskScheduler_ProcessADCSample(scheduler, voltage, current);
TaskScheduler_ExecuteFastTask(scheduler, &config);

// Slow task otomatik olarak aralık sonunda çalışır
// (TaskScheduler_ExecuteSlowTask() otomatik olarak çağrılır)
```

---

## 📈 Log Dosyası Formatı / Log File Format

`power_measurements.log`:
```
Timestamp,P_Total(W),Q_Total(VAR),S_Total(VA),PF,V_RMS_Avg,I_RMS_Avg
1718462400000,2300.00,850.00,2450.00,0.939,230.00,10.00
1718462401000,2305.50,845.50,2455.50,0.940,230.05,10.02
...
```

---

## 🔧 API Referansı / API Reference

### ADC Simülatör

```c
ADCSimulator_t* ADCSimulator_Create(ADCSimulator_Config_t* config, uint32_t cycles);
void ADCSimulator_Destroy(ADCSimulator_t* sim);
void ADCSimulator_GenerateValues(ADCSimulator_t* sim);
float* ADCSimulator_GetSample(ADCSimulator_t* sim, uint32_t sample_idx, bool is_voltage);
```

### Fast Task

```c
FastTask_t* FastTask_Create(void);
void FastTask_Destroy(FastTask_t* task);
void FastTask_SetADCValues(FastTask_t* task, float v_a, float v_b, float v_c,
                           float i_a, float i_b, float i_c);
void FastTask_ProcessCycle(FastTask_t* task, ADCSimulator_Config_t* config);
PowerResults_t* FastTask_GetResults(FastTask_t* task);
```

### Slow Task

```c
SlowTask_t* SlowTask_Create(const char* log_filename);
void SlowTask_Destroy(SlowTask_t* task);
void SlowTask_LogMeasurement(SlowTask_t* task, PowerResults_t* results);
void SlowTask_SaveToFile(SlowTask_t* task);
float SlowTask_GetAveragePower(SlowTask_t* task);
float SlowTask_GetPeakPower(SlowTask_t* task);
```

### Task Scheduler

```c
TaskScheduler_t* TaskScheduler_Create(const char* log_file, uint32_t slow_interval);
void TaskScheduler_Destroy(TaskScheduler_t* sched);
void TaskScheduler_ProcessADCSample(TaskScheduler_t* sched, 
                                   float voltage[3], float current[3]);
void TaskScheduler_ExecuteFastTask(TaskScheduler_t* sched, 
                                   ADCSimulator_Config_t* config);
void TaskScheduler_ExecuteSlowTask(TaskScheduler_t* sched);
void TaskScheduler_PrintStatus(TaskScheduler_t* sched);
```

### Utility Fonksiyonları / Utility Functions

```c
float Calculate_RMS(float* signal, uint32_t samples);
float Calculate_RMS_3Phase(float phase_values[3]);
PowerResults_t Calculate_Power(float voltage[3], float current[3], float phase_shift);
```

---

## 🧪 Test Etme / Testing

```bash
# Tüm hedefleri derleme
make all

# Temel örneği çalıştırma
make run-basic

# Cihaz örneğini çalıştırma
make run-device

# Her ikisini çalıştırma
make run

# Temizleme
make clean
```

---

## 🛠️ Geliştirme / Development

### Destek Ekleme / Adding Support

Yeni cihazın desteğini eklemek için:

1. **Yeni cihaz türü tanımlama:**
```c
typedef struct {
    // Cihaza özgü parametreler
    uint16_t device_id;
    uint32_t baud_rate;
} Device_Config_t;
```

2. **API çağrısı yazma:**
```c
void Device_ReadADC(Device_Config_t* config, float voltage[3], float current[3]) {
    // Cihazdan oku
}
```

3. **Task'ta kullanma:**
```c
Device_Config_t dev_config = {...};
Device_ReadADC(&dev_config, voltage, current);
TaskScheduler_ProcessADCSample(scheduler, voltage, current);
```

---

## 📝 Notlar / Notes

- Float (32-bit) kullanıldığı için hassasiyeti yeterli olmalı
- Thread-safety sağlanmamıştır. Multi-threaded kullanım için senkronizasyon gereklidir.
- Bellek yönetimi manuel yapılmaktadır. Belir leak'lere dikkat edin.

---

## 📄 Lisans / License

MIT License

---

## 📞 Destek / Support

Sorularınız için issues açabilir veya pull request gönderebilirsiniz.

---

## 🎓 Eğitim Kaynakları / Educational Resources

### 3-Fazlı Sistem Temelleri / 3-Phase Basics
- **RMS Voltaj:** V_RMS = V_peak / √2
- **Aktif Güç:** P = V_RMS × I_RMS × cos(φ)
- **Reaktif Güç:** Q = V_RMS × I_RMS × sin(φ)
- **Görünür Güç:** S = √(P² + Q²)
- **Güç Faktörü:** PF = P / S = cos(φ)
- **Faz Ayrılması:** 120° arasında

### Örnekler / Examples

**50 Hz, 230V RMS, 10A RMS, 30° faz farkı:**
- V_peak = 230 × √2 ≈ 325 V
- I_peak = 10 × √2 ≈ 14.1 A
- P = 230 × 10 × cos(30°) ≈ 1991 W
- Q = 230 × 10 × sin(30°) ≈ 1150 VAR
- S = √(1991² + 1150²) ≈ 2300 VA
- PF = 1991 / 2300 ≈ 0.866

---

Son güncelleme: Haziran 2026
Last updated: June 2026
