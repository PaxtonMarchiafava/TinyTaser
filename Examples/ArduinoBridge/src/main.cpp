
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_NeoPixel.h>


uint8_t voltage = 0; // in V
uint8_t user = 0;


#define LED_PIN 2
#define LED_COUNT 1
Adafruit_NeoPixel pixel(LED_COUNT, LED_PIN, NEO_GRB + NEO_KHZ800);


void writeValues(uint8_t device, uint8_t voltage, uint8_t users) {

  Wire.beginTransmission(device);
  
  Wire.write(users);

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

  while (!Serial) { ; }

}

void loop() {
  
  delay(1);
  if (Serial.available()) {
    user = Serial.read();
    Serial.println((int) user);
    
    while (Serial.available()){   Serial.read();   } // eat remaining data in buffer
    
  }
  
  if (user > 0) {    
    writeValues(0x67, voltage, user);
    if ((user & 3) == 3) { writeLED(10, 0, 7); }
    else if (user & 1) { writeLED(0, 0, 7); }
    else if (user & 2) { writeLED(7, 0, 0); }
    user = 0;

    delay(500);

    writeLED(0, 0, 0);
  }

}

