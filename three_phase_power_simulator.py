#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Üç Fazlı Sistem Güç Hesaplama Simülatörü
3-Phase Power Measurement Simulator with ADC Values

Bu script, 3-fazlı bir elektrik sisteminde voltaj ve akım ADC değerlerinden
RMS ve güç hesaplamalarını simüle eder.
"""

import os
os.environ['MPLBACKEND'] = 'Agg'

import numpy as np
import matplotlib.pyplot as plt
from typing import Tuple, Dict
import time


class ThreePhaseADCSimulator:
    """3-fazlı sistem ADC simülatörü ve güç hesaplayıcı"""
    
    def __init__(self, 
                 sampling_rate: int = 10000,  # Hz
                 frequency: float = 50,  # Hz (50 Hz için Avrupa, 60 Hz için Amerika)
                 voltage_peak: float = 325,  # V (230V RMS * √2)
                 current_peak: float = 14.1,  # A (10A RMS * √2)
                 phase_shift: float = 30  # Derece (akımın voltaja göre faz farkı)
                 ):
        """
        Simülatörü başlat
        
        Args:
            sampling_rate: ADC örnekleme frekansı (Hz)
            frequency: Şebeke frekansı (Hz)
            voltage_peak: Voltaj tepe değeri (V)
            current_peak: Akım tepe değeri (A)
            phase_shift: Faz farkı (Derece)
        """
        self.sampling_rate = sampling_rate
        self.frequency = frequency
        self.voltage_peak = voltage_peak
        self.current_peak = current_peak
        self.phase_shift = np.deg2rad(phase_shift)
        
        # Bir periyod için örnek sayısı
        self.samples_per_cycle = sampling_rate // int(frequency)
        
    def generate_adc_values(self, cycles: int = 1) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        3-fazlı voltaj ve akım ADC değerlerini üret
        
        Args:
            cycles: Kaç periyod için veri üretilecek
            
        Returns:
            time_array, voltage_array (3xN), current_array (3xN)
        """
        total_samples = self.samples_per_cycle * cycles
        t = np.linspace(0, cycles / self.frequency, total_samples)
        
        # Faz açıları (120° ile ayrılmış)
        phase_A = 0
        phase_B = np.deg2rad(120)
        phase_C = np.deg2rad(240)
        
        # 3-fazlı voltaj ADC değerleri
        Va = self.voltage_peak * np.sin(2 * np.pi * self.frequency * t + phase_A)
        Vb = self.voltage_peak * np.sin(2 * np.pi * self.frequency * t + phase_B)
        Vc = self.voltage_peak * np.sin(2 * np.pi * self.frequency * t + phase_C)
        
        # 3-fazlı akım ADC değerleri (faz farkı ile)
        Ia = self.current_peak * np.sin(2 * np.pi * self.frequency * t + phase_A + self.phase_shift)
        Ib = self.current_peak * np.sin(2 * np.pi * self.frequency * t + phase_B + self.phase_shift)
        Ic = self.current_peak * np.sin(2 * np.pi * self.frequency * t + phase_C + self.phase_shift)
        
        voltage_array = np.array([Va, Vb, Vc])
        current_array = np.array([Ia, Ib, Ic])
        
        return t, voltage_array, current_array
    
    def calculate_rms(self, signal: np.ndarray) -> np.ndarray:
        """
        Sinyal için RMS değerini hesapla
        RMS = √(Σ(x²) / n)
        
        Args:
            signal: 1D veya 2D numpy array (3xN)
            
        Returns:
            RMS değer(leri)
        """
        if signal.ndim == 1:
            return np.sqrt(np.mean(signal ** 2))
        else:
            return np.sqrt(np.mean(signal ** 2, axis=1))
    
    def calculate_power(self, voltage: np.ndarray, current: np.ndarray) -> Dict:
        """
        3-fazlı sistemde güç hesapla
        
        Args:
            voltage: Voltaj sinyali (3xN)
            current: Akım sinyali (3xN)
            
        Returns:
            Güç parametreleri sözlüğü
        """
        # Her fazın anlık gücü
        P_inst = voltage * current
        
        # Ortalama (Aktif) Güç = Σ(Pa + Pb + Pc) / 3
        P_phase = np.mean(P_inst, axis=1)
        P_total = np.sum(P_phase)
        
        # RMS değerleri
        V_rms = self.calculate_rms(voltage)
        I_rms = self.calculate_rms(current)
        
        # Görünür Güç (Apparent Power)
        S_phase = V_rms * I_rms
        S_total = np.sum(S_phase)
        
        # Güç Faktörü
        pf_phase = P_phase / S_phase
        pf_total = P_total / S_total if S_total != 0 else 1
        
        # Reaktif Güç
        Q_phase = np.sqrt(S_phase ** 2 - P_phase ** 2) * np.sign(np.sin(self.phase_shift))
        Q_total = np.sum(Q_phase)
        
        return {
            'V_rms': V_rms,
            'I_rms': I_rms,
            'P_phase': P_phase,
            'P_total': P_total,
            'Q_phase': Q_phase,
            'Q_total': Q_total,
            'S_phase': S_phase,
            'S_total': S_total,
            'pf_phase': pf_phase,
            'pf_total': pf_total
        }
    
    def simulate_and_calculate(self, cycles: int = 5) -> Dict:
        """
        Simülasyonu çalıştır ve güç hesaplamalarını yap
        
        Args:
            cycles: Kaç periyod simüle edilecek
            
        Returns:
            Tam sonuç sözlüğü
        """
        print(f"{'='*60}")
        print(f"3-FAZLI SISTEM GÜÇ HESAPLAMA SİMÜLATÖRÜ")
        print(f"{'='*60}")
        print(f"\nParametreler:")
        print(f"  Örnekleme Hızı: {self.sampling_rate} Hz")
        print(f"  Şebeke Frekansı: {self.frequency} Hz")
        print(f"  Voltaj Tepe: {self.voltage_peak:.1f} V")
        print(f"  Akım Tepe: {self.current_peak:.1f} A")
        print(f"  Faz Farkı: {np.rad2deg(self.phase_shift):.1f}°")
        
        # ADC değerleri üret
        t, voltage, current = self.generate_adc_values(cycles)
        
        # Güç hesapla
        results = self.calculate_power(voltage, current)
        results['time'] = t
        results['voltage_waveform'] = voltage
        results['current_waveform'] = current
        
        return results


