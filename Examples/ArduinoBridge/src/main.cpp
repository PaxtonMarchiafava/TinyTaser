
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_NeoPixel.h>


uint8_t voltage = 0; // in V
uint8_t user = 0;
uint8_t duration = 0;
uint8_t frequency = 0;

uint32_t ledOnTime = 0; // ms, when the LED was last turned on
bool ledOn = false;


#define LED_PIN 2
#define LED_COUNT 1
Adafruit_NeoPixel pixel(LED_COUNT, LED_PIN, NEO_GRB + NEO_KHZ800);


void writeValues(uint8_t device, uint8_t userCmd, uint8_t durationCmd, uint8_t frequencyCmd) {

  Wire.beginTransmission(device);
  
  Wire.write(userCmd);
  Wire.write(durationCmd);
  Wire.write(frequencyCmd);

  Wire.endTransmission();

}

void writeLED(int r, int g, int b) {
  pixel.setPixelColor(0, pixel.Color(r, g, b));
  pixel.show();
}


void setup() {
  Serial.begin(115200);
  Wire.begin();

  pixel.begin();
  pixel.clear();

  writeLED(100, 0, 0);
  delay(50);
  writeLED(0, 100, 0);
  delay(50);
  writeLED(0, 0, 80);
  delay(50);
  writeLED(100, 0, 70);
  delay(50);
  writeLED(0, 0, 0);

  // while (!Serial) { ; }

}

void loop() {
  
  delay(1);
  if (Serial.available()) {
    delay(2);
    if (Serial.available() >= 3) {
      user = Serial.read();
      duration = Serial.read();
      frequency = Serial.read();

      while (Serial.available()){   Serial.read();   } // eat remaining data in buffer

    } else { // old code only writes user
      user = Serial.read();
      duration = 2;
      frequency = 37;
      while (Serial.available()){   Serial.read();   } // eat remaining data in buffer

    }
    Serial.print("User: ");
    Serial.print((int) user);
    Serial.print("\t\t\tDuration: ");
    Serial.print((int) duration);
    Serial.print("\t\t\tfrequency: ");
    Serial.println((int) frequency);
    Serial.flush();

    if (user == 0) { writeValues(0x67, 0, 0, 0); } // user 0 stops the current shock
  }
  
  if (user > 0) {    
    writeValues(0x67, user, duration, frequency);
    if ((user & 3) == 3) { writeLED(10, 0, 7); }
    else if (user & 1) { writeLED(0, 0, 7); }
    else if (user & 2) { writeLED(7, 0, 0); }
    user = 0;

    ledOnTime = millis();
    ledOn = true;
  }

  // dont use delay() here. Serial bytes would pile up, and 3 old style 1 byte commands look like 1 new style command
  if (ledOn && millis() - ledOnTime >= 500) {
    writeLED(0, 0, 0);
    ledOn = false;
  }

}

