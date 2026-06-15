/*
 * example_device.c
 * 
 * Gerçek cihaz integrasyonu örneği - Real device integration example
 * Fast task: Gerçek zamanlı güç hesaplaması
 * Slow task: Veri kaydı ve analiz
 */

#include "power_measurement.h"
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <unistd.h>
#include <time.h>

/* ADC'den veri okuma simülasyonu */
void read_adc_samples(float voltage[NUM_PHASES], float current[NUM_PHASES],
                      ADCSimulator_t* sim, uint32_t sample_idx) {
    for (int i = 0; i < NUM_PHASES; i++) {
        voltage[i] = sim->voltage_waveform[i][sample_idx % sim->total_samples];
        current[i] = sim->current_waveform[i][sample_idx % sim->total_samples];
    }
}

int main(int argc, char* argv[]) {
    printf("╔════════════════════════════════════════════════════════╗\n");
    printf("║  3-Fazlı Sistem - Cihaz Entegrasyonu                  ║\n");
    printf("║  3-Phase System - Device Integration                 ║\n");
    printf("║                                                        ║\n");
    printf("║  Fast Task: Gerçek zamanlı işlemler                    ║\n");
    printf("║  Slow Task: Veri kaydı ve analiz                       ║\n");
    printf("╚════════════════════════════════════════════════════════╝\n\n");
    
    /* ADC Simülatör konfigürasyonu */
    ADCSimulator_Config_t adc_config = {
        .sampling_rate = 10000,     /* 10 kHz */
        .frequency = 50,            /* 50 Hz */
        .voltage_peak = 325.0f,     /* 230V RMS * √2 */
        .current_peak = 14.1f,      /* 10A RMS * √2 */
        .phase_shift = 0.349066f    /* 20° in radians - Farklı senaryo */
    };
    
    printf("⚙️ KONFIGÜRASYON / CONFIGURATION:\n");
    printf("├─ Örnekleme Hızı: %u Hz\n", adc_config.sampling_rate);
    printf("├─ Şebeke Frekansı: %.0f Hz\n", adc_config.frequency);
    printf("├─ Voltaj Tepe: %.1f V\n", adc_config.voltage_peak);
    printf("├─ Akım Tepe: %.1f A\n", adc_config.current_peak);
    printf("└─ Faz Farkı: %.1f°\n\n", adc_config.phase_shift * 180.0f / 3.14159265359f);
    
    /* Simülasyon parametreleri */
    uint32_t run_time_seconds = 2;
    uint32_t fast_task_frequency = 50;  /* 50 Hz fast task */
    uint32_t slow_task_interval = 5;    /* Her 5 fast task'tan sonra */
    uint32_t samples_per_cycle = adc_config.sampling_rate / (uint32_t)adc_config.frequency;
    
    printf("📊 SIMÜLASYON PARAMETRELERI / SIMULATION PARAMETERS:\n");
    printf("├─ Çalışma Süresi: %u saniye\n", run_time_seconds);
    printf("├─ Fast Task Frekansı: %u Hz\n", fast_task_frequency);
    printf("├─ Slow Task Aralığı: %u\n", slow_task_interval);
    printf("└─ Periyod başına örnek: %u\n\n", samples_per_cycle);
    
    /* ADC Simülatörü oluştur (devam eden veri) */
    uint32_t total_cycles = run_time_seconds * (uint32_t)adc_config.frequency;
    ADCSimulator_t* simulator = ADCSimulator_Create(&adc_config, total_cycles);
    if (!simulator) {
        printf("❌ Simülatör oluşturulamadı!\n");
        return 1;
    }
    printf("✓ Simülatör oluşturuldu (%u periyod)\n", total_cycles);
    
    /* ADC değerleri üret */
    ADCSimulator_GenerateValues(simulator);
    printf("✓ ADC değerleri üretildi (%u örnek)\n\n", simulator->total_samples);
    
    /* Task Scheduler oluştur */
    TaskScheduler_t* scheduler = TaskScheduler_Create("power_device.log", slow_task_interval);
    if (!scheduler) {
        printf("❌ Task Scheduler oluşturulamadı!\n");
        ADCSimulator_Destroy(simulator);
        return 1;
    }
    printf("✓ Task Scheduler oluşturuldu\n");
    printf("✓ Log dosyası: %s\n\n", scheduler->slow_task->filename);
    
    /* Simülasyonu çalıştır */
    printf("🔄 CIHAZ EMÜLASİYONU BAŞLANIDI / DEVICE EMULATION STARTED\n");
    printf("════════════════════════════════════════════════════\n");
    scheduler->state = TASK_STATE_RUNNING;
    
    time_t start_time = time(NULL);
    uint32_t sample_count = 0;
    uint32_t fast_task_count = 0;
    uint32_t slow_task_count = 0;
    
    /* Gerçek zamanlı işleme simülasyonu */
    while (difftime(time(NULL), start_time) < run_time_seconds) {
        float voltage[NUM_PHASES];
        float current[NUM_PHASES];
        
        /* ADC'den örnek oku (simüle) */
        read_adc_samples(voltage, current, simulator, sample_count);
        sample_count++;
        
        /* Fast Task: Anlık güç hesaplama (Yüksek öncelik) */
        if (fast_task_count == 0 || (fast_task_count % (samples_per_cycle / (adc_config.sampling_rate / fast_task_frequency))) == 0) {
            TaskScheduler_ProcessADCSample(scheduler, voltage, current);
            TaskScheduler_ExecuteFastTask(scheduler, &adc_config);
            fast_task_count++;
            
            printf("\r⚡ Fast Task: %3u | Slow Task: %3u | Örnek: %5u",
                   fast_task_count, slow_task_count, sample_count);
            fflush(stdout);
            
            /* Slow Task otomatik olarak fast_task_interval'de çalışır */
            if ((fast_task_count % slow_task_interval) == 0) {
                slow_task_count++;
            }
        }
        
        /* CPU load simülasyonu */
        usleep(1);
    }
    
    printf("\n\n✓ Simülasyon tamamlandı\n");
    printf("════════════════════════════════════════════════════\n\n");
    
    /* Son sonuçları göster */
    printf("📊 SON ÖLÇÜM DEĞERLERİ / FINAL MEASUREMENTS:\n\n");
    
    PowerResults_t last_results = scheduler->fast_task->results;
    
    printf("🔌 GERILIM VE AKIM / VOLTAGE & CURRENT:\n");
    printf("├─ V_A: %.2f V (RMS)\n", last_results.V_rms[PHASE_A]);
    printf("├─ V_B: %.2f V (RMS)\n", last_results.V_rms[PHASE_B]);
    printf("├─ V_C: %.2f V (RMS)\n", last_results.V_rms[PHASE_C]);
    printf("├─ I_A: %.2f A (RMS)\n", last_results.I_rms[PHASE_A]);
    printf("├─ I_B: %.2f A (RMS)\n", last_results.I_rms[PHASE_B]);
    printf("└─ I_C: %.2f A (RMS)\n", last_results.I_rms[PHASE_C]);
    
    printf("\n⚡ GÜÇ DEĞERLERİ / POWER VALUES:\n");
    printf("├─ Aktif Güç (P): %.2f W\n", last_results.P_total);
    printf("├─ Reaktif Güç (Q): %.2f VAR\n", last_results.Q_total);
    printf("├─ Görünür Güç (S): %.2f VA\n", last_results.S_total);
    printf("└─ Güç Faktörü (PF): %.3f\n", last_results.pf_total);
    
    /* Slow Task İstatistikleri */
    printf("\n📈 SLOW TASK İSTATİSTİKLERİ / SLOW TASK STATISTICS:\n");
    printf("├─ Toplam Kayıtlar: %u\n", scheduler->slow_task->record_count);
    printf("├─ Ort. Aktif Güç: %.2f W\n", SlowTask_GetAveragePower(scheduler->slow_task));
    printf("├─ Tepe Aktif Güç: %.2f W\n", SlowTask_GetPeakPower(scheduler->slow_task));
    printf("└─ Min Aktif Güç: %.2f W\n", 0.0f); /* Basit demo için */
    
    /* Fast Task İstatistikleri */
    printf("\n🔧 FAST TASK İSTATİSTİKLERİ / FAST TASK STATISTICS:\n");
    printf("├─ Toplam İşlenmiş Örnekler: %u\n", sample_count);
    printf("├─ Fast Task Çalışma Sayısı: %u\n", fast_task_count);
    printf("├─ Örnek Hızı: %.1f Hz\n", (float)sample_count / run_time_seconds);
    printf("└─ Fast Task Hızı: %.1f Hz\n", (float)fast_task_count / run_time_seconds);
    
    /* Sistem İstatistikleri */
    printf("\n📊 SİSTEM İSTATİSTİKLERİ / SYSTEM STATISTICS:\n");
    printf("├─ Task Scheduler Durumu: %s\n", (scheduler->state == TASK_STATE_RUNNING) ? "RUNNING" : "STOPPED");
    printf("├─ Slow Task Aralığı: %u\n", scheduler->slow_task_interval);
    printf("└─ Toplam Slow Task Çalışması: %u\n", slow_task_count);
    
    printf("\n💾 LOG DOSYASI: %s\n", scheduler->slow_task->filename);
    printf("ℹ️  Log dosyasında tüm ölçümler kaydedilmiştir.\n\n");
    
    /* Bellek temizle */
    TaskScheduler_Destroy(scheduler);
    ADCSimulator_Destroy(simulator);
    
    printf("✓ Program başarıyla tamamlandı!\n");
    return 0;
}
