#include <WiFi.h>
#include <WebServer.h>
#include "DHT.h"

// ========================== CẤU HÌNH WIFI ==========================
const char* ssid = "Hai Phan";      
const char* password = "mmmmmmmmn";  

// ========================== CẢM BIẾN ==========================
#define DHTPIN 23       
#define DHTTYPE DHT11          
DHT dht(DHTPIN, DHTTYPE);      
const int gasPin = 33;        


// ========================== RELAY + NÚT ==========================
const int relayPins[4] = {12, 14, 27, 26};  
const int buttonPins[4] = {4, 18,19 , 5};  
bool relayState[4] = {false, false, false, false}; 
bool relayActiveHigh = false; 
static bool lastButtonState[4] = {HIGH, HIGH, HIGH, HIGH};

// ========================== BIẾN TOÀN CỤC ==========================
float t = 0, h = 0;         
int gasValue = 0;            
unsigned long lastUpdate = 0; 

// ========================== WEBSERVER ==========================
WebServer server(80);      

// ========================== LED UART ==========================
#define RXD2 16
#define TXD2 17
#define LED_PIN 13
bool ledState = false;

// ========================== HTML GIAO DIỆN ==========================
const char htmlPage[] PROGMEM = R"rawliteral(
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ESP32 Environment Dashboard</title>
    <style>
      body {
        font-family: Arial;
        text-align: center;
        margin: 20px;
        background: #f4f4f9;
        color: #333;
      }
      h2 {
        color: #007bff;
      }
      .card {
        background: white;
        border-radius: 10px;
        box-shadow: 0 3px 6px rgba(0, 0, 0, 0.1);
        padding: 15px;
        margin: 15px auto;
        width: 90%;
        max-width: 450px;
      }
      .sensor-block {
        margin-bottom: 15px;
      }
      .value {
        font-size: 1.6em;
        font-weight: bold;
        margin: 5px 0;
        color: #2a6496;
      }
      .bar-container {
        width: 100%;
        background: #e9ecef;
        height: 22px;
        border-radius: 8px;
        margin-top: 5px;
      }
      .bar {
        height: 100%;
        width: 0%;
        border-radius: 8px;
        transition: width 0.3s ease;
        color: white;
        text-align: center;
        font-size: 0.8em;
        line-height: 22px;
      }
      .button-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 15px;
        margin-top: 15px;
      }
      button {
        font-size: 18px;
        padding: 10px;
        border-radius: 10px;
        border: none;
        cursor: pointer;
        transition: background 0.3s;
        width: 100%;
      }
      .on {
        background: #28a745;
        color: white;
      }
      .off {
        background: #dc3545;
        color: white;
      }
      footer {
        margin-top: 20px;
        font-size: 0.8em;
        color: #777;
      }
    </style>
  </head>
  <body>
    <h2>ESP32 Environment Dashboard</h2>

    <div class="card">
      <div class="sensor-block">
        <h3>Temperature</h3>
        <div id="temp" class="value">-- °C</div>
        <div class="bar-container">
          <div id="tempBar" class="bar" style="background: #dc3545"></div>
        </div>
        <p style="font-size: 0.8em"><span style="float: right">50°C</span></p>
      </div>

      <div class="sensor-block">
        <h3>Humidity</h3>
        <div id="hum" class="value">-- %</div>
        <div class="bar-container">
          <div id="humBar" class="bar" style="background: #007bff"></div>
        </div>
        <p style="font-size: 0.8em"><span style="float: right">100%</span></p>
      </div>

      <div class="sensor-block">
        <h3>Gas Concentration (0-4095)</h3>
        <div id="gas" class="value">--</div>
        <div class="bar-container">
          <div id="gasBar" class="bar" style="background: #28a745"></div>
        </div>
        <p style="font-size: 0.8em"><span style="float: right">4095</span></p>
      </div>
    </div>

    <div class="card">
      <h3>Relay Control</h3>
      <div class="button-grid">
        <button id="btn1" class="off" onclick="toggleRelay(1)">
          LED 1 (OFF)
        </button>
        <button id="btn2" class="off" onclick="toggleRelay(2)">
          LED 2 (OFF)
        </button>
        <button id="btn3" class="off" onclick="toggleRelay(3)">
          LED 3 (OFF)
        </button>
        <button id="btn4" class="off" onclick="toggleRelay(4)">
          LED 4 (OFF)
        </button>
      </div>
      <h3>UART LED Control</h3>
      <button id="uartBtn" class="off" onclick="toggleUARTLED()">
        UART LED (OFF)
      </button>
    </div>

    <footer>Auto-update every 2 seconds</footer>

    <script>
      const MAX_TEMP = 50;
      const MAX_HUM = 100;
      const MAX_GAS = 4095;

      function updateData() {
        fetch("/data")
          .then((res) => res.text())
          .then((txt) => {
            let v = txt.split(",");
            if (v.length < 8) return;
            const gas = Number(v[0]);
            const temp = Number(v[1]);
            const hum = Number(v[2]);
            const uartLed = Number(v[7]);

            document.getElementById("gas").innerText = gas;
            document.getElementById("temp").innerText = temp.toFixed(1) + " °C";
            document.getElementById("hum").innerText = hum.toFixed(1) + " %";

            document.getElementById("tempBar").style.width =
              (temp / MAX_TEMP) * 100 + "%";
            document.getElementById("humBar").style.width =
              (hum / MAX_HUM) * 100 + "%";
            document.getElementById("gasBar").style.width =
              (gas / MAX_GAS) * 100 + "%";

            for (let i = 0; i < 4; i++) {
              const btn = document.getElementById("btn" + (i + 1));
              if (v[3 + i] === "1") {
                btn.className = "on";
                btn.innerText = `LED ${i + 1} (ON)`;
              } else {
                btn.className = "off";
                btn.innerText = `LED ${i + 1} (OFF)`;
              }
            }

            const uartBtn = document.getElementById("uartBtn");
            if (uartLed === 1) {
              uartBtn.className = "on";
              uartBtn.innerText = "UART LED (ON)";
            } else {
              uartBtn.className = "off";
              uartBtn.innerText = "UART LED (OFF)";
            }
          })
          .catch((err) => console.log("Fetch error:", err));
      }

      function toggleRelay(id) {
        fetch("/toggle" + id)
          .then((res) => res.text())
          .then(() => updateData());
      }

      function toggleUARTLED() {
        fetch("/toggleUART")
          .then((res) => res.text())
          .then(() => updateData());
      }

      setInterval(updateData, 2000);
      updateData();
    </script>
  </body>
