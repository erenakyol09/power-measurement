/*
 * example_basic.c
 * 
 * Temel örnek program - Basic example program
 * 3-fazlı sistemde güç ölçümünü simüle eder
 * Simulates power measurement in 3-phase system
 */

#include "power_measurement.h"
#include <stdio.h>
#include <stdlib.h>
#include <math.h>

void print_results(PowerResults_t* results) {
    if (!results) return;
    
    printf("\n╔══════════════════════════════════════════════╗\n");
    printf("║        HESAPLAMA SONUÇLARI / Results        ║\n");
    printf("╚══════════════════════════════════════════════╝\n\n");
    
    printf("📊 RMS DEĞERLERİ / RMS VALUES:\n");
    printf("├─ Voltaj A: %.2f V\n", results->V_rms[PHASE_A]);
    printf("├─ Voltaj B: %.2f V\n", results->V_rms[PHASE_B]);
    printf("├─ Voltaj C: %.2f V\n", results->V_rms[PHASE_C]);
    printf("├─ Ort. Voltaj: %.2f V\n", 
           (results->V_rms[0] + results->V_rms[1] + results->V_rms[2]) / 3.0f);
    printf("│\n");
    printf("├─ Akım A: %.2f A\n", results->I_rms[PHASE_A]);
    printf("├─ Akım B: %.2f A\n", results->I_rms[PHASE_B]);
    printf("├─ Akım C: %.2f A\n", results->I_rms[PHASE_C]);
    printf("└─ Ort. Akım: %.2f A\n", 
           (results->I_rms[0] + results->I_rms[1] + results->I_rms[2]) / 3.0f);
    
    printf("\n⚡ AKTİF GÜÇ / ACTIVE POWER (Watts):\n");
    printf("├─ Faz A: %.2f W\n", results->P_phase[PHASE_A]);
    printf("├─ Faz B: %.2f W\n", results->P_phase[PHASE_B]);
    printf("├─ Faz C: %.2f W\n", results->P_phase[PHASE_C]);
    printf("└─ TOPLAM: %.2f W\n", results->P_total);
    
    printf("\n⚡ REAKTİF GÜÇ / REACTIVE POWER (VAR):\n");
    printf("├─ Faz A: %.2f VAR\n", results->Q_phase[PHASE_A]);
    printf("├─ Faz B: %.2f VAR\n", results->Q_phase[PHASE_B]);
    printf("├─ Faz C: %.2f VAR\n", results->Q_phase[PHASE_C]);
    printf("└─ TOPLAM: %.2f VAR\n", results->Q_total);
    
    printf("\n⚡ GÖRÜNÜR GÜÇ / APPARENT POWER (VA):\n");
    printf("├─ Faz A: %.2f VA\n", results->S_phase[PHASE_A]);
    printf("├─ Faz B: %.2f VA\n", results->S_phase[PHASE_B]);
    printf("├─ Faz C: %.2f VA\n", results->S_phase[PHASE_C]);
    printf("└─ TOPLAM: %.2f VA\n", results->S_total);
    
    printf("\n📈 GÜÇ FAKTÖRÜ / POWER FACTOR:\n");
    printf("├─ Faz A: %.3f\n", results->pf_phase[PHASE_A]);
    printf("├─ Faz B: %.3f\n", results->pf_phase[PHASE_B]);
    printf("├─ Faz C: %.3f\n", results->pf_phase[PHASE_C]);
    printf("└─ TOPLAM: %.3f\n", results->pf_total);
    
    printf("\n");
}

