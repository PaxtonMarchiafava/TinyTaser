
#include <Arduino.h>
#include <Wire.h>


uint8_t voltage = 0; // in V
uint8_t user = 0;


void writeValues(uint8_t device, uint8_t voltage, uint8_t users) {

  Wire.beginTransmission(device);
  
  Wire.write(voltage);
  Wire.write(users);

  Wire.endTransmission();

}


void setup() {
  Serial.begin(115200);
  Wire.begin();

  while (!Serial) { ; }

}

void loop() {
  
  delay(1);
  if (Serial.available()) {
    voltage = Serial.read();
    user = Serial.read();
    
    while (Serial.available()){   Serial.read();   } // eat remaining data in buffer
    
  }
  
  if (user > 0) {    
    writeValues(0x08, voltage, user);
    user = 0;
  }

}

