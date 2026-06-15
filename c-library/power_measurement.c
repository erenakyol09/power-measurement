#include "power_measurement.h"
#include <stdlib.h>
#include <stdio.h>
#include <math.h>
#include <string.h>

/* ============================================================================
   Utility Functions - Temel matematiksel işlevler
   ============================================================================ */

float Calculate_RMS(float* signal, uint32_t samples) {
    if (samples == 0) return 0.0f;
    
    float sum_of_squares = 0.0f;
    for (uint32_t i = 0; i < samples; i++) {
        sum_of_squares += signal[i] * signal[i];
    }
    return sqrtf(sum_of_squares / samples);
}

float Calculate_RMS_3Phase(float phase_values[NUM_PHASES]) {
    float sum = 0.0f;
    for (int i = 0; i < NUM_PHASES; i++) {
        sum += phase_values[i];
    }
    return sum / NUM_PHASES;
}

PowerResults_t Calculate_Power(float voltage[NUM_PHASES], 
                               float current[NUM_PHASES],
                               float phase_shift) {
    PowerResults_t results = {0};
    
    /* RMS Hesaplamaları */
    for (int i = 0; i < NUM_PHASES; i++) {
        results.V_rms[i] = fabsf(voltage[i]) / sqrtf(2.0f);
        results.I_rms[i] = fabsf(current[i]) / sqrtf(2.0f);
    }
    
    /* Aktif Güç Hesaplaması (Anlık güçten ortalama alarak) */
    for (int i = 0; i < NUM_PHASES; i++) {
        results.P_phase[i] = results.V_rms[i] * results.I_rms[i] * cosf(phase_shift);
    }
    results.P_total = results.P_phase[0] + results.P_phase[1] + results.P_phase[2];
    
    /* Görünür Güç */
    for (int i = 0; i < NUM_PHASES; i++) {
        results.S_phase[i] = results.V_rms[i] * results.I_rms[i];
    }
    results.S_total = results.S_phase[0] + results.S_phase[1] + results.S_phase[2];
    
    /* Reaktif Güç */
    for (int i = 0; i < NUM_PHASES; i++) {
        float Q_squared = results.S_phase[i] * results.S_phase[i] - 
                         results.P_phase[i] * results.P_phase[i];
        results.Q_phase[i] = sqrtf((Q_squared > 0) ? Q_squared : 0.0f);
        
        /* Faz farkının işaretine göre işaret belirle */
        if (sinf(phase_shift) < 0) {
            results.Q_phase[i] = -results.Q_phase[i];
        }
    }
    results.Q_total = results.Q_phase[0] + results.Q_phase[1] + results.Q_phase[2];
    
    /* Güç Faktörü */
    for (int i = 0; i < NUM_PHASES; i++) {
        if (results.S_phase[i] > 0.0001f) {
            results.pf_phase[i] = results.P_phase[i] / results.S_phase[i];
        } else {
            results.pf_phase[i] = 1.0f;
        }
    }
    
    if (results.S_total > 0.0001f) {
        results.pf_total = results.P_total / results.S_total;
    } else {
        results.pf_total = 1.0f;
    }
    
    /* Zaman damgası */
    results.timestamp_ms = (uint64_t)(time(NULL) * 1000);
    
    return results;
}

/* ============================================================================
   Fast Task - Gerçek zamanlı işlemler
   ============================================================================ */

FastTask_t* FastTask_Create(void) {
    FastTask_t* task = (FastTask_t*)malloc(sizeof(FastTask_t));
    if (!task) return NULL;
    
    memset(task, 0, sizeof(FastTask_t));
    task->new_results_available = false;
    
    return task;
}

void FastTask_Destroy(FastTask_t* task) {
    if (task) {
        free(task);
    }
}

void FastTask_SetADCValues(FastTask_t* task, float v_a, float v_b, float v_c,
                           float i_a, float i_b, float i_c) {
    if (!task) return;
    
    task->voltage[PHASE_A] = v_a;
    task->voltage[PHASE_B] = v_b;
    task->voltage[PHASE_C] = v_c;
    
    task->current[PHASE_A] = i_a;
    task->current[PHASE_B] = i_b;
    task->current[PHASE_C] = i_c;
    
    task->sample_count++;
}

void FastTask_ProcessCycle(FastTask_t* task, ADCSimulator_Config_t* config) {
    if (!task || !config) return;
    
    /* Hızlı görev: Anlık güç hesaplama */
    task->results = Calculate_Power(task->voltage, task->current, 
                                    config->phase_shift);
    task->new_results_available = true;
    task->sample_count = 0;
}

PowerResults_t* FastTask_GetResults(FastTask_t* task) {
    if (!task) return NULL;
    if (task->new_results_available) {
        task->new_results_available = false;
        return &task->results;
    }
    return NULL;
}

/* ============================================================================
   Slow Task - Veri kaydı ve analiz
   ============================================================================ */

