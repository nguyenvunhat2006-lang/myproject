import numpy as np
import matplotlib.pyplot as plt
from scipy import signal

# ===== THÔNG SỐ =====
SAMPLE_RATE = 1_000_000
CARRIER_FREQ = 38_000
BIT_DURATION = 0.001
NUM_BITS = 32

# --- HÀM VẼ Z-PLANE (Bổ sung theo yêu cầu) ---
def plot_zplane(b, a, title="Z-Plane (Pole-Zero Map)"):
    """
    Vẽ mặt phẳng Z để kiểm tra tính ổn định của bộ lọc.
    """
    # Tính toán cực (poles) và không điểm (zeros)
    zeros, poles, gain = signal.tf2zpk(b, a)
    
    plt.figure(figsize=(6, 6))
    
    # Vẽ vòng tròn đơn vị (Unit Circle)
    unit_circle = plt.Circle((0,0), 1, color='black', fill=False, linestyle='--', alpha=0.5)
    plt.gca().add_patch(unit_circle)
    
    # Vẽ các điểm Zeros (o) và Poles (x)
    plt.scatter(np.real(zeros), np.imag(zeros), s=50, marker='o', facecolors='none', edgecolors='blue', label='Zeros')
    plt.scatter(np.real(poles), np.imag(poles), s=50, marker='x', color='red', label='Poles')
    
    plt.axhline(0, color='black', lw=1)
    plt.axvline(0, color='black', lw=1)
    plt.title(title)
    plt.xlabel('Real')
    plt.ylabel('Imaginary')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Kiểm tra tính ổn định
    is_stable = np.all(np.abs(poles) < 1)
    status_text = "Hệ thống ỔN ĐỊNH" if is_stable else "Hệ thống KHÔNG ỔN ĐỊNH"
    plt.text(-0.9, -1.2, status_text, fontsize=12, fontweight='bold', 
             color='green' if is_stable else 'red', bbox=dict(facecolor='white', alpha=0.5))
    
    plt.tight_layout()

# ===== 1. TẠO BIT =====
def generate_binary_sequence(num_bits):
    return np.random.randint(0, 2, num_bits)

# ===== 2. ĐIỀU CHẾ OOK =====
def modulate_signal(binary_data, sample_rate, carrier_freq, bit_duration):
    samples_per_bit = int(sample_rate * bit_duration)
    total_samples = len(binary_data) * samples_per_bit
    t = np.linspace(0, total_samples / sample_rate, total_samples, endpoint=False)
    
    carrier = np.sin(2 * np.pi * carrier_freq * t)
    baseband = np.repeat(binary_data, samples_per_bit)
    modulated = baseband * carrier
    
    return t, baseband, carrier, modulated

# ===== 3. THÊM NHIỄU =====
def add_noise(signal_in, snr_db=8):
    signal_power = np.mean(signal_in**2)
    noise_power = signal_power / (10**(snr_db/10))
    awgn = np.random.normal(0, np.sqrt(noise_power), len(signal_in))
    
    t = np.linspace(0, len(signal_in)/SAMPLE_RATE, len(signal_in))
    low_freq_noise = 0.3 * (0.5*np.sin(2*np.pi*50*t) + 0.3*np.sin(2*np.pi*120*t))
    
    return signal_in + awgn + low_freq_noise

# ===== 4. BANDPASS (Bộ lọc IIR) =====
def design_bandpass(fc, bw, fs):
    nyq = fs / 2
    low = (fc - bw/2) / nyq
    high = (fc + bw/2) / nyq
    # Dùng Chebyshev Type I (IIR Filter)
    b, a = signal.cheby1(4, 1, [low, high], btype='band')
    return b, a

# ===== 5. ENVELOPE (Bộ lọc IIR) =====
def envelope_detector(sig):
    rectified = np.abs(sig)
    nyq = SAMPLE_RATE / 2
    cutoff = 5000 / nyq
    # Dùng Chebyshev Type I (IIR Filter)
    b, a = signal.cheby1(4, 0.5, cutoff, btype='low')
    env = signal.filtfilt(b, a, rectified)
    threshold = np.max(env) * 0.5
    return env, threshold, b, a

# ===== 6. RECOVER =====
def recover_bits(envelope, threshold, num_bits, samples_per_bit):
    bits = np.zeros(num_bits, dtype=int)
    for i in range(num_bits):
        seg = envelope[i*samples_per_bit:(i+1)*samples_per_bit]
        if np.mean(seg) > threshold:
            bits[i] = 1
    return bits

# ===== 7. PLOT RESULTS =====
def plot_results(t, baseband, carrier, modulated, noisy, filtered, envelope, recovered, spb):
    t_ms = t * 1000
    plt.figure(figsize=(12, 14))
    
    plt.subplot(6,1,1); plt.plot(t_ms, baseband, color='blue'); plt.title("1. Tín hiệu gốc (Baseband)")
    plt.subplot(6,1,2); plt.plot(t_ms, carrier, color='orange'); plt.title("2. Sóng mang 38kHz")
    plt.subplot(6,1,3); plt.plot(t_ms, modulated, color='green'); plt.title("3. Tín hiệu OOK điều chế")
    plt.subplot(6,1,4); plt.plot(t_ms, noisy, color='red'); plt.title("4. Tín hiệu nhận (Có nhiễu)")
    plt.subplot(6,1,5); plt.plot(t_ms, filtered, color='blue'); plt.title("5. Sau lọc Bandpass (IIR)")
    
    plt.subplot(6,1,6)
    plt.plot(t_ms, envelope, color='magenta', label="Envelope")
    rec = np.repeat(recovered, spb)
    plt.plot(t_ms, rec*np.max(envelope), color='black', label="Recovered bits")
    plt.title("6. Tách biên bao & Khôi phục dữ liệu"); plt.legend()
    
    plt.tight_layout()
    plt.show()

# ===== MAIN =====
def main():
    print("=== DSP IR OOK 38kHz với kiểm tra ổn định Z-Plane ===")
    
    bits = generate_binary_sequence(NUM_BITS)
    t, baseband, carrier, modulated = modulate_signal(bits, SAMPLE_RATE, CARRIER_FREQ, BIT_DURATION)
    noisy = add_noise(modulated)

    # Thiết kế lọc Bandpass và vẽ Pole-Zero Map
    b_bp, a_bp = design_bandpass(CARRIER_FREQ, 6000, SAMPLE_RATE)
    plot_zplane(b_bp, a_bp, "Pole-Zero Map: Bandpass Filter (IIR)")
    
    filtered = signal.filtfilt(b_bp, a_bp, noisy)

    # Thiết kế lọc Lowpass (Envelope) và vẽ Pole-Zero Map
    envelope, threshold, b_lp, a_lp = envelope_detector(filtered)
    plot_zplane(b_lp, a_lp, "Pole-Zero Map: Lowpass Filter (Envelope)")

    spb = int(SAMPLE_RATE * BIT_DURATION)
    recovered = recover_bits(envelope, threshold, NUM_BITS, spb)

    print(f"BER: {np.mean(bits != recovered) * 100:.2f}%")
    
    plot_results(t, baseband, carrier, modulated, noisy, filtered, envelope, recovered, spb)

if __name__ == "__main__":
    main()