</html>

)rawliteral";

// ========================== HÀM XỬ LÝ RELAY ==========================
void setRelayState(int i, bool state) {
    relayState[i] = state;

    if (relayActiveHigh) {
        digitalWrite(relayPins[i], state ? HIGH : LOW);
    } else {
        digitalWrite(relayPins[i], state ? LOW : HIGH);
    }

    Serial.printf("Relay %d: %s\n", i + 1, state ? "ON" : "OFF");
}


// Hàm này chỉ làm nhiệm vụ bật/tắt Relay (Dùng cho cả Web và Nút cứng)
void toggleRelayLogic(int i) {
    relayState[i] = !relayState[i];
    setRelayState(i, relayState[i]);
}

// Hàm này xử lý khi nhận lệnh từ Web (Bật tắt xong thì gửi phản hồi về Web)
void handleWebToggle(int i) {
    toggleRelayLogic(i); 
    server.send(200, "text/plain", relayState[i] ? "1" : "0");
}

// ========================== HÀM XỬ LÝ UART LED ==========================
void handleToggleUARTLED() {
    ledState = !ledState;
    digitalWrite(LED_PIN, ledState?HIGH:LOW);
    server.send(200,"text/plain",ledState?"1":"0");
}

// ========================== XỬ LÝ SERVER ==========================
void handleRoot(){ server.send(200,"text/html",htmlPage); }

void handleData(){
    String data=String(gasValue)+","+String(t)+","+String(h);
    for(int i=0;i<4;i++) data+=","+String(relayState[i]?1:0);
    data+=","+String(ledState?1:0); // thêm UART LED
    server.send(200,"text/plain",data);
}

// ========================== SETUP ==========================
void setup(){
    Serial.begin(115200);
    Serial2.begin(9600, SERIAL_8N1, RXD2, TXD2);

    dht.begin();
    pinMode(LED_PIN, OUTPUT);
    digitalWrite(LED_PIN, LOW);

    for(int i=0;i<4;i++){
        pinMode(relayPins[i], OUTPUT);
        digitalWrite(relayPins[i], relayActiveHigh?LOW:HIGH);
        pinMode(buttonPins[i], INPUT_PULLUP);
    }

    WiFi.begin(ssid,password);
    Serial.print("Connecting to WiFi");
    while(WiFi.status()!=WL_CONNECTED){ delay(500); Serial.print("."); }
    Serial.println("\n✅ WiFi connected: "+WiFi.localIP().toString());

    server.on("/", handleRoot);
    server.on("/data", handleData);
    server.on("/toggle1", [](){ handleWebToggle(0); });
    server.on("/toggle2", [](){ handleWebToggle(1); });
    server.on("/toggle3", [](){ handleWebToggle(2); });
    server.on("/toggle4", [](){ handleWebToggle(3); });
    server.on("/toggleUART", handleToggleUARTLED);
    server.begin();
}

// ========================== LOOP ==========================
void loop(){
    server.handleClient();

 unsigned long now = millis();
  if (now - lastUpdate >= 2000) {
    lastUpdate = now;

    gasValue = analogRead(gasPin);

    float temp = dht.readTemperature();
    float hum = dht.readHumidity();

    if (!isnan(temp) && !isnan(hum)) {
      t = temp;
      h = hum;
    }

    Serial.printf("Gas: %d | Temp: %.1f | Hum: %.1f\n", gasValue, t, h);
  }



   for (int i = 0; i < 4; i++) {
    bool currentState = digitalRead(buttonPins[i]);

    // phát hiện CẠNH XUỐNG (nhấn)
   if (lastButtonState[i] == HIGH && currentState == LOW) {
    delay(30);
    if (digitalRead(buttonPins[i]) == LOW) {
        toggleRelayLogic(i);
    }
}


    lastButtonState[i] = currentState;
}
    if (Serial2.available()) {
    String cmd = Serial2.readStringUntil('\n');
    cmd.trim();

    Serial.print("UART: ");
    Serial.println(cmd);

    if (cmd == "OPEN") {
      ledState = true;
      digitalWrite(LED_PIN, HIGH);
      Serial.println("LED ON");
    }
    else if (cmd == "CLOSE") {
      ledState = false;
      digitalWrite(LED_PIN, LOW);
      Serial.println("LED OFF");
    }
  }
}
