// Chan den cot 1
const int red1 = 25;
const int yellow1 = 27;
const int green1 = 29;

// Chan den cot 2
const int red2 = 31;
const int yellow2 = 33;
const int green2 = 35;

// Thoi gian (ms)
const unsigned long RED_TIME = 6000;
const unsigned long GREEN_TIME = 4000;
const unsigned long YELLOW_TIME = 2000;

unsigned long previousMillis = 0;
int state = 0;

void setup() {
  pinMode(red1, OUTPUT);
  pinMode(yellow1, OUTPUT);
  pinMode(green1, OUTPUT);

  pinMode(red2, OUTPUT);
  pinMode(yellow2, OUTPUT);
  pinMode(green2, OUTPUT);

  // Trang thai ban dau:
  // Cot 1 xanh, cot 2 do
  digitalWrite(green1, HIGH);
  digitalWrite(red2, HIGH);
}

void loop() {
  unsigned long currentMillis = millis();

  switch (state) {

    // Cot 1 xanh - Cot 2 do
    case 0:
      if (currentMillis - previousMillis >= GREEN_TIME) {
        previousMillis = currentMillis;
        state = 1;

        digitalWrite(green1, LOW);
        digitalWrite(yellow1, HIGH);
      }
      break;

    // Cot 1 vang - Cot 2 do
    case 1:
      if (currentMillis - previousMillis >= YELLOW_TIME) {
        previousMillis = currentMillis;
        state = 2;

        digitalWrite(yellow1, LOW);
        digitalWrite(red1, HIGH);

        digitalWrite(red2, LOW);
        digitalWrite(green2, HIGH);
      }
      break;

    // Cot 1 do - Cot 2 xanh
    case 2:
      if (currentMillis - previousMillis >= GREEN_TIME) {
        previousMillis = currentMillis;
        state = 3;

        digitalWrite(green2, LOW);
        digitalWrite(yellow2, HIGH);
      }
      break;

    // Cot 1 do - Cot 2 vang
    case 3:
      if (currentMillis - previousMillis >= YELLOW_TIME) {
        previousMillis = currentMillis;
        state = 0;

        digitalWrite(yellow2, LOW);
        digitalWrite(red2, HIGH);

        digitalWrite(red1, LOW);
        digitalWrite(green1, HIGH);
      }
      break;
  }
}