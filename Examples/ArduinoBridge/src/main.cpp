
#include <Arduino.h>
#include <Wire.h>


uint8_t voltage = 0; // in V
uint8_t user = 0;
uint8_t duration = 0;
uint8_t frequency = 0;


#define LED_PIN 2
#define LED_COUNT 1


void writeValues(uint8_t device, uint8_t userCmd, uint8_t durationCmd, uint8_t frequencyCmd) {

  Wire.beginTransmission(device);
  
  Wire.write(userCmd);
  Wire.write(durationCmd);
  Wire.write(frequencyCmd);

  Wire.endTransmission();

}



void setup() {
  Serial.begin(115200);
  Wire.begin();

  while (!Serial) { ; }
  Serial.println("WEGO");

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
  }
  
  if (user > 0) {    
    writeValues(0x67, user, duration, frequency);
    user = 0;

    delay(2);
  }

}