int main(int argc, char* argv[]) {
    printf("╔════════════════════════════════════════════════════════╗\n");
    printf("║  3-Fazlı Sistem Güç Ölçümü Kütüphanesi (C)            ║\n");
    printf("║  3-Phase Power Measurement Library (C)                ║\n");
    printf("║                                                        ║\n");
    printf("║  Temel Örnek / Basic Example                           ║\n");
    printf("╚════════════════════════════════════════════════════════╝\n\n");
    
    /* ADC Simülatör konfigürasyonu */
    ADCSimulator_Config_t adc_config = {
        .sampling_rate = 10000,     /* 10 kHz */
        .frequency = 50,            /* 50 Hz */
        .voltage_peak = 325.0f,     /* 230V RMS * √2 */
        .current_peak = 14.1f,      /* 10A RMS * √2 */
        .phase_shift = 0.523599f    /* 30° in radians */
    };
    
    printf("⚙️ KONFIGÜRASYON / CONFIGURATION:\n");
    printf("├─ Örnekleme Hızı: %u Hz\n", adc_config.sampling_rate);
    printf("├─ Şebeke Frekansı: %.0f Hz\n", adc_config.frequency);
    printf("├─ Voltaj Tepe: %.1f V\n", adc_config.voltage_peak);
    printf("├─ Akım Tepe: %.1f A\n", adc_config.current_peak);
    printf("└─ Faz Farkı: %.1f°\n\n", adc_config.phase_shift * 180.0f / 3.14159265359f);
    
    /* ADC Simülatörü oluştur (5 periyod) */
    uint32_t cycles = 5;
    ADCSimulator_t* simulator = ADCSimulator_Create(&adc_config, cycles);
    if (!simulator) {
        printf("❌ Simülatör oluşturulamadı!\n");
        return 1;
    }
    printf("✓ Simülatör oluşturuldu\n");
    
    /* ADC değerleri üret */
    ADCSimulator_GenerateValues(simulator);
    printf("✓ ADC değerleri üretildi (%u örnek)\n\n", simulator->total_samples);
    
    /* Task Scheduler oluştur */
    TaskScheduler_t* scheduler = TaskScheduler_Create("power_basic.log", 10);
    if (!scheduler) {
        printf("❌ Task Scheduler oluşturulamadı!\n");
        ADCSimulator_Destroy(simulator);
        return 1;
    }
    printf("✓ Task Scheduler oluşturuldu\n");
    
    /* Simülasyonu çalıştır */
    printf("\n🔄 Simülasyon çalışıyor...\n");
    scheduler->state = TASK_STATE_RUNNING;
    
    uint32_t samples_per_cycle = simulator->samples_per_cycle;
    
    /* Periyod periyod işle */
    for (uint32_t cycle = 0; cycle < cycles; cycle++) {
        float voltage[NUM_PHASES];
        float current[NUM_PHASES];
        
        /* Periyodun tüm örneklerini işle ve RMS hesapla */
        for (int phase = 0; phase < NUM_PHASES; phase++) {
            voltage[phase] = 0.0f;
            current[phase] = 0.0f;
        }
        
        /* Periyodun tüm örneklerini işle */
        for (uint32_t sample = 0; sample < samples_per_cycle; sample++) {
            uint32_t idx = cycle * samples_per_cycle + sample;
            
            for (int phase = 0; phase < NUM_PHASES; phase++) {
                /* RMS hesaplamak için karelerinin toplamını al */
                voltage[phase] += simulator->voltage_waveform[phase][idx] * 
                                  simulator->voltage_waveform[phase][idx];
                current[phase] += simulator->current_waveform[phase][idx] * 
                                  simulator->current_waveform[phase][idx];
            }
        }
        
        /* Ortalamaları hesapla ve karekök al */
        for (int phase = 0; phase < NUM_PHASES; phase++) {
            voltage[phase] = sqrtf(voltage[phase] / samples_per_cycle);
            current[phase] = sqrtf(current[phase] / samples_per_cycle);
        }
        
        /* Task Scheduler'a gönder */
        TaskScheduler_ProcessADCSample(scheduler, voltage, current);
        TaskScheduler_ExecuteFastTask(scheduler, &adc_config);
        
        printf("├─ Periyod %u/%u işlendi\n", cycle + 1, cycles);
    }
    
    printf("\n✓ Simülasyon tamamlandı\n");
    
    /* Son sonuçları göster */
    PowerResults_t* results = FastTask_GetResults(scheduler->fast_task);
    if (!results) {
        /* Sonuçları doğrudan hesapla (Demo için) */
        PowerResults_t demo_results = Calculate_Power(
            simulator->voltage_waveform[0],
            simulator->current_waveform[0],
            adc_config.phase_shift
        );
        print_results(&demo_results);
    } else {
        print_results(results);
    }
    
    /* Durum göster */
    TaskScheduler_PrintStatus(scheduler);
    
    /* Yavaş görev istatistikleri */
    printf("📋 SLOW TASK İSTATİSTİKLERİ / SLOW TASK STATISTICS:\n");
    printf("├─ Kayıtlı Ölçümler: %u\n", scheduler->slow_task->record_count);
    printf("├─ Ortalama Aktif Güç: %.2f W\n", 
           SlowTask_GetAveragePower(scheduler->slow_task));
    printf("├─ Tepe Aktif Güç: %.2f W\n", 
           SlowTask_GetPeakPower(scheduler->slow_task));
    printf("└─ Log Dosyası: %s\n\n", scheduler->slow_task->filename);
    
    /* Bellek temizle */
    TaskScheduler_Destroy(scheduler);
    ADCSimulator_Destroy(simulator);
    
    printf("✓ Program başarıyla tamamlandı!\n");
    return 0;
}