SlowTask_t* SlowTask_Create(const char* log_filename) {
    SlowTask_t* task = (SlowTask_t*)malloc(sizeof(SlowTask_t));
    if (!task) return NULL;
    
    memset(task, 0, sizeof(SlowTask_t));
    
    if (log_filename) {
        strncpy(task->filename, log_filename, sizeof(task->filename) - 1);
    } else {
        strcpy(task->filename, "power_measurements.log");
    }
    
    /* Tarih kaydı için başla */
    task->file_handle = fopen(task->filename, "w");
    if (task->file_handle) {
        fprintf(task->file_handle, "Timestamp,P_Total(W),Q_Total(VAR),S_Total(VA),"
                                    "PF,V_RMS_Avg,I_RMS_Avg\n");
        fflush(task->file_handle);
    }
    
    /* Geçmiş verileri depolama (son 1000 kayıt) */
    task->history_size = 1000;
    task->history_P_total = (float*)malloc(sizeof(float) * task->history_size);
    task->history_Q_total = (float*)malloc(sizeof(float) * task->history_size);
    task->history_S_total = (float*)malloc(sizeof(float) * task->history_size);
    task->history_pf = (float*)malloc(sizeof(float) * task->history_size);
    
    task->record_count = 0;
    task->history_index = 0;
    
    return task;
}

void SlowTask_Destroy(SlowTask_t* task) {
    if (!task) return;
    
    if (task->file_handle) {
        fclose(task->file_handle);
    }
    
    if (task->history_P_total) free(task->history_P_total);
    if (task->history_Q_total) free(task->history_Q_total);
    if (task->history_S_total) free(task->history_S_total);
    if (task->history_pf) free(task->history_pf);
    
    free(task);
}

void SlowTask_LogMeasurement(SlowTask_t* task, PowerResults_t* results) {
    if (!task || !results) return;
    
    /* Geçmişe kaydet */
    task->history_P_total[task->history_index] = results->P_total;
    task->history_Q_total[task->history_index] = results->Q_total;
    task->history_S_total[task->history_index] = results->S_total;
    task->history_pf[task->history_index] = results->pf_total;
    
    task->history_index = (task->history_index + 1) % task->history_size;
    
    /* Dosyaya yaz */
    if (task->file_handle) {
        float V_avg = (results->V_rms[0] + results->V_rms[1] + 
                       results->V_rms[2]) / 3.0f;
        float I_avg = (results->I_rms[0] + results->I_rms[1] + 
                       results->I_rms[2]) / 3.0f;
        
        fprintf(task->file_handle, "%llu,%.2f,%.2f,%.2f,%.3f,%.2f,%.2f\n",
                results->timestamp_ms,
                results->P_total,
                results->Q_total,
                results->S_total,
                results->pf_total,
                V_avg,
                I_avg);
    }
    
    task->record_count++;
}

void SlowTask_SaveToFile(SlowTask_t* task) {
    if (!task || !task->file_handle) return;
    fflush(task->file_handle);
}

float SlowTask_GetAveragePower(SlowTask_t* task) {
    if (!task || task->record_count == 0) return 0.0f;
    
    float sum = 0.0f;
    uint32_t count = (task->record_count < task->history_size) ? 
                      task->record_count : task->history_size;
    
    for (uint32_t i = 0; i < count; i++) {
        sum += task->history_P_total[i];
    }
    return sum / count;
}

float SlowTask_GetPeakPower(SlowTask_t* task) {
    if (!task || task->record_count == 0) return 0.0f;
    
    float peak = task->history_P_total[0];
    uint32_t count = (task->record_count < task->history_size) ? 
                      task->record_count : task->history_size;
    
    for (uint32_t i = 1; i < count; i++) {
        if (task->history_P_total[i] > peak) {
            peak = task->history_P_total[i];
        }
    }
    return peak;
}

/* ============================================================================
   ADC Simulator
   ============================================================================ */

ADCSimulator_t* ADCSimulator_Create(ADCSimulator_Config_t* config, uint32_t cycles) {
    if (!config) return NULL;
    
    ADCSimulator_t* sim = (ADCSimulator_t*)malloc(sizeof(ADCSimulator_t));
    if (!sim) return NULL;
    
    sim->config = *config;
    sim->samples_per_cycle = config->sampling_rate / (uint32_t)config->frequency;
    sim->total_samples = sim->samples_per_cycle * cycles;
    
    /* Bellek ayırma */
    for (int i = 0; i < NUM_PHASES; i++) {
        sim->voltage_waveform[i] = (float*)malloc(sizeof(float) * sim->total_samples);
        sim->current_waveform[i] = (float*)malloc(sizeof(float) * sim->total_samples);
    }
    
    return sim;
}

void ADCSimulator_Destroy(ADCSimulator_t* sim) {
    if (!sim) return;
    
    for (int i = 0; i < NUM_PHASES; i++) {
        if (sim->voltage_waveform[i]) free(sim->voltage_waveform[i]);
        if (sim->current_waveform[i]) free(sim->current_waveform[i]);
    }
    
    free(sim);
}

