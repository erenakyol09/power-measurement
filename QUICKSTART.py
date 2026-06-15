#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HIZLI BAŞLANGIÇ GUİDÜ
QUICK START GUIDE

3-Fazlı Sistem Güç Hesaplama Simülatörünü kullanmaya başlayın.
Get started with the Three-Phase Power Measurement Simulator.
"""

# ============================================================================
# ADIM 1: MODÜLÜ İMPORT ET
# STEP 1: IMPORT THE MODULE
# ============================================================================

from three_phase_power_simulator import ThreePhaseADCSimulator, print_results, plot_waveforms

print("\n" + "="*70)
print("HIZLI BAŞLANGIÇ - 5 DAKİKADA BAŞLAYIN")
print("QUICK START - GET STARTED IN 5 MINUTES")
print("="*70)

# ============================================================================
# ADIM 2: TEMEL KULLANİM
# STEP 2: BASIC USAGE
# ============================================================================

print("\n1. Temel Simülatör Oluştur / Create Basic Simulator")
print("-" * 70)

# Simülatörü oluştur
simulator = ThreePhaseADCSimulator(
    sampling_rate=10000,   # ADC örnekleme hızı
    frequency=50,          # 50 Hz shebeke frekansı
    voltage_peak=325,      # 230V RMS × √2
    current_peak=14.1,     # 10A RMS × √2
    phase_shift=30         # 30° faz farkı
)

print("✓ Simülatör oluşturuldu")
print(f"  - Örnekleme: {simulator.sampling_rate} Hz")
print(f"  - Frekans: {simulator.frequency} Hz")
print(f"  - Voltaj: {simulator.voltage_peak:.1f} V (tepe)")
print(f"  - Akım: {simulator.current_peak:.1f} A (tepe)")

# ============================================================================
# ADIM 3: SIMÜLASYONU ÇALIŞTIR
# STEP 3: RUN SIMULATION
# ============================================================================

print("\n2. Simülasyonu Çalıştır / Run Simulation")
print("-" * 70)

results = simulator.simulate_and_calculate(cycles=5)
print("✓ Simülasyon tamamlandı (5 periyod)")

# ============================================================================
# ADIM 4: SONUÇLARI GÖRÜNTÜLE
# STEP 4: VIEW RESULTS
# ============================================================================

print("\n3. Sonuçları Görüntüle / View Results")
print("-" * 70)

print(f"""
RMS DEĞERLERİ:
  Ortalama Voltaj: {simulator.calculate_rms(results['voltage_waveform']).mean():.2f} V
  Ortalama Akım:   {simulator.calculate_rms(results['current_waveform']).mean():.2f} A

GÜÇ HESAPLAMASI:
  Aktif Güç (P):      {results['P_total']:.2f} W
  Reaktif Güç (Q):    {results['Q_total']:.2f} VAR
  Görünür Güç (S):    {results['S_total']:.2f} VA
  Güç Faktörü:        {results['pf_total']:.3f}
""")

# ============================================================================
# ADIM 5: PARAMETRELERI DEĞIŞTIR
# STEP 5: MODIFY PARAMETERS
# ============================================================================

print("\n4. Farklı Parametrelerle Dene / Try Different Parameters")
print("-" * 70)

# Örnek: Yüksek akım durumu
print("\nÖrnek: Yüksek Akım (20A RMS)")

simulator2 = ThreePhaseADCSimulator(
    sampling_rate=10000,
    frequency=50,
    voltage_peak=325,
    current_peak=28.3,  # 20A RMS × √2
    phase_shift=20
)

results2 = simulator2.simulate_and_calculate(cycles=1)

print(f"""
  Akım: 20.0 A RMS
  Faz Farkı: 20°
  
  Sonuçlar:
  - Aktif Güç: {results2['P_total']:.0f} W
  - Güç Faktörü: {results2['pf_total']:.3f}
