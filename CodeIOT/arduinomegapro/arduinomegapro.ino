#include <SPI.h>
#include <MFRC522.h>

// Định nghĩa chân cho Arduino Mega
#define RST_PIN         5          
#define SS_PIN          53         

MFRC522 mfrc522(SS_PIN, RST_PIN);  // Tạo đối tượng MFRC522

void setup() {
  Serial.begin(9600);		// Khởi tạo Serial ở tốc độ 9600
  while (!Serial);		    // Đợi Serial sẵn sàng (cho các dòng Mega/Leonardo)
  SPI.begin();			    // Khởi tạo SPI bus
  mfrc522.PCD_Init();		// Khởi tạo MFRC522
  
  // Kiểm tra xem module có phản hồi không
  byte v = mfrc522.PCD_ReadRegister(mfrc522.VersionReg);
  Serial.println(F("--- KIEM TRA KET NOI RC522 ---"));
  Serial.print(F("Phien ban phan mem: 0x"));
  Serial.println(v, HEX);
  
  if (v == 0x00 || v == 0xFF) {
    Serial.println(F("LOI: Khong tim thay module RC522. Hay kiem tra lai day cam!"));
  } else {
    Serial.println(F("KET NOI OK! Hay dua the lai gan..."));
  }
}

void loop() {
  // Kiem tra co the moi khong
  if ( ! mfrc522.PICC_IsNewCardPresent()) {
    return;
  }

  // Doc ID cua the
  if ( ! mfrc522.PICC_ReadCardSerial()) {
    return;
  }

  // In UID ra Monitor
  Serial.print(F("UID cua the la: "));
  for (byte i = 0; i < mfrc522.uid.size; i++) {
    Serial.print(mfrc522.uid.uidByte[i] < 0x10 ? " 0" : " ");
    Serial.print(mfrc522.uid.uidByte[i], HEX);
  }
  Serial.println();

  // Dung doc de cho lan tiep theo
  mfrc522.PICC_HaltA();
  mfrc522.PCD_StopCrypto1();
}