def print_results(results: Dict):
    """Sonuçları formatlanmış şekilde yazdır"""
    print(f"\n{'='*60}")
    print(f"HESAPLAMA SONUÇLARI")
    print(f"{'='*60}")
    
    print(f"\nRMS DEĞERLERİ:")
    print(f"  Faz A Voltajı: {results['V_rms'][0]:.2f} V")
    print(f"  Faz B Voltajı: {results['V_rms'][1]:.2f} V")
    print(f"  Faz C Voltajı: {results['V_rms'][2]:.2f} V")
    print(f"  Ortalama Voltaj: {np.mean(results['V_rms']):.2f} V")
    
    print(f"\n  Faz A Akımı: {results['I_rms'][0]:.2f} A")
    print(f"  Faz B Akımı: {results['I_rms'][1]:.2f} A")
    print(f"  Faz C Akımı: {results['I_rms'][2]:.2f} A")
    print(f"  Ortalama Akımı: {np.mean(results['I_rms']):.2f} A")
    
    print(f"\nAKTİF GÜÇ (Watt):")
    print(f"  Faz A: {results['P_phase'][0]:.2f} W")
    print(f"  Faz B: {results['P_phase'][1]:.2f} W")
    print(f"  Faz C: {results['P_phase'][2]:.2f} W")
    print(f"  Toplam: {results['P_total']:.2f} W")
    
    print(f"\nREAKTİF GÜÇ (VAR):")
    print(f"  Faz A: {results['Q_phase'][0]:.2f} VAR")
    print(f"  Faz B: {results['Q_phase'][1]:.2f} VAR")
    print(f"  Faz C: {results['Q_phase'][2]:.2f} VAR")
    print(f"  Toplam: {results['Q_total']:.2f} VAR")
    
    print(f"\nGÖRÜNÜR GÜÇ (VA):")
    print(f"  Faz A: {results['S_phase'][0]:.2f} VA")
    print(f"  Faz B: {results['S_phase'][1]:.2f} VA")
    print(f"  Faz C: {results['S_phase'][2]:.2f} VA")
    print(f"  Toplam: {results['S_total']:.2f} VA")
    
    print(f"\nGÜÇ FAKTÖRÜ (PF):")
    print(f"  Faz A: {results['pf_phase'][0]:.3f}")
    print(f"  Faz B: {results['pf_phase'][1]:.3f}")
    print(f"  Faz C: {results['pf_phase'][2]:.3f}")
    print(f"  Toplam: {results['pf_total']:.3f}")
    print(f"{'='*60}\n")


