#ifndef POWER_MEASUREMENT_H
#define POWER_MEASUREMENT_H

#include <stdint.h>
#include <stdbool.h>
#include <time.h>
#include <stdio.h>

/* ============================================================================
   3-Fazlı Sistem Güç Ölçümü Kütüphanesi / 3-Phase Power Measurement Library
   ============================================================================ */

/* Configuration */
#define MAX_SAMPLES_PER_CYCLE 200
#define MAX_CYCLES 100
#define NUM_PHASES 3

/* Phase definitions */
typedef enum {
    PHASE_A = 0,
    PHASE_B = 1,
    PHASE_C = 2
} Phase_t;

/* ============================================================================
   ADC Simulator Configuration
   ============================================================================ */

typedef struct {
    uint32_t sampling_rate;     /* Hz - ADC örnekleme hızı */
    float frequency;            /* Hz - Şebeke frekansı (50 or 60) */
    float voltage_peak;         /* V - Voltaj tepe değeri */
    float current_peak;         /* A - Akım tepe değeri */
    float phase_shift;          /* Radians - Akımın voltaja göre faz farkı */
} ADCSimulator_Config_t;

typedef struct {
    ADCSimulator_Config_t config;
    uint32_t samples_per_cycle;
    float* voltage_waveform[NUM_PHASES];
    float* current_waveform[NUM_PHASES];
    uint32_t total_samples;
} ADCSimulator_t;

/* ============================================================================
   Power Measurement Results
   ============================================================================ */

typedef struct {
    float V_rms[NUM_PHASES];        /* RMS Voltajlar */
    float I_rms[NUM_PHASES];        /* RMS Akımlar */
    float P_phase[NUM_PHASES];      /* Aktif Güç (W) - her faz */
    float P_total;                  /* Toplam Aktif Güç (W) */
    float Q_phase[NUM_PHASES];      /* Reaktif Güç (VAR) - her faz */
    float Q_total;                  /* Toplam Reaktif Güç (VAR) */
    float S_phase[NUM_PHASES];      /* Görünür Güç (VA) - her faz */
    float S_total;                  /* Toplam Görünür Güç (VA) */
    float pf_phase[NUM_PHASES];     /* Güç Faktörü - her faz */
    float pf_total;                 /* Toplam Güç Faktörü */
    uint64_t timestamp_ms;          /* Ölçüm zamanı (millisecond) */
} PowerResults_t;

/* ============================================================================
   Fast Task - Gerçek zamanlı güç hesaplamaları
   ============================================================================ */

typedef struct {
    float voltage[NUM_PHASES];      /* Mevcut voltaj örneği */
    float current[NUM_PHASES];      /* Mevcut akım örneği */
    uint32_t sample_count;          /* Toplam örnek sayısı */
    PowerResults_t results;         /* Son hesaplanan sonuçlar */
    bool new_results_available;     /* Yeni sonuçlar mı? */
} FastTask_t;

/* Fast Task Fonksiyonları */
FastTask_t* FastTask_Create(void);
void FastTask_Destroy(FastTask_t* task);
void FastTask_SetADCValues(FastTask_t* task, float v_a, float v_b, float v_c,
                           float i_a, float i_b, float i_c);
void FastTask_ProcessCycle(FastTask_t* task, ADCSimulator_Config_t* config);
PowerResults_t* FastTask_GetResults(FastTask_t* task);

/* ============================================================================
   Slow Task - Veri kaydı ve analiz
   ============================================================================ */

typedef struct {
    char filename[256];
    FILE* file_handle;
    uint32_t record_count;
    float* history_P_total;
    float* history_Q_total;
    float* history_S_total;
    float* history_pf;
    uint32_t history_size;
    uint32_t history_index;
} SlowTask_t;

/* Slow Task Fonksiyonları */
SlowTask_t* SlowTask_Create(const char* log_filename);
void SlowTask_Destroy(SlowTask_t* task);
void SlowTask_LogMeasurement(SlowTask_t* task, PowerResults_t* results);
void SlowTask_SaveToFile(SlowTask_t* task);
float SlowTask_GetAveragePower(SlowTask_t* task);
float SlowTask_GetPeakPower(SlowTask_t* task);

/* ============================================================================
   ADC Simulator
   ============================================================================ */

ADCSimulator_t* ADCSimulator_Create(ADCSimulator_Config_t* config, uint32_t cycles);
void ADCSimulator_Destroy(ADCSimulator_t* sim);
void ADCSimulator_GenerateValues(ADCSimulator_t* sim);
float* ADCSimulator_GetSample(ADCSimulator_t* sim, uint32_t sample_idx, 
                             bool is_voltage);

/* ============================================================================
   Utility Functions
   ============================================================================ */

float Calculate_RMS(float* signal, uint32_t samples);
float Calculate_RMS_3Phase(float phase_values[NUM_PHASES]);
PowerResults_t Calculate_Power(float voltage[NUM_PHASES], 
                               float current[NUM_PHASES],
                               float phase_shift);

/* ============================================================================
   Task Scheduler - Multitasking support
   ============================================================================ */

typedef enum {
    TASK_STATE_INIT,
    TASK_STATE_RUNNING,
    TASK_STATE_PAUSED,
    TASK_STATE_STOPPED
} TaskState_t;

typedef struct {
    FastTask_t* fast_task;
    SlowTask_t* slow_task;
    TaskState_t state;
    uint32_t fast_task_count;       /* executed fast tasks */
    uint32_t slow_task_interval;    /* slow task her N fast task'tan sonra */
    uint32_t cycle_count;
} TaskScheduler_t;

TaskScheduler_t* TaskScheduler_Create(const char* log_file, uint32_t slow_interval);
void TaskScheduler_Destroy(TaskScheduler_t* sched);
void TaskScheduler_ProcessADCSample(TaskScheduler_t* sched, 
                                   float voltage[NUM_PHASES], 
                                   float current[NUM_PHASES]);
void TaskScheduler_ExecuteFastTask(TaskScheduler_t* sched, ADCSimulator_Config_t* config);
void TaskScheduler_ExecuteSlowTask(TaskScheduler_t* sched);
void TaskScheduler_PrintStatus(TaskScheduler_t* sched);

#endif /* POWER_MEASUREMENT_H */
