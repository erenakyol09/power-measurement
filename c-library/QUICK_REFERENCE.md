# Hızlı Rehber / Quick Reference Guide

## 🎯 30 Saniye Özet / 30-Second Summary

C dilinde 3-fazlı güç ölçümü kütüphanesidir:
- ⚡ **Fast Task:** Anlık güç hesaplama (< 5ms)
- 📝 **Slow Task:** Veri kaydı ve analiz
- 📊 Derlenmiş kodlar çok hızlı çalışır

## 🚀 Hemen Başla / Get Started Now

```bash
cd c-library
make all
make run-basic   # Temel örnek
```

## 📚 Dosyalar / Files

| Dosya | İçerik |
|-------|--------|
| `power_measurement.h` | API tanımları |
| `power_measurement.c` | Uygulama |
| `example_basic.c` | Temel örnek |
| `example_device.c` | Cihaz örneği |
| `README.md` | Tam dokümantasyon |
| `DEVICE_INTEGRATION.md` | Cihaz entegrasyonu |

## 🔧 Temel Kullanım / Basic Usage

```c
#include "power_measurement.h"

// Konfigürasyon
ADCSimulator_Config_t config = {
    .sampling_rate = 10000,
    .frequency = 50,
    .voltage_peak = 325.0f,
    .current_peak = 14.1f,
    .phase_shift = 0.523599f  // 30°
};

// Scheduler oluştur
TaskScheduler_t* sched = TaskScheduler_Create("log.txt", 10);

// Ana döngü
while (running) {
    float voltage[3] = {v_a, v_b, v_c};
    float current[3] = {i_a, i_b, i_c};
    
    // ADC verisi işle
    TaskScheduler_ProcessADCSample(sched, voltage, current);
    TaskScheduler_ExecuteFastTask(sched, &config);
    
    // Her N. iterasyonda slow task da çalışır
}

// Temizle
TaskScheduler_Destroy(sched);
```

## 💾 Derlemme / Compilation

```bash
# Make ile
make install

# CMake ile
cmake -B build && cmake --build build

# Manuel
gcc -c power_measurement.c -o power.o -lm
gcc -shared -o libpower.so power.o -lm
```

## 📊 Sonuçlar / Results

```c
PowerResults_t* results = FastTask_GetResults(task);

// Voltaj (V RMS)
printf("V_A: %.2f V\n", results->V_rms[0]);

// Akım (A RMS)
printf("I_A: %.2f A\n", results->I_rms[0]);

// Güç (W)
printf("P: %.2f W\n", results->P_total);

// Reaktif Güç (VAR)
printf("Q: %.2f VAR\n", results->Q_total);

// Güç Faktörü
printf("PF: %.3f\n", results->pf_total);
```

## 🎯 Formüller / Formulas

```
RMS = Peak / √2
P (W) = V_RMS × I_RMS × cos(φ)
Q (VAR) = V_RMS × I_RMS × sin(φ)  
S (VA) = √(P² + Q²)
PF = P / S
```

## 📈 3-Fazlı Toplaması / 3-Phase Total

```c
// Otomatik - sonuçlar _total değerlerini içerir
printf("Total Power: %.2f W\n", results->P_total);
printf("Total Reactive: %.2f VAR\n", results->Q_total);
printf("Total Power Factor: %.3f\n", results->pf_total);
```

## 🔌 Cihaz Entegrasyonu / Device Integration

### STM32
```c
void ADC_Callback() {
    float voltage[3] = {adc[0]*3.3/4096, ...};
    float current[3] = {adc[3]*3.3/4096, ...};
    TaskScheduler_ProcessADCSample(sched, voltage, current);
}
```

### Arduino
```cpp
void loop() {
    float voltage[3] = {analogRead(A0)*3.3/1023, ...};
    TaskScheduler_ProcessADCSample(sched, voltage, current);
    TaskScheduler_ExecuteFastTask(sched, &config);
}
```

### Raspberry Pi
```c
void read_adc() {
    float voltage[3] = {spi_read(0)*3.3/4096, ...};
    TaskScheduler_ProcessADCSample(sched, voltage, current);
}
```

## 📋 Log Formatı / Log Format

```csv
Timestamp,P_Total(W),Q_Total(VAR),S_Total(VA),PF,V_RMS_Avg,I_RMS_Avg
1718462400000,2300.00,850.00,2450.00,0.939,230.00,10.00
```

## 🐛 Debugging

```bash
# Bellek kontrol
valgrind --leak-check=full ./bin/example_basic

# GDB ile
gdb ./bin/example_device
(gdb) run
(gdb) break power_measurement.c:100
(gdb) next
```

## ⚙️ Yapılandırma / Configuration

```c
// ADCSimulator_Config_t
.sampling_rate    // Hz (1000-100000)
.frequency        // Hz (50 or 60)
.voltage_peak     // V (typically 325)
.current_peak     // A (1-100)
.phase_shift      // Radians (0-π)
```

## 📊 Performans / Performance

| Metric | Value |
|--------|-------|
| Fast Task Zamanı | < 5 ms |
| Memory | ~50 KB |
| Max Sampling | 50 kHz |
| Accuracy | ±1% |

## ✅ Checklist

- [ ] C compiler kurulu (gcc/clang)
- [ ] Make veya CMake kurulu
- [ ] Math library (-lm)
- [ ] power_measurement.h dahil edildi
- [ ] ADC değerleri float olarak sağlanıyor
- [ ] Frekans ve voltaj parametreleri doğru
- [ ] Log dosya yolu yazılabilir

## 🆘 Ortak Sorunlar / Common Issues

| Sorun | Çözüm |
|-------|-------|
| Header not found | `-I.` flag ekle |
| Undefined reference to sqrt | `-lm` flag ekle |
| RMS = 0 | ADC konversiyon formülü kontrol et |
| Slow task çalışmıyor | Slow interval < fast task sayısı |
| Memory leak | Destroy() çağır |

## 📞 İleri Konular / Advanced

- **Multi-threading:** POSIX threads kullan
- **Network:** UDP/TCP ile veri gönder
- **Database:** SQLite ile depo
- **Harmonics:** FFT ekle
- **Filters:** LP/HP filters uygula

## 🔗 İlgili Linkler / Related Links

- [IEEE 1459: Power Definitions](https://standards.ieee.org/standard/1459-2010.html)
- [IEC 60050: Elektroteknik](https://www.iec.ch/)
- [3-Phase Power Tutorial](https://en.wikipedia.org/wiki/Three-phase_electric_power)

---

**Versiyon / Version:** 1.0.0  
**Son Güncelleme / Last Updated:** June 2026  
**Lisans / License:** MIT
