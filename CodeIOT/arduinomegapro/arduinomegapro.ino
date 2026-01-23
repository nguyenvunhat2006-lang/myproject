#include <SPI.h>
#include <MFRC522.h>
#include <Keypad.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SH110X.h>
#include <AccelStepper.h> 

/* ===== OLED ===== */
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
Adafruit_SH1106G display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

/* ===== STEP MOTOR (AccelStepper) ===== */
#define IN1 8
#define IN2 9
#define IN3 10
#define IN4 11

// Khai báo số bước cho 1 vòng quay ở chế độ Half-step (mịn nhất)
// Động cơ 28BYJ-48 chuẩn thường là 4096 bước/vòng
const float BUOC_1_VONG = 4096.0; 

AccelStepper stepper(AccelStepper::HALF4WIRE, IN1, IN3, IN2, IN4);

/* ===== RFID ===== */
#define SS_PIN 53
#define RST_PIN 5
MFRC522 rfid(SS_PIN, RST_PIN);
byte UID_OK[] = {0x4A, 0x1E, 0x09, 0x02};

/* ===== KEYPAD ===== */
const byte ROWS = 4, COLS = 3;
char keys[ROWS][COLS] = {
  {'1','2','3'},
  {'4','5','6'},
  {'7','8','9'},
  {'*','0','#'}
};
byte rowPins[ROWS] = {22, 24, 26, 28};
byte colPins[COLS] = {30, 32, 34};
Keypad keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

/* ===== BIẾN ===== */
bool cuaMo = false;
bool theDangCham = false;
String pass = "1234";
String input = "";
String dong3 = "SAN SANG"; 

/* ===== HÀM OLED ===== */
void inGiua(String text, int y, int size) {
  int w = text.length() * 6 * size;
  int x = (SCREEN_WIDTH - w) / 2;
  if (x < 0) x = 0;
  display.setTextSize(size);
  display.setTextColor(SH110X_WHITE);
  display.setCursor(x, y);
  display.println(text);
}

void capNhatOLED() {
  display.clearDisplay();
  inGiua("TRANG THAI CUA DEN", 0, 1);
  inGiua(cuaMo ? "MO" : "DONG", 20, 2);
  inGiua(dong3, 52, 1); 
  display.display();
}

/* ===== KIỂM TRA UID ===== */
bool uidDung() {
  for (byte i = 0; i < 4; i++)
    if (rfid.uid.uidByte[i] != UID_OK[i]) return false;
  return true;
}

/* ===== GỬI UART ===== */
void guiTrangThai() {
  if (cuaMo) {
    Serial1.println("OPEN");
    Serial.println(">>> SEND UART: OPEN");
  } else {
    Serial1.println("CLOSE");
    Serial.println(">>> SEND UART: CLOSE");
  }
  capNhatOLED();
}

/* ===== QUAY ĐỘNG CƠ 4 VÒNG ===== */
void moCua() {
  Serial.println("DANG MO CUA...");
  
  // Quay 4 vòng theo chiều dương
  stepper.move(BUOC_1_VONG * 1); 
  
  // Chạy động cơ đến vị trí đích (Hàm này sẽ dừng chương trình cho đến khi quay xong)
  stepper.runToPosition(); 
  
  // Ngắt điện cuộn dây để không nóng và tiết kiệm điện
  stepper.disableOutputs(); 
  
  cuaMo = true;
  guiTrangThai();
  Serial.println("DA MO XONG");
}

void dongCua() {
  Serial.println("DANG DONG CUA...");
  
  // Quay 4 vòng theo chiều ngược lại
  stepper.move(-BUOC_1_VONG * 1);
  
  stepper.runToPosition();
  stepper.disableOutputs(); 
  
  cuaMo = false;
  guiTrangThai();
  Serial.println("DA DONG XONG");
}

void setup() {
  Serial.begin(115200);
  Serial1.begin(9600);
  
  // --- CẤU HÌNH ĐỂ CHẠY ÊM ---
  // Tốc độ 1000 là an toàn cho motor 28BYJ-48 (cao hơn dễ bị trượt/kêu)
  stepper.setMaxSpeed(1000.0);      
  // Gia tốc thấp (200) giúp khởi động từ từ, rất êm
  stepper.setAcceleration(200.0);  
  
  SPI.begin();
  rfid.PCD_Init();

  Wire.begin();
  display.begin(0x3C, true);

  capNhatOLED();
  Serial.println("SYSTEM READY");
}

void loop() {
  /* ===== UART ===== */
  if (Serial1.available()) {
    String cmd = Serial1.readStringUntil('\n');
    cmd.trim();
    
    if (cmd == "OPEN" && !cuaMo) {
       dong3 = "LENH UART"; 
       moCua();
    } 
    else if (cmd == "CLOSE" && cuaMo) {
       dong3 = "LENH UART";
       dongCua();
    }
  }

  /* ===== RFID ===== */
  bool coThe = rfid.PICC_IsNewCardPresent();

  if (coThe && !theDangCham) {
    theDangCham = true;

    if (rfid.PICC_ReadCardSerial()) {
      if (uidDung()) {
        dong3 = "CHUAN RFID"; 
        capNhatOLED();        
        
        if (cuaMo) dongCua();
        else moCua();
        
        Serial.println("RFID OK");
      } else {
        dong3 = "THE SAI";
        capNhatOLED();
        Serial.println("RFID SAI");
      }
      rfid.PICC_HaltA();
      rfid.PCD_StopCrypto1();
    }
  }
  if (!coThe) theDangCham = false;

  /* ===== KEYPAD ===== */
  char key = keypad.getKey();
  if (key) {
    if (key == '*') {
      if (input.length() > 0) input.remove(input.length() - 1);
      dong3 = "PASS: " + input;
      capNhatOLED();
    } 
    else if (key == '#') {
      if (input == pass) {
        dong3 = "PASS: " + input + " OK"; 
        capNhatOLED();
        moCua();
      }
      else {
        dong3 = "PASS SAI";
        capNhatOLED();
      }
      input = "";
    } 
    else {
      input += key;
      dong3 = "PASS: " + input; 
      capNhatOLED();
      
      if (input.endsWith("00")) {
        dong3 = "LENH DONG";
        dongCua();
        input = "";
      }
    }
  }
}