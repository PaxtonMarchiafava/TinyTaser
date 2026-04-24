
// using the compiler flag -Os


#include <Arduino.h>
#include <Wire.h> // i2c

#include <avr/sleep.h> // sleep
#include <avr/interrupt.h>
#include <avr/power.h>
#include <avr/wdt.h>
#include <avr/io.h>

// pins
#define OutAHSPin 2 // PA4
#define OutALSPin 3 // PA5
#define OutBHSPin 6 // PB3
#define OutBLSPin 7 // PB2
#define OutCHSPin 4 // PA6
#define OutCLSPin 5 // PA7
#define OutDHSPin 11 // PA1
#define OutDLSPin 12 // PA2
#define ShockSignalPin 13 // PA3





#define twiSlaveAddy 0x67 // TWI slave address

uint8_t shockVoltage = 0;
uint8_t shockRequest = 0; // shockRequest.0 is player 0, and so on


/*
┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐
│  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  │
│  │└──────┘└──────┘└──────┘└──────┘└──────┘│  │
│  │          Everything Functions          │  │
│  │┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐│  │
│  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  │
└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘
*/

// turns all out pins off
void allOutputsOff() {
  PORTA.OUT = 0;
  PORTB.OUT = 0;
}

/*
┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐
│  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  │
│  │└──────┘└──────┘└──────┘└──────┘└──────┘│  │
│  │             Setup Functions            │  │
│  │┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐│  │
│  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  │
└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘
*/

void disablePeripherals() {
  ADC0.CTRLA &= ~ADC_ENABLE_bm; // disable adc
  SPI0.CTRLA &= ~SPI_ENABLE_bm; // disable spi
  USART0.CTRLB &= ~USART_RXEN_bm; // disable usart rx?
  USART0.CTRLB &= ~USART_TXEN_bm; // disable usart tx?
  TCA0.SINGLE.CTRLA &= ~TCA_SINGLE_ENABLE_bm; // disable 16-bit Timer/Counter Type A
  TCB0.CTRLA &= ~TCB_ENABLE_bm; // disable 16-bit Timer/Counter Type B
  AC0.CTRLA &= ~AC_ENABLE_bm; // disable Analog Comparator
  
}

void gpioSetup () {
  
  PORTA.DIRSET = PIN1_bm | PIN2_bm | PIN4_bm | PIN5_bm | PIN6_bm | PIN7_bm;
  PORTA.OUTCLR = PIN1_bm | PIN2_bm | PIN4_bm | PIN5_bm | PIN6_bm | PIN7_bm;

  PORTB.DIRSET = PIN2_bm | PIN3_bm;
  PORTB.OUTCLR = PIN2_bm | PIN3_bm;

  // Input: PA3 (ShockSignalPin) — direction defaults to input, enable internal pull-up
  PORTA.PIN3CTRL = PORT_PULLUPEN_bm;

  allOutputsOff();

  // set_sleep_mode(SLEEP_MODE_PWR_DOWN);
  // sei();
}

void onReceiveHandler(int numBytes) { // this is an interrupt, keep it lightweight
  while (Wire.available()) {
    shockVoltage = Wire.read();
    shockRequest = Wire.read();
  }
}

void onRequestHandler() {
  Wire.write(0x00); // I HAVE NOTHING TO OFFER YOU
}

void i2cSetup () {
  Wire.begin(twiSlaveAddy);
  Wire.onReceive(onReceiveHandler);
  Wire.onRequest(onRequestHandler);
}

void setup() {
  gpioSetup();

  
  disablePeripherals();
  
  delay(10); // wait for boost converter to turn on
  i2cSetup();


}

/*
┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐
│  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  │
│  │└──────┘└──────┘└──────┘└──────┘└──────┘│  │
│  │             Loop Functions             │  │
│  │┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐│  │
│  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  │
└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘
*/

// set sleep modes
void sleepDevice() {
  // SLEEP_MODE_IDLE, SLEEP_MODE_STANDBY, SLEEP_MODE_PWR_DOWN
  set_sleep_mode(SLEEP_MODE_PWR_DOWN);
  
  // sleep_enable();
  sei(); // enable interrupt
  sleep_mode();
  cli(); // disable interrupt

  // sleep_disable();
}

// splits delays because delayMicroseconds can only count to 16383
void waitUs(uint32_t us) {
  uint32_t ms_part = us / 1000; // as fas as I know this should auto truncate
  uint16_t us_part = us % 1000;
  if (ms_part) delay(ms_part);
  if (us_part) delayMicroseconds(us_part);
}

void shock(uint8_t user = 3, uint16_t duration = 1000, float frequency = 40) { // ms, Hz
  const uint16_t deadTime = 2; // time with all off to avoid shootThrough
  uint16_t cycles = ((duration * frequency) / 1000);
  uint32_t halfCyclePeriod = (uint32_t)(500000.0f / frequency); // µs per half-cycle
  uint32_t onTime_us = halfCyclePeriod - deadTime;

  // step 1, turn off some things
  PORTA.OUT = 0;
  PORTB.OUT = 0;

  for (uint16_t i = 0; i < cycles; i++) {

    // step 2, High side A/C + Low side B/D
    if (user & 1) { PORTA.OUT |= PIN7_bm;  PORTB.OUT |= PIN3_bm; }
    if (user & 2) { PORTA.OUT |= PIN2_bm | PIN4_bm; }
    waitUs(onTime_us); // let current pass through human
    allOutputsOff();
    delayMicroseconds(deadTime);
    
    // step 4, Low side A/C + HIGH side B/D
    if (user & 1) { PORTA.OUT |= PIN6_bm;  PORTB.OUT |= PIN2_bm; }
    if (user & 2) { PORTA.OUT |= PIN2_bm | PIN4_bm; }
    waitUs(onTime_us); // let current pass through human
    allOutputsOff();
    delayMicroseconds(deadTime);

  }

  // Last step, turn everything low to charge bootstrap
  PORTA.OUT = PIN2_bm | PIN5_bm | PIN7_bm;
  PORTB.OUT = PIN2_bm;

}

void loop() {

  if (!(PORTA.IN & PIN3_bm)) { // this would be better off as an interrupt. Sometimes im lazy
    for (uint8_t i = 0; i < 10; i++) {
      delayMicroseconds(10);
      if ((PORTA.IN & PIN3_bm)) { // if its back on, it was just noise
        break;
      }

      if (i == 10) {
        shock();
      }
    }
  }

  if (shockRequest) {
    shock(shockRequest);
    shockRequest = 0; // reset shock request
  }

  // sleepDevice();

}

