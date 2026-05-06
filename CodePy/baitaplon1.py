import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import cheby1, lfilter, butter

# --- CẤU HÌNH THÔNG SỐ ---
fs = 200000          # Tần số lấy mẫu (200kHz để thấy rõ sóng 38kHz)
f_carrier = 38000    # Tần số sóng mang IR (38kHz)
bit_rate = 1000      # Tốc độ bit (1ms mỗi bit)
bits = np.array([1, 0, 1, 1, 0, 1]) # Mã lệnh nhị phân mẫu

# 1. MÔ PHỎNG TÍN HIỆU XUNG VUÔNG ĐIỀU CHẾ (MODULATION)
samples_per_bit = int(fs / bit_rate)
t = np.linspace(0, len(bits)/bit_rate, len(bits)*samples_per_bit, endpoint=False)
modulated_signal = np.zeros_like(t)

for i, bit in enumerate(bits):
    if bit == 1:
        # Nếu bit là 1: Có sóng mang 38kHz
        start = i * samples_per_bit
        end = (i + 1) * samples_per_bit
        t_segment = t[start:end]
        modulated_signal[start:end] = np.sin(2 * np.pi * f_carrier * t_segment)

# Giả lập tín hiệu nhận được có nhiễu môi trường (nhiễu trắng + nhiễu tần số thấp)
noise = 0.5 * np.random.normal(0, 1, len(t))
received_signal = modulated_signal + noise

# 2. THIẾT KẾ BỘ LỌC IIR BANDPASS (CHEBYSHEV TYPE I)
# Yêu cầu: Dùng cheby1 để tách dải tần quanh 38kHz
low_cut = 35000
high_cut = 41000
order = 4      # Bậc của bộ lọc
ripple = 1     # Độ gợn dải thông (dB)

b_band, a_band = cheby1(order, ripple, [low_cut, high_cut], btype='bandpass', fs=fs)
filtered_signal = lfilter(b_band, a_band, received_signal)

# 3. THUẬT TOÁN TÁCH BIÊN BAO (ENVELOPE DETECTION)
# Bước 1: Sử dụng hàm abs (Chỉnh lưu toàn kỳ)
rectified_signal = np.abs(filtered_signal)

# Bước 2: Kết hợp lọc thông thấp để lấy biên bao (Envelope)
# Tần số cắt lọc thông thấp khoảng 2000Hz để giữ dạng xung bit
b_low, a_low = butter(4, 2000, btype='low', fs=fs)
envelope = lfilter(b_low, a_low, rectified_signal)

# --- HIỂN THỊ KẾT QUẢ ---
plt.figure(figsize=(12, 10))

plt.subplot(4, 1, 1)
plt.plot(t, received_signal, color='gray', alpha=0.7)
plt.title("1. Tín hiệu nhận được (Gồm nhiễu môi trường)")
plt.grid(True)

plt.subplot(4, 1, 2)
plt.plot(t, filtered_signal, color='blue')
plt.title("2. Sau bộ lọc IIR Bandpass (Chebyshev Type I 38kHz)")
plt.grid(True)

plt.subplot(4, 1, 3)
plt.plot(t, rectified_signal, color='orange')
plt.title("3. Sau khi dùng hàm abs() (Chỉnh lưu)")
plt.grid(True)

plt.subplot(4, 1, 4)
plt.plot(t, envelope, color='red', linewidth=2)
plt.title("4. Biên bao cuối cùng (Khôi phục mã nhị phân)")
plt.xlabel("Thời gian (s)")
plt.grid(True)

plt.tight_layout()
plt.show()