void ADCSimulator_GenerateValues(ADCSimulator_t* sim) {
    if (!sim) return;
    
    float time_step = 1.0f / sim->config.sampling_rate;
    
    /* Faz açıları (120° ile ayrılmış) */
    float phase_A = 0.0f;
    float phase_B = 2.0f * 3.14159265359f / 3.0f;  /* 120° */
    float phase_C = 4.0f * 3.14159265359f / 3.0f;  /* 240° */
    
    for (uint32_t n = 0; n < sim->total_samples; n++) {
        float t = n * time_step;
        float arg = 2.0f * 3.14159265359f * sim->config.frequency * t;
        
        /* Voltajlar */
        sim->voltage_waveform[PHASE_A][n] = 
            sim->config.voltage_peak * sinf(arg + phase_A);
        sim->voltage_waveform[PHASE_B][n] = 
            sim->config.voltage_peak * sinf(arg + phase_B);
        sim->voltage_waveform[PHASE_C][n] = 
            sim->config.voltage_peak * sinf(arg + phase_C);
        
        /* Akımlar (faz farkı ile) */
        sim->current_waveform[PHASE_A][n] = 
            sim->config.current_peak * sinf(arg + phase_A + sim->config.phase_shift);
        sim->current_waveform[PHASE_B][n] = 
            sim->config.current_peak * sinf(arg + phase_B + sim->config.phase_shift);
        sim->current_waveform[PHASE_C][n] = 
            sim->config.current_peak * sinf(arg + phase_C + sim->config.phase_shift);
    }
}

float* ADCSimulator_GetSample(ADCSimulator_t* sim, uint32_t sample_idx, 
                             bool is_voltage) {
    if (!sim || sample_idx >= sim->total_samples) return NULL;
    
    static float samples[NUM_PHASES];
    float** waveform = is_voltage ? sim->voltage_waveform : sim->current_waveform;
    
    for (int i = 0; i < NUM_PHASES; i++) {
        samples[i] = waveform[i][sample_idx];
    }
    
    return samples;
}

/* ============================================================================
   Task Scheduler - Multi-tasking
   ============================================================================ */

TaskScheduler_t* TaskScheduler_Create(const char* log_file, uint32_t slow_interval) {
    TaskScheduler_t* sched = (TaskScheduler_t*)malloc(sizeof(TaskScheduler_t));
    if (!sched) return NULL;
    
    sched->fast_task = FastTask_Create();
    sched->slow_task = SlowTask_Create(log_file);
    
    if (!sched->fast_task || !sched->slow_task) {
        TaskScheduler_Destroy(sched);
        return NULL;
    }
    
    sched->state = TASK_STATE_INIT;
    sched->fast_task_count = 0;
    sched->slow_task_interval = slow_interval;
    sched->cycle_count = 0;
    
    return sched;
}

void TaskScheduler_Destroy(TaskScheduler_t* sched) {
    if (!sched) return;
    
    if (sched->fast_task) FastTask_Destroy(sched->fast_task);
    if (sched->slow_task) SlowTask_Destroy(sched->slow_task);
    
    free(sched);
}

void TaskScheduler_ProcessADCSample(TaskScheduler_t* sched, 
                                   float voltage[NUM_PHASES], 
                                   float current[NUM_PHASES]) {
    if (!sched || !sched->fast_task) return;
    
    FastTask_SetADCValues(sched->fast_task, voltage[0], voltage[1], voltage[2],
                         current[0], current[1], current[2]);
}

void TaskScheduler_ExecuteFastTask(TaskScheduler_t* sched, 
                                   ADCSimulator_Config_t* config) {
    if (!sched || !sched->fast_task) return;
    
    sched->state = TASK_STATE_RUNNING;
    FastTask_ProcessCycle(sched->fast_task, config);
    sched->fast_task_count++;
    
    /* Yavaş görev aralığında yavaş görev çalıştır */
    if ((sched->fast_task_count % sched->slow_task_interval) == 0) {
        TaskScheduler_ExecuteSlowTask(sched);
    }
}

void TaskScheduler_ExecuteSlowTask(TaskScheduler_t* sched) {
    if (!sched || !sched->slow_task) return;
    
    PowerResults_t* results = FastTask_GetResults(sched->fast_task);
    if (results) {
        SlowTask_LogMeasurement(sched->slow_task, results);
        SlowTask_SaveToFile(sched->slow_task);
    }
}

void TaskScheduler_PrintStatus(TaskScheduler_t* sched) {
    if (!sched) return;
    
    printf("\n========== Task Scheduler Durumu ==========\n");
    printf("Durum: %d\n", sched->state);
    printf("Fast Task Sayısı: %u\n", sched->fast_task_count);
    printf("Slow Task Aralığı: %u\n", sched->slow_task_interval);
    printf("Ortalama Aktif Güç: %.2f W\n", SlowTask_GetAveragePower(sched->slow_task));
    printf("Tepe Aktif Güç: %.2f W\n", SlowTask_GetPeakPower(sched->slow_task));
    printf("==========================================\n\n");
}