def plot_waveforms(results: Dict):
    """Voltaj ve akım dalga formlarını görselleştir"""
    fig, axes = plt.subplots(3, 1, figsize=(12, 10))
    fig.suptitle('3-Fazlı Voltaj ve Akım Dalga Formları', fontsize=14, fontweight='bold')
    
    t = results['time']
    voltages = results['voltage_waveform']
    currents = results['current_waveform']
    
    colors = ['red', 'green', 'blue']
    phases = ['A', 'B', 'C']
    
    # Voltaj grafikleri
    ax = axes[0]
    for i, (color, phase) in enumerate(zip(colors, phases)):
        ax.plot(t * 1000, voltages[i], label=f'Faz {phase}', color=color, alpha=0.7)
    ax.set_ylabel('Voltaj (V)', fontsize=11)
    ax.set_title('Voltaj ADC Değerleri', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # Akım grafikleri
    ax = axes[1]
    for i, (color, phase) in enumerate(zip(colors, phases)):
        ax.plot(t * 1000, currents[i], label=f'Faz {phase}', color=color, alpha=0.7)
    ax.set_ylabel('Akım (A)', fontsize=11)
    ax.set_title('Akım ADC Değerleri', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # Güç grafikleri (anlık güç)
    ax = axes[2]
    for i, (color, phase) in enumerate(zip(colors, phases)):
        power = voltages[i] * currents[i]
        ax.plot(t * 1000, power, label=f'Faz {phase}', color=color, alpha=0.7)
    ax.axhline(y=0, color='black', linestyle='--', linewidth=0.5)
    ax.set_ylabel('Güç (W)', fontsize=11)
    ax.set_xlabel('Zaman (ms)', fontsize=11)
    ax.set_title('Anlık Güç (V × I)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    plt.tight_layout()
    
    # Grafiği kaydet
    output_path = "/Users/eren.akyol/Desktop/PYTHON SIMULATOR/power_measurement/waveforms.png"
    plt.savefig(output_path, dpi=100, bbox_inches='tight')
    print(f"✓ Grafik kaydedildi: {output_path}")
    
    plt.close()


def main():
    """Ana program"""
    
    # Simülatörü oluştur
    simulator = ThreePhaseADCSimulator(
        sampling_rate=10000,  # 10 kHz örnekleme
        frequency=50,  # 50 Hz şebeke
        voltage_peak=325,  # 230V RMS için
        current_peak=14.1,  # 10A RMS için
        phase_shift=30  # 30° faz farkı (0.866 PF)
    )
    
    # Simülasyonu çalıştır (5 periyod)
    results = simulator.simulate_and_calculate(cycles=5)
    
    # Sonuçları yazdır
    print_results(results)
    
    # Grafikleri çiz
    plot_waveforms(results)


if __name__ == "__main__":
    main()
