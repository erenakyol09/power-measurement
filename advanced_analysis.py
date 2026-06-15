#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
3-Fazlı Sistem - Gelişmiş Analiz Araçları
Three-Phase Power - Advanced Analysis Tools

Bu modül simülatörü genişleten ek analiz fonksiyonlarını içerir.
"""

import os
os.environ['MPLBACKEND'] = 'Agg'

import numpy as np
import matplotlib.pyplot as plt
from three_phase_power_simulator import ThreePhaseADCSimulator


class PowerAnalyzer:
    """Gelişmiş güç analiz araçları / Advanced power analysis tools"""
    
    @staticmethod
    def get_harmonic_distortion(signal: np.ndarray, fundamental_freq: float = 50) -> dict:
        """
        Harmonik bozulmayı hesapla (THD)
        Calculate Total Harmonic Distortion (THD)
        """
        # Bu fonksiyon future versions için placeholder
        return {"THD": 0.0}
    
    @staticmethod
    def get_power_factor_components(results: dict) -> dict:
        """
        Güç faktörü bileşenlerini ayrıştır
        Decompose power factor components
        """
        return {
            "displacement_pf": results['pf_total'],  # cos(φ)
            "distortion_pf": 1.0,  # 1 / sqrt(1 + THD²)
            "total_pf": results['pf_total']
        }
    
    @staticmethod
    def estimate_reactive_power_cost(Q_total: float, base_rate: float = 0.05) -> float:
        """
        Reaktif güç maliyetini tahmin et
        Estimate cost of reactive power
        
        Args:
            Q_total: Toplam reaktif güç (VAR)
            base_rate: Birim fiyat (€/kVAR saat)
        
        Returns:
            Saatlik maliyet
        """
        return (Q_total / 1000) * base_rate


class DataLogger:
    """Ölçüm verilerini günlüğe kaydet / Log measurement data"""
    
    def __init__(self, filename: str = "power_log.txt"):
        self.filename = filename
        self.data = []
    
    def add_measurement(self, results: dict, timestamp: str = None):
        """Ölçümü kaydet / Add measurement to log"""
        if timestamp is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        entry = {
            "timestamp": timestamp,
            "P_total": results['P_total'],
            "Q_total": results['Q_total'],
            "S_total": results['S_total'],
            "pf": results['pf_total'],
            "V_rms_avg": np.mean(results['V_rms']),
            "I_rms_avg": np.mean(results['I_rms'])
        }
        self.data.append(entry)
    
    def save_to_file(self, filepath: str = None):
        """Verileri dosyaya kaydet / Save data to file"""
        if filepath is None:
            filepath = self.filename
        
        with open(filepath, 'w') as f:
            f.write("Zaman,Aktif Güç (W),Reaktif Güç (VAR),Görünür Güç (VA),Güç Faktörü,Ortalama Voltaj,Ortalama Akım\n")
            for entry in self.data:
                f.write(f"{entry['timestamp']},{entry['P_total']:.2f},{entry['Q_total']:.2f},"
                       f"{entry['S_total']:.2f},{entry['pf']:.3f},{entry['V_rms_avg']:.2f},{entry['I_rms_avg']:.2f}\n")
        
        print(f"✓ Veriler kaydedildi: {filepath}")


def analyze_load_characteristics():
    """
    Yük karakteristiklerini analiz et
    Analyze load characteristics across different power factors
    """
    print("\n" + "="*70)
    print("YÜK KARAKTERİSTİKLERİ ANALİZİ")
    print("="*70)
    
    phase_shifts = np.linspace(0, 90, 10)
    analyzer = PowerAnalyzer()
    logger = DataLogger()
    
    for phase_shift in phase_shifts:
        simulator = ThreePhaseADCSimulator(
            voltage_peak=325,
            current_peak=14.1,
            phase_shift=phase_shift
        )
        results = simulator.simulate_and_calculate(cycles=1)
        logger.add_measurement(results)
        
        pf = results['pf_total']
        cost = analyzer.estimate_reactive_power_cost(results['Q_total'])
        
        print(f"Faz Farkı: {phase_shift:5.1f}° | PF: {pf:.3f} | "
              f"P: {results['P_total']:7.0f}W | Q: {results['Q_total']:7.0f}VAR | "
              f"Maliyet: €{cost:.3f}/saat")
    
    # Verileri kaydet
    log_path = "/Users/eren.akyol/Desktop/PYTHON SIMULATOR/power_measurement/power_measurements.csv"
    logger.save_to_file(log_path)


def generate_power_factor_comparison_chart():
    """
    Güç faktörleri karşılaştırma grafiği oluştur
    Generate power factor comparison chart
    """
    print("\n" + "="*70)
    print("GÜÇAYFACTOR KARŞILAŞTIRMA GRAFİĞİ")
    print("="*70)
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('3-Fazlı Sistem: Güç Faktörü Etkileri', fontsize=14, fontweight='bold')
    
    phase_shifts = np.linspace(0, 75, 20)
    P_vals = []
    Q_vals = []
    S_vals = []
    PF_vals = []
    
    for phase_shift in phase_shifts:
        simulator = ThreePhaseADCSimulator(
            voltage_peak=325,
            current_peak=14.1,
            phase_shift=phase_shift
        )
        results = simulator.simulate_and_calculate(cycles=1)
        P_vals.append(results['P_total'])
        Q_vals.append(results['Q_total'])
        S_vals.append(results['S_total'])
        PF_vals.append(results['pf_total'])
    
    # Güç Üçgeni
    ax = axes[0, 0]
    ax.plot(P_vals, Q_vals, 'o-', linewidth=2, markersize=6, color='blue')
    ax.set_xlabel('Aktif Güç - P (W)', fontsize=10)
    ax.set_ylabel('Reaktif Güç - Q (VAR)', fontsize=10)
    ax.set_title('Güç Üçgeni', fontsize=11, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    # Güç vs Faz Farkı
    ax = axes[0, 1]
    ax.plot(phase_shifts, P_vals, 'o-', label='Aktif Güç P', linewidth=2, color='red')
    ax.plot(phase_shifts, Q_vals, 's-', label='Reaktif Güç Q', linewidth=2, color='green')
    ax.set_xlabel('Faz Farkı (°)', fontsize=10)
    ax.set_ylabel('Güç (W / VAR)', fontsize=10)
    ax.set_title('Güç vs Faz Farkı', fontsize=11, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Güç Faktörü vs Faz Farkı
    ax = axes[1, 0]
    ax.plot(phase_shifts, PF_vals, 'o-', linewidth=2, markersize=6, color='purple')
    ax.set_xlabel('Faz Farkı (°)', fontsize=10)
    ax.set_ylabel('Güç Faktörü (PF)', fontsize=10)
    ax.set_title('Güç Faktörü vs Faz Farkı', fontsize=11, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 1.05])
    
    # Görünür Güç
    ax = axes[1, 1]
    ax.plot(phase_shifts, S_vals, 'o-', linewidth=2, markersize=6, color='orange')
    S_const = S_vals[0] if S_vals else 6873.75
    ax.axhline(y=S_const, color='red', linestyle='--', alpha=0.5, label='Sabit S')
    ax.set_xlabel('Faz Farkı (°)', fontsize=10)
    ax.set_ylabel('Görünür Güç - S (VA)', fontsize=10)
    ax.set_title('Görünür Güç vs Faz Farkı', fontsize=11, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    output_path = "/Users/eren.akyol/Desktop/PYTHON SIMULATOR/power_measurement/pf_analysis.png"
    plt.savefig(output_path, dpi=100, bbox_inches='tight')
    print(f"✓ Grafik kaydedildi: {output_path}")
    plt.close()


def generate_measurement_report():
    """
    Kapsamlı ölçüm raporu oluştur
    Generate comprehensive measurement report
    """
    print("\n" + "="*70)
    print("KAPSAMLI ÖLÇÜM RAPORU")
    print("="*70)
    
    simulator = ThreePhaseADCSimulator(
        sampling_rate=10000,
        frequency=50,
        voltage_peak=325,
        current_peak=14.1,
        phase_shift=30
    )
    
    results = simulator.simulate_and_calculate(cycles=10)
    
    report = f"""
    
    ╔════════════════════════════════════════════════════════════════════╗
    ║                  3-FAZLI SİSTEM ÖLÇÜM RAPORU                      ║
    ║                THREE-PHASE SYSTEM MEASUREMENT REPORT              ║
    ╚════════════════════════════════════════════════════════════════════╝
    
    ┌─ SISTEM PARAMETRELERİ / SYSTEM PARAMETERS ─────────────────────────┐
    │                                                                     │
    │  Örnekleme Hızı:        10000 Hz                                   │
    │  Şebeke Frekansı:       50 Hz                                      │
    │  Voltaj Nominal:        230 V (L-N)                               │
    │                         400 V (L-L)                               │
    │  Akım Nominal:          10 A RMS                                   │
    │                                                                     │
    └─────────────────────────────────────────────────────────────────────┘
    
    ┌─ RMS DEĞERLERİ / RMS VALUES ────────────────────────────────────────┐
    │                                                                     │
    │  Voltaj (Faz A):        {results['V_rms'][0]:.2f} V                              │
    │  Voltaj (Faz B):        {results['V_rms'][1]:.2f} V                              │
    │  Voltaj (Faz C):        {results['V_rms'][2]:.2f} V                              │
    │  Ortalama Voltaj:       {np.mean(results['V_rms']):.2f} V                            │
    │                                                                     │
    │  Akım (Faz A):          {results['I_rms'][0]:.2f} A                               │
    │  Akım (Faz B):          {results['I_rms'][1]:.2f} A                               │
    │  Akım (Faz C):          {results['I_rms'][2]:.2f} A                               │
    │  Ortalama Akımı:        {np.mean(results['I_rms']):.2f} A                             │
    │                                                                     │
    └─────────────────────────────────────────────────────────────────────┘
    
    ┌─ GÜÇ PARAMETRELERİ / POWER PARAMETERS ───────────────────────────────┐
    │                                                                     │
    │  Aktif Güç (P):                                                    │
    │    Faz A:               {results['P_phase'][0]:.2f} W                            │
    │    Faz B:               {results['P_phase'][1]:.2f} W                            │
    │    Faz C:               {results['P_phase'][2]:.2f} W                            │
    │    Toplam:              {results['P_total']:.2f} W                         │
    │                                                                     │
    │  Reaktif Güç (Q):                                                  │
    │    Faz A:               {results['Q_phase'][0]:.2f} VAR                          │
    │    Faz B:               {results['Q_phase'][1]:.2f} VAR                          │
    │    Faz C:               {results['Q_phase'][2]:.2f} VAR                          │
    │    Toplam:              {results['Q_total']:.2f} VAR                       │
    │                                                                     │
    │  Görünür Güç (S):                                                  │
    │    Faz A:               {results['S_phase'][0]:.2f} VA                           │
    │    Faz B:               {results['S_phase'][1]:.2f} VA                           │
    │    Faz C:               {results['S_phase'][2]:.2f} VA                           │
    │    Toplam:              {results['S_total']:.2f} VA                        │
    │                                                                     │
    │  Güç Faktörü (PF):                                                 │
    │    Faz A:               {results['pf_phase'][0]:.3f}                            │
    │    Faz B:               {results['pf_phase'][1]:.3f}                            │
    │    Faz C:               {results['pf_phase'][2]:.3f}                            │
    │    Toplam:              {results['pf_total']:.3f}                           │
    │                                                                     │
    └─────────────────────────────────────────────────────────────────────┘
    
    ┌─ ENERJİ KALİTESİ / POWER QUALITY ───────────────────────────────────┐
    │                                                                     │
    │  Dengeleme Durumu:      {('DENGELI' if np.std(results['V_rms']) < 5 else 'DENGESİZ')}                                  │
    │  Voltaj Simetri:        {np.std(results['V_rms']):.2f}% varyasyon                  │
    │  Faz Simetri:           {np.std(results['I_rms']):.2f}% varyasyon                  │
    │                                                                     │
    └─────────────────────────────────────────────────────────────────────┘
    
    """
    
    print(report)
    
    # Raporu dosyaya kaydet
    report_path = "/Users/eren.akyol/Desktop/PYTHON SIMULATOR/power_measurement/measurement_report.txt"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✓ Rapor kaydedildi: {report_path}")


if __name__ == "__main__":
    # Tüm analizleri çalıştır
    analyze_load_characteristics()
    generate_power_factor_comparison_chart()
    generate_measurement_report()
    
    print("\n" + "="*70)
    print("Tüm analizler tamamlandı!")
    print("="*70 + "\n")
