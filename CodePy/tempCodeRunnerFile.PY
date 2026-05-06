import serial
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal

# --- CẤU HÌNH ---
PORT = 'COM6'           # Sửa cổng COM của Nhật tại đây
BAUD = 2000000          
SAMPLE_RATE = 20000     # Tốc độ lấy mẫu thực tế ước tính
CARRIER_FREQ = 38000
NUM_BITS = 32

def main():
    try:
        ser = serial.Serial(PORT, BAUD, timeout=1)
        print(f"Dang doc du lieu tu ESP32-C3 trên {PORT}...")
        
        raw_adc = []
        is_reading = False
        
        while True:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line == "START":
                is_reading = True
                raw_adc = []
                continue
            if line == "END": break
            if is_reading and line.isdigit():
                raw_adc.append(int(line))
        
        ser.close()
        if not raw_adc: 
            print("Khong co du lieu!")
            return

        # --- 1. CHUẨN HÓA DỮ LIỆU GỐC ---
        y_raw = np.array(raw_adc)
        # Đảo cực TSOP (Active Low) để Bit 1 nhô lên cao
        y_norm = (np.max(y_raw) - y_raw) / (np.ptp(y_raw) + 1e-9)
        
        total_samples = len(y_norm)
        t = np.linspace(0, total_samples / SAMPLE_RATE, total_samples)
        t_ms = t * 1000

        # --- 2. LỌC THÔNG DẢI (BANDPASS FILTER) ---
        # Thiết lập dải thông an toàn quanh tần số 38kHz (mô phỏng xử lý)
        nyq = SAMPLE_RATE / 2
        low_cut = min(0.3 * nyq, 5000) / nyq
        high_cut = min(0.8 * nyq, 8000) / nyq
        b_bp, a_bp = signal.butter(4, [low_cut, high_cut], btype='band')
        filtered = signal.filtfilt(b_bp, a_bp, y_norm)

        # --- 3. ĐƯỜNG BAO (ENVELOPE) & KHÔI PHỤC BIT ---
        # Tách biên bao bằng trị tuyệt đối và lọc thông thấp
        envelope = np.abs(filtered)
        b_lp, a_lp = signal.butter(4, 0.1, btype='low')
        envelope = signal.filtfilt(b_lp, a_lp, envelope)
        
        # Chuẩn hóa lại envelope để vẽ cho đẹp
        envelope = envelope / (np.max(envelope) + 1e-9)
        
        # Chia mẫu để lấy bit
        spb = total_samples // NUM_BITS
        recovered = np.zeros(NUM_BITS)
        for i in range(NUM_BITS):
            seg = envelope[i*spb : (i+1)*spb]
            if len(seg) > 0 and np.mean(seg) > 0.4: # Ngưỡng 0.4
                recovered[i] = 1
        
        # Tạo mảng bậc thang để vẽ bit
        rec_stair = np.repeat(recovered, spb)

        # --- ĐỒNG BỘ KÍCH THƯỚC (FIX LỖI SHAPE) ---
        min_len = min(len(t_ms), len(y_norm), len(filtered), len(envelope), len(rec_stair))
        t_ms, y_norm = t_ms[:min_len], y_norm[:min_len]
        filtered, envelope, rec_stair = filtered[:min_len], envelope[:min_len], rec_stair[:min_len]

        # --- VẼ 3 ĐỒ THỊ THEO YÊU CẦU ---
        plt.figure(figsize=(12, 10))

        # Đồ thị 1: Tín hiệu tia hồng ngoại vào
        plt.subplot(3, 1, 1)
        plt.plot(t_ms, y_norm, color='red', linewidth=0.7)
        plt.title("1. Tín hiệu hồng ngoại thô vào (Raw Signal from ESP32-C3)")
        plt.ylabel("Biên độ")
        plt.grid(True, linestyle='--', alpha=0.6)

        # Đồ thị 2: Sau lọc thông dải
        plt.subplot(3, 1, 2)
        plt.plot(t_ms, filtered, color='blue', linewidth=0.7)
        plt.title("2. Sau lọc thông dải (Bandpass Filtered)")
        plt.ylabel("Biên độ")
        plt.grid(True, linestyle='--', alpha=0.6)

        # Đồ thị 3: Khôi phục và Biên bao
        plt.subplot(3, 1, 3)
        plt.plot(t_ms, envelope, color='magenta', label="Đường bao (Envelope)", linewidth=2)
        plt.plot(t_ms, rec_stair, color='black', label="Bit khôi phục (Recovered Bits)", linewidth=1.5)
        plt.title("3. Đường bao biên và Khôi phục tín hiệu số")
        plt.xlabel("Thời gian (ms)")
        plt.ylabel("Mức Logic")
        plt.legend(loc='upper right')
        plt.grid(True, linestyle='--', alpha=0.6)

        plt.tight_layout()
        plt.show()

    except Exception as e:
        print(f"Loi roi Nhat oi: {e}")

if __name__ == "__main__":
    main()