""")

# ============================================================================
# ADIM 6: ADC DEĞERLERİNİ DOĞRUDAN KULLAN
# STEP 6: USE ADC VALUES DIRECTLY
# ============================================================================

print("\n5. ADC Değerlerini Doğrudan Kullan / Use ADC Values Directly")
print("-" * 70)

# ADC değerleri üret
time, voltage_adc, current_adc = simulator.generate_adc_values(cycles=1)

print(f"ADC Değerleri oluşturuldu:")
print(f"  Zaman noktaları: {len(time)} örnek")
print(f"  Voltaj şekli: {voltage_adc.shape}")
print(f"  Akım şekli: {current_adc.shape}")
print(f"  İlk 5 voltaj örneği (Faz A): {voltage_adc[0, :5]}")

# ============================================================================
# KULLANIŞLI KAVRAMLAr
# USEFUL CONCEPTS
# ============================================================================

print("\n" + "="*70)
print("TEMEL KAVRAMLAR / KEY CONCEPTS")
print("="*70)

concepts = """
1. RMS (Root Mean Square) / Kök Ortalama Kare
   - AC sinyalinin DC'ye eşdeğer değeri
   - Tepe değeri: V_RMS × √2
   - 230V RMS = 325V tepe

2. Aktif Güç (P) - Watt
   - Gerçekten harcanan güç
   - P = V_RMS × I_RMS × cos(φ)

3. Reaktif Güç (Q) - VAR
   - "Boşa giden" güç (endüktörlerde/kapasitörlerde)
   - Q = V_RMS × I_RMS × sin(φ)

4. Görünür Güç (S) - VA
   - Toplam güç
   - S = V_RMS × I_RMS
   - S² = P² + Q²

5. Güç Faktörü (PF) - Power Factor
   - P / S = cos(φ) oranı
   - 0 ile 1 arasında
   - 1.0 = mükemmel (dirençsel)
   - 0.866 = 30° faz farkı
   - 0.707 = 45° faz farkı

6. Faz Farkı (Phase Shift)
   - Voltaj ve akım arasındaki açı farkı
   - Endüktif yükler: akım gecikmeli (pozitif faz farkı)
   - Kapasitif yükler: akım ilerlemeli (negatif faz farkı)
"""

print(concepts)

# ============================================================================
# İLK ADIMLAR
# FIRST STEPS
# ============================================================================

print("\n" + "="*70)
print("SONRAKI ADIMLAR / NEXT STEPS")
print("="*70)

next_steps = """
1. Diğer örnekleri çalıştır:
   $ python3 examples.py

2. Gelişmiş analizleri çalıştır:
   $ python3 advanced_analysis.py

3. README.md'yi oku:
   - Tüm parametre açıklamaları
   - Matematiksel formüller
   - İleri özellikleri

4. Kodu özelleştir:
   - ThreePhaseADCSimulator sınıfını genişlet
   - Yeni analiz fonksiyonları ekle
   - Gerçek ADC verilerini kullan

5. Uygulamalarını geliştir:
   - Güç faktörü düzeltme devreleri
   - Enerji kalitesi analizi
   - Elektrik enerjisi modellemesi
"""

print(next_steps)

# ============================================================================
# HATA AYIKLAMA
# TROUBLESHOOTING
# ============================================================================

print("\n" + "="*70)
print("YAYGÍN SORUNLAR VE ÇÖZÜMLERI / COMMON ISSUES")
print("="*70)

troubleshooting = """
Q: ModuleNotFoundError: No module named 'numpy'
A: pip3 install numpy matplotlib

Q: Grafik gösterilmiyor
A: Bu normaldir, grafik PNG olarak kaydediliyor. Dosya konumunu kontrol et.

Q: ADC değerleri anormal görünüyor
A: Sampling_rate'i kontrol et. En az 20× şebeke frekansında olmalı.

Q: Güç faktörü hatalı görünüyor
A: Phase_shift parametresini kontrol et (derece cinsi)
   - 0° = PF 1.0
   - 30° = PF 0.866
   - 45° = PF 0.707

Q: Yüksek harmonik bozulma
A: Şu anda THD hesaplaması yoktur. Gelecek versiyonda eklenecek.
"""

print(troubleshooting)

print("\n" + "="*70)
print("✓ HIZLI BAŞLANGIÇ TESLİM EDİLDİ")
print("✓ QUICK START DELIVERED")
print("="*70 + "\n")

print("""
İletişim / Contact:
Email: eren.akyol@gmail.com

Faydalı Kaynaklar / Useful Resources:
- IEC 61000-4-30: Power Quality Measurement
- IEEE 1459-2010: Definitions for Reactive Power
- Python NumPy Docs: https://numpy.org/doc/
""")
