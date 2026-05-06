import serial
import time
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal

# ================== CẤU HÌNH ==================
PORT = 'COM11'         
BAUD = 115200          
SAMPLE_RATE = 100000   
CARRIER_FREQ = 38000   
NUM_BITS = 32          
RP_VALUE = 0.5         

# =================================================
# =============== HÀM CHÍNH ========================
# =================================================
def main():
    try:
        # ===== 1. MỞ SERIAL (FIX LỖI RESET ESP) =====
        ser = serial.Serial()
        ser.port = PORT
        ser.baudrate = BAUD
        ser.dtr = False # NGĂN PYTHON RESET ESP8266
        ser.rts = False # NGĂN PYTHON RESET ESP8266
        ser.open()
        
        print(f"Đã mở {PORT}. Đang chờ ESP8266 quét và gửi dữ liệu (vui lòng đợi 3s)...")

        raw_adc = []
        is_reading = False

        # ===== 2. ĐỌC DATA =====
        while True:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            
            if line == "START":
                is_reading = True
                raw_adc = []
                print("Đang nhận dữ liệu...")
                continue
            if line == "END":
                print("Đã nhận xong, chuẩn bị vẽ đồ thị!")
                break
            if is_reading and line.isdigit():
                raw_adc.append(int(line))

        ser.close()

        if len(raw_adc) < 1000:
            print("Lỗi: Không nhận đủ dữ liệu! Hãy rút cáp cắm lại hoặc nạp lại code.")
            return

        # =================================================
        # =============== 3. BASEBAND ======================
        # =================================================
        y_raw = np.array(raw_adc)
        
        # ESP8266 gửi số 0 và 1, nhân lên 1023 để code cũ của mày chạy mượt
        if np.max(y_raw) <= 1:
            y_raw = y_raw * 1023 
            
        inverted = np.max(y_raw) - y_raw
        threshold = np.ptp(y_raw) * 0.6
        baseband = (inverted > threshold).astype(float)
        
        total_samples = len(baseband)
        t = np.linspace(0, total_samples / SAMPLE_RATE, total_samples)
        t_ms = t * 1000  

        # =================================================
        # =============== 4. TẠO SÓNG MANG =================
        # =================================================
        carrier = np.sin(2 * np.pi * CARRIER_FREQ * t)
        modulated = baseband * carrier
        noise = 0.01 * np.random.normal(0, 1, total_samples)
        noisy = modulated + noise

        # =================================================
        # =============== 5. BANDPASS (CHEBY1) =============
        # =================================================
        nyq = SAMPLE_RATE / 2
        low = (CARRIER_FREQ - 2000) / nyq
        high = (CARRIER_FREQ + 2000) / nyq

        b_bp, a_bp = signal.cheby1(4, RP_VALUE, [low, high], btype='band')
        filtered = signal.filtfilt(b_bp, a_bp, noisy)

        # =================================================
        # =============== 6. ENVELOPE (CHEBY1 LP) ==========
        # =================================================
        envelope = np.abs(filtered)
        b_lp, a_lp = signal.cheby1(4, RP_VALUE, 2000 / nyq, btype='low')
        envelope = signal.filtfilt(b_lp, a_lp, envelope)

        if np.max(envelope) > 0:
            envelope = envelope / np.max(envelope)

        # =================================================
        # =============== 7. KHÔI PHỤC BIT =================
        # =================================================
        spb = total_samples // NUM_BITS
        recovered = np.zeros(NUM_BITS)

        for i in range(NUM_BITS):
            start = i * spb
            end = (i + 1) * spb
            segment = envelope[start:end]
            if len(segment) > 0 and np.mean(segment) > 0.5:
                recovered[i] = 1

        rec_stair = np.repeat(recovered, spb)

        # =================================================
        # =============== 8. CẮT CHO ĐỀU ===================
        # =================================================
        min_len = min(len(t_ms), len(baseband), len(filtered),
                      len(envelope), len(rec_stair))

        t_ms = t_ms[:min_len]
        baseband = baseband[:min_len]
        filtered = filtered[:min_len]
        envelope = envelope[:min_len]
        rec_stair = rec_stair[:min_len]

        # =================================================
        # =============== 9. VẼ ĐỒ THỊ =====================
        # =================================================
        plt.figure(figsize=(12, 10))

        plt.subplot(3, 1, 1)
        plt.plot(t_ms, baseband)
        plt.title("1. Baseband (Xung vuông thu từ D2 ESP8266)")
        plt.ylim(-0.1, 1.1)
        plt.grid(True)

        plt.subplot(3, 1, 2)
        plt.plot(t_ms, filtered)
        plt.title(f"2. Mô phỏng Sóng mang + Nhiễu sau lọc Bandpass ({RP_VALUE}dB ripple)")
        plt.grid(True)

        plt.subplot(3, 1, 3)
        plt.plot(t_ms, envelope, label="Envelope (Cheby1 LP)")
        plt.plot(t_ms, rec_stair, label="Recovered bits")
        plt.title("3. Tách biên bao & khôi phục bit")
        plt.ylim(-0.1, 1.2)
        plt.legend()
        plt.grid(True)

        plt.tight_layout()
        plt.show()

    except Exception as e:
        print("Lỗi:", e)

if __name__ == "__main__":
    main()