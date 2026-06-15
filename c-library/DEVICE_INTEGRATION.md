# Cihaz Entegrasyonu Rehberi / Device Integration Guide

## 📋 İçerik / Contents

1. [Hızlı Başlangıç / Quick Start](#hızlı-başlangıç--quick-start)
2. [Gerçek Cihaz Bağlantısı / Real Device Connection](#gerçek-cihaz-bağlantısı--real-device-connection)
3. [ADC Okuma Uygulaması / ADC Reading Implementation](#adc-okuma-uygulaması--adc-reading-implementation)
4. [Multi-Tasking Mimarisi / Multi-Tasking Architecture](#multi-tasking-mimarisi--multi-tasking-architecture)
5. [Örnek Uygulamalar / Example Applications](#örnek-uygulamalar--example-applications)

---

## 🚀 Hızlı Başlangıç / Quick Start

### Build ile Başlama / Build with Make

```bash
cd c-library
make all
make run-basic
```

### CMake ile Başlama / Build with CMake

```bash
cd c-library
mkdir build
cd build
cmake ..
make
make run_basic
```

---

## 🔌 Gerçek Cihaz Bağlantısı / Real Device Connection

### Tipik Donanım Kurulumu / Typical Hardware Setup

```
┌─────────────────────────────────────────────────────────┐
│                    3-Phase System                       │
│            (Main Power Distribution)                    │
│                  ↓↓↓                                     │
│              Rising/Falling Edge                        │
│           Voltage/Current Sensors                       │
│                  ↓↓↓                                     │
│           Signal Conditioning                           │
│        (Filter, Amplify, Bridge)                        │
│                  ↓↓↓                                     │
│         ADC Converter Inputs                            │
│      (6 channels: 3V + 3I)                              │
│                  ↓↓↓                                     │
│         Microcontroller/ARM                             │
│           STM32 / Arduino / etc.                        │
│                  ↓↓↓                                     │
│         Our Power Measurement                           │
│           C Library                                     │
│                  ↓↓↓                                     │
│         Fast Task (Real-Time)                           │
│         Slow Task (Logging)                             │
└─────────────────────────────────────────────────────────┘
```

### ADC Örneğine Veri Sağlama / Providing Data to ADC Sample

```c
#include "power_measurement.h"

/* Cihazdan ADC değerleri oku */
void read_raw_adc_values(uint16_t* adc_raw_values) {
    /* 6 kanal oku: V_A, V_B, V_C, I_A, I_B, I_C
       ADC sonuçları genellikle 0-4095 (12-bit) veya 0-65535 (16-bit)
    */
    adc_raw_values[0] = read_adc_channel(0);    // V_A
    adc_raw_values[1] = read_adc_channel(1);    // V_B
    adc_raw_values[2] = read_adc_channel(2);    // V_C
    adc_raw_values[3] = read_adc_channel(3);    // I_A
    adc_raw_values[4] = read_adc_channel(4);    // I_B
    adc_raw_values[5] = read_adc_channel(5);    // I_C
}

/* ADC değerlerini voltaj/akıma dönüştür */
float convert_adc_to_voltage(uint16_t adc_value, float reference_voltage, 
                             uint16_t adc_max) {
    return (adc_value * reference_voltage) / adc_max;
}

int main() {
    ADCSimulator_Config_t config = {
        .sampling_rate = 10000,
        .frequency = 50,
        .voltage_peak = 325.0f,
        .current_peak = 14.1f,
        .phase_shift = 0.523599f
    };
    
    TaskScheduler_t* scheduler = TaskScheduler_Create("device.log", 10);
    
    /* Ana döngü */
    while (1) {
        uint16_t adc_values[6];
        read_raw_adc_values(adc_values);
        
        /* ADC değerlerini voltaj/akıma dönüştür */
        float voltage[3], current[3];
        for (int i = 0; i < 3; i++) {
            voltage[i] = convert_adc_to_voltage(adc_values[i], 3.3f, 4096);
            current[i] = convert_adc_to_voltage(adc_values[i+3], 3.3f, 4096);
        }
        
        /* Task Scheduler'a gönder */
        TaskScheduler_ProcessADCSample(scheduler, voltage, current);
        TaskScheduler_ExecuteFastTask(scheduler, &config);
    }
}
```

---

## 🔄 ADC Okuma Uygulaması / ADC Reading Implementation

### STM32 Örneği / STM32 Example

```c
/* STM32 HAL ile ADC Setup */
#include "stm32f4xx_hal.h"
#include "power_measurement.h"

#define NUM_ADC_CHANNELS 6
ADC_HandleTypeDef hadc1;
uint16_t adc_dma_buffer[NUM_ADC_CHANNELS];

void init_adc_dma() {
    /* ADC konfigürasyonu */
    hadc1.Instance = ADC1;
    hadc1.Init.ScanConvMode = ADC_SCAN_ENABLE;
    hadc1.Init.ContinuousConvMode = ENABLE;
    
    /* DMA konfigürasyonu */
    HAL_ADC_Start_DMA(&hadc1, (uint32_t*)adc_dma_buffer, NUM_ADC_CHANNELS);
}

void process_power_measurements() {
    float voltage[3], current[3];
    
    /* ADC değerlerini voltaj/akıma dönüştür */
    for (int i = 0; i < 3; i++) {
        voltage[i] = (adc_dma_buffer[i] * 3.3f) / 4095.0f;
        current[i] = (adc_dma_buffer[i+3] * 3.3f) / 4095.0f;
    }
    
    /* Kütüphaneyi çağır */
    TaskScheduler_ProcessADCSample(scheduler, voltage, current);
    TaskScheduler_ExecuteFastTask(scheduler, &config);
}

/* Timer aralığında çağrılacak */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM2) {
        process_power_measurements();
    }
}
```

### Arduino Örneği / Arduino Example

```cpp
#include "power_measurement.h"

#define V_PIN_A A0
#define V_PIN_B A1
#define V_PIN_C A2
#define I_PIN_A A3
#define I_PIN_B A4
#define I_PIN_C A5

TaskScheduler_t* scheduler;

void setup() {
    Serial.begin(115200);
    
    ADCSimulator_Config_t config = {
        .sampling_rate = 1000,  // Arduino: 1 kHz
        .frequency = 50,
        .voltage_peak = 325.0f,
        .current_peak = 14.1f,
        .phase_shift = 0.523599f
    };
    
    scheduler = TaskScheduler_Create("power.log", 10);
    
    /* Timer başlat (1000 Hz) */
    Timer1.initialize(1000);  // 1 ms
    Timer1.attachInterrupt(isr_power_calculation);
}

void isr_power_calculation() {
    float voltage[3], current[3];
    
    /* Analog değerleri oku (0-1023) */
    voltage[0] = (analogRead(V_PIN_A) * 3.3f) / 1023.0f;
    voltage[1] = (analogRead(V_PIN_B) * 3.3f) / 1023.0f;
    voltage[2] = (analogRead(V_PIN_C) * 3.3f) / 1023.0f;
    
    current[0] = (analogRead(I_PIN_A) * 3.3f) / 1023.0f;
    current[1] = (analogRead(I_PIN_B) * 3.3f) / 1023.0f;
    current[2] = (analogRead(I_PIN_C) * 3.3f) / 1023.0f;
    
    /* Kütüphaneyi çağır */
    TaskScheduler_ProcessADCSample(scheduler, voltage, current);
    TaskScheduler_ExecuteFastTask(scheduler, &default_config);
}

void loop() {
    /* Ana döngü (slow task kaydı vs) */
    if (Serial.available()) {
        char cmd = Serial.read();
        if (cmd == 'S') {
            /* Durum göster */
            TaskScheduler_PrintStatus(scheduler);
        }
    }
    
    delay(100);
}
```

### Raspberry Pi Örneği / Raspberry Pi Example

```c
#include <wiringPi.h>
#include <softTone.h>
#include "power_measurement.h"

int main() {
    wiringPiSetup();
    
    ADCSimulator_Config_t config = {
        .sampling_rate = 5000,  // RPI: 5 kHz (SPI limit)
        .frequency = 50,
        .voltage_peak = 325.0f,
        .current_peak = 14.1f,
        .phase_shift = 0.523599f
    };
    
    TaskScheduler_t* scheduler = TaskScheduler_Create("power_rpi.log", 5);
    
    while (1) {
        float voltage[3], current[3];
        
        /* I2C/SPI ADC'den oku */
        read_mcp3008_channels(voltage, current);  // 8-channel ADC via SPI
        
        /* İşle */
        TaskScheduler_ProcessADCSample(scheduler, voltage, current);
        TaskScheduler_ExecuteFastTask(scheduler, &config);
        
        usleep(200);  // ~5kHz
    }
}
```

---

## 🏗️ Multi-Tasking Mimarisi / Multi-Tasking Architecture

### Görev Akışı / Task Flow Diagram

```
ADC Örnekleri / ADC Samples
         ↓
    Fast Task (∆t = 20ms)
    ├─ RMS Hesapla / Calculate RMS
    ├─ Güç Parametreleri / Power Parameters
    ├─ Güç Faktörü / Power Factor
    └─ Sonuçları Bellekte Sakla / Store Results
         ↓
    Slow Task Aralığı mı? / Slow Task Interval?
    ├─ EVET / YES (her N. fast task'tan sonra)
    │  └─ Slow Task (∆t = 200ms)
    │     ├─ Geçmiş Veri / Historical Data
    │     ├─ İstatistik / Statistics
    │     ├─ Dosyaya Yaz / Write to File
    │     └─ Serial/Network Gönder / Send via Serial/Network
    │
    └─ HAYIR / NO
       └─ Sonraki Örnek / Next Sample
```

### Zamanlama / Timing

```
Fast Task Frekansı: 50 Hz (20 ms aralık)
Slow Task Aralığı: 10 (her 200 ms)

Time:  0ms    20ms   40ms   60ms   80ms   100ms  120ms  140ms  160ms  180ms  200ms
Fast:  ✓      ✓      ✓      ✓      ✓      ✓      ✓      ✓      ✓      ✓      ✓
Slow:                                                                           ✓
       [-------------- 200 ms slow task interval ---------------]
```

### Çok Çekirdekli Desteği / Multi-Core Support

```c
/* pthread ile çok çekirdekli */
#include <pthread.h>

pthread_t fast_task_thread;
pthread_t slow_task_thread;

void* fast_task_worker(void* arg) {
    while (running) {
        TaskScheduler_ExecuteFastTask(scheduler, &config);
        usleep(20000);  // 50 Hz
    }
    return NULL;
}

void* slow_task_worker(void* arg) {
    while (running) {
        TaskScheduler_ExecuteSlowTask(scheduler);
        usleep(200000);  // 5 Hz
    }
    return NULL;
}

int main() {
    pthread_create(&fast_task_thread, NULL, fast_task_worker, NULL);
    pthread_create(&slow_task_thread, NULL, slow_task_worker, NULL);
    
    /* Kullanıcı arayüzü / UI */
    while (running) {
        TaskScheduler_PrintStatus(scheduler);
        sleep(1);
    }
}
```

---

## 📋 Örnek Uygulamalar / Example Applications

### Enerji Monitörü / Energy Monitor

```c
void energy_monitor_application() {
    TaskScheduler_t* scheduler = TaskScheduler_Create("energy_monitor.log", 10);
    
    float last_power = 0.0f;
    uint64_t energy_cumulative = 0;  /* J (Joule) */
    
    while (1) {
        /* ADC oku */
        read_adc_samples();
        
        /* Fast Task */
        TaskScheduler_ExecuteFastTask(scheduler, &config);
        
        PowerResults_t* results = FastTask_GetResults(scheduler->fast_task);
        if (results) {
            /* Enerji hesapla (P * dt) */
            energy_cumulative += results->P_total * 20;  /* 20ms */
            
            /* LCD'ye göster */
            if (changed_significantly(results->P_total, last_power)) {
                printf("Power: %.1f W | Energy: %.1f kWh\n",
                       results->P_total, energy_cumulative / 3600000.0f);
                last_power = results->P_total;
            }
        }
    }
}
```

### Güç Faktörü Tarama / Power Factor Scanner

```c
void power_factor_monitor() {
    TaskScheduler_t* scheduler = TaskScheduler_Create("pf_monitor.log", 5);
    
    float pf_history[100];
    int history_idx = 0;
    
    while (1) {
        read_adc_samples();
        TaskScheduler_ExecuteFastTask(scheduler, &config);
        
        PowerResults_t* results = FastTask_GetResults(scheduler->fast_task);
        if (results) {
            pf_history[history_idx++] = results->pf_total;
            if (history_idx >= 100) {
                history_idx = 0;
                
                /* Analiz */
                float avg_pf = 0;
                for (int i = 0; i < 100; i++) avg_pf += pf_history[i];
                avg_pf /= 100.0f;
                
                /* Düzeltici uyar */
                if (avg_pf < 0.95) {
                    alert_power_factor_correction(avg_pf);
                }
            }
        }
    }
}
```

### Ağ İletişimi / Network Communication

```c
void setup_network_monitoring() {
    TaskScheduler_t* scheduler = TaskScheduler_Create("network.log", 20);
    
    int udp_socket = socket(AF_INET, SOCK_DGRAM, 0);
    struct sockaddr_in server_addr;
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(5000);
    
    while (1) {
        read_adc_samples();
        TaskScheduler_ExecuteFastTask(scheduler, &config);
        
        if (scheduler->slow_task->record_count % 10 == 0) {
            /* UDP ile sunucuya gönder */
            char json_data[256];
            PowerResults_t* results = &scheduler->fast_task->results;
            
            sprintf(json_data, 
                "{\"P\":%.1f,\"Q\":%.1f,\"S\":%.1f,\"pf\":%.3f}",
                results->P_total, results->Q_total, 
                results->S_total, results->pf_total);
            
            sendto(udp_socket, json_data, strlen(json_data), 0,
                   (struct sockaddr*)&server_addr, sizeof(server_addr));
        }
    }
}
```

---

## 📊 Performans Metrikleri / Performance Metrics

| Metrik | Değer |
|--------|-------|
| Fast Task Response Time | < 5 ms |
| Güç Hesapla Zamanı | ~2 ms |
| Hafıza Kullanımı | ~50 KB |
| Max Sampling Rate | 50 kHz |
| Accuracy (Power) | ±1% |
| Accuracy (PF) | ±0.01 |

---

## 🔧 Sorun Giderme / Troubleshooting

### Sorunu: ADC Değerleri 0 oluyor
**Çözüm:** ADC referans voltajını ve dönüşüm formülünü kontrol edin

### Sorunu: RMS değerleri çok düşük
**Çözüm:** Signal conditioning ve amplifikasyon kontrolü yapın

### Sorunu: Güç Faktörü 1.0 sabit
**Çözüm:** Akım sensörünün faz farkını kontrol edin

### Sorunu: Memory leak
**Çözüm:** Valgrind ile kontrol edin:
```bash
valgrind --leak-check=full ./bin/example_device
```

---

Son güncelleme: Haziran 2026
Last updated: June 2026
