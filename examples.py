#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
3-Fazlı Sistem Güç Hesaplama - Kullanım Örnekleri
Examples of using the Three Phase Power Simulator
"""

from three_phase_power_simulator import ThreePhaseADCSimulator, print_results, plot_waveforms


def example_1_balanced_load_30deg():
    """
    Örnek 1: Dengeli Yük, 30° Faz Farkı (0.866 PF)
    Example 1: Balanced Load, 30° Phase Shift
    """
    print("\n" + "="*60)
    print("ÖRNEK 1: Dengeli Yük - 30° Faz Farkı")
    print("="*60)
    
    simulator = ThreePhaseADCSimulator(
        sampling_rate=10000,
        frequency=50,
        voltage_peak=325,      # 230V RMS
        current_peak=14.1,     # 10A RMS
        phase_shift=30         # 30° → PF = 0.866
    )
    
    results = simulator.simulate_and_calculate(cycles=5)
    print_results(results)


def example_2_unity_power_factor():
    """
    Örnek 2: Birlik Güç Faktörü (Dirençsel Yük)
    Example 2: Unity Power Factor (Resistive Load)
    """
    print("\n" + "="*60)
    print("ÖRNEK 2: Birlik Güç Faktörü - Dirençsel Yük")
    print("="*60)
    
    simulator = ThreePhaseADCSimulator(
        sampling_rate=10000,
        frequency=50,
        voltage_peak=325,
        current_peak=14.1,
        phase_shift=0          # 0° → PF = 1.0 (purely resistive)
    )
    
    results = simulator.simulate_and_calculate(cycles=5)
    print_results(results)


def example_3_lagging_power_factor_45deg():
    """
    Örnek 3: Gecikmeli Güç Faktörü, 45° Faz Farkı
    Example 3: Lagging Power Factor, 45° Phase Shift
    """
    print("\n" + "="*60)
    print("ÖRNEK 3: Gecikmeli Güç Faktörü - 45° Faz Farkı")
    print("="*60)
    
    simulator = ThreePhaseADCSimulator(
        sampling_rate=10000,
        frequency=50,
        voltage_peak=325,
        current_peak=14.1,
        phase_shift=45         # 45° → PF = 0.707
    )
    
    results = simulator.simulate_and_calculate(cycles=5)
    print_results(results)


def example_4_high_current():
    """
    Örnek 4: Yüksek Akım Durumu
    Example 4: High Current Scenario
    """
    print("\n" + "="*60)
    print("ÖRNEK 4: Yüksek Akım - 20A RMS")
    print("="*60)
    
    simulator = ThreePhaseADCSimulator(
        sampling_rate=10000,
        frequency=50,
        voltage_peak=325,      # 230V RMS
        current_peak=28.3,     # 20A RMS
        phase_shift=20         # 20° → PF = 0.94
    )
    
    results = simulator.simulate_and_calculate(cycles=5)
    print_results(results)


def example_5_60hz_system():
    """
    Örnek 5: 60 Hz Sistem (Amerika)
    Example 5: 60 Hz System (United States)
    """
    print("\n" + "="*60)
    print("ÖRNEK 5: 60 Hz Sistem (Amerika)")
    print("="*60)
    
    simulator = ThreePhaseADCSimulator(
        sampling_rate=10000,
        frequency=60,          # 60 Hz
        voltage_peak=300,      # 120V RMS * √2 (fase-nötr)
        current_peak=14.1,
        phase_shift=30
    )
    
    results = simulator.simulate_and_calculate(cycles=5)
    print_results(results)


def example_6_low_power_factor():
    """
    Örnek 6: Düşük Güç Faktörü (Endüktif Yük)
    Example 6: Low Power Factor (Inductive Load)
    """
    print("\n" + "="*60)
    print("ÖRNEK 6: Düşük Güç Faktörü - 75° Faz Farkı (PF=0.259)")
    print("="*60)
    
    simulator = ThreePhaseADCSimulator(
        sampling_rate=10000,
        frequency=50,
        voltage_peak=325,
        current_peak=14.1,
        phase_shift=75         # 75° → PF = 0.259 (çok endüktif)
    )
    
    results = simulator.simulate_and_calculate(cycles=5)
    print_results(results)


def compare_multiple_scenarios():
    """
    Senaryo Karşılaştırması: Farklı Güç Faktörleri
    Scenario Comparison: Different Power Factors
    """
    print("\n" + "="*70)
    print("SENARYOLARİN KARŞILAŞTIRILMASI")
    print("="*70)
    
    scenarios = [
        {"name": "Yazılı Yük (PF=1.0)", "phase_shift": 0},
        {"name": "Hafif Endüktif (PF=0.95)", "phase_shift": 18},
        {"name": "Orta Endüktif (PF=0.87)", "phase_shift": 30},
        {"name": "Ağır Endüktif (PF=0.71)", "phase_shift": 45},
    ]
    
    for scenario in scenarios:
        simulator = ThreePhaseADCSimulator(
            sampling_rate=10000,
            frequency=50,
            voltage_peak=325,
            current_peak=14.1,
            phase_shift=scenario["phase_shift"]
        )
        
        results = simulator.simulate_and_calculate(cycles=1)
        
        print(f"\n{scenario['name']}:")
        print(f"  Toplam Aktif Güç: {results['P_total']:.2f} W")
        print(f"  Toplam Reaktif Güç: {results['Q_total']:.2f} VAR")
        print(f"  Toplam Görünür Güç: {results['S_total']:.2f} VA")
        print(f"  Güç Faktörü: {results['pf_total']:.3f}")


if __name__ == "__main__":
    # Tüm örnekleri çalıştır
    example_1_balanced_load_30deg()
    example_2_unity_power_factor()
    example_3_lagging_power_factor_45deg()
    example_4_high_current()
    example_5_60hz_system()
    example_6_low_power_factor()
    compare_multiple_scenarios()
    
    print("\n" + "="*70)
    print("Tüm örnekler tamamlandı!")
    print("="*70 + "\n")
