
// using the compiler flag -Os


#include <Arduino.h>
#include <Wire.h> // i2c

#include <avr/sleep.h> // sleep
#include <avr/interrupt.h>
#include <avr/power.h>
#include <avr/wdt.h>
#include <avr/io.h>

// pins
#define OutAHSPin PIN3_bm // PB3
#define OutALSPin PIN2_bm // PB2
#define OutBHSPin PIN5_bm // PA5
#define OutBLSPin PIN4_bm // PA4
#define OutCHSPin PIN3_bm // PA3
#define OutCLSPin PIN2_bm // PA2
#define OutDHSPin PIN6_bm // PA6
#define OutDLSPin PIN7_bm // PA7

#define ShockSignalPin PIN1_bm // PA1


#define twiSlaveAddy 0x67 // TWI slave address
#define boostAddy 0x69 // twi address of boost converter ic 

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

// splits delays because delayMicroseconds can only count to 16383
void waitUs(uint32_t us) {
  uint32_t ms_part = us / 1000; // as fas as I know this should auto truncate
  uint16_t us_part = us % 1000;
  if (ms_part) delay(ms_part);
  if (us_part) delayMicroseconds(us_part);
}

// turns all out pins off
void allOutputsOff() {
  PORTA.OUTCLR = 255;
  PORTB.OUTCLR = 255;
}

// i2c write to boost converter
void setShockVoltage(uint8_t voltage) {
  Wire.beginTransmission(boostAddy);
  Wire.write(voltage);
  Wire.endTransmission();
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
  // TCA0.SINGLE.CTRLA &= ~TCA_SINGLE_ENABLE_bm; // disable 16-bit Timer/Counter Type A
  // TCB0.CTRLA &= ~TCB_ENABLE_bm; // disable 16-bit Timer/Counter Type B
  AC0.CTRLA &= ~AC_ENABLE_bm; // disable Analog Comparator
  
}

void gpioSetup () {
  
  PORTA.DIRSET = OutDHSPin | OutDLSPin | OutBHSPin | OutBLSPin | OutCHSPin | OutCLSPin;
  PORTA.OUTCLR = OutDHSPin | OutDLSPin | OutBHSPin | OutBLSPin | OutCHSPin | OutCLSPin;

  PORTB.DIRSET = OutALSPin | OutAHSPin;
  PORTB.OUTCLR = OutALSPin | OutAHSPin;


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
  Wire.write(0x67); // I HAVE NOTHING TO OFFER YOU
}

void i2cSetup () {
  Wire.begin(twiSlaveAddy);
  Wire.onReceive(onReceiveHandler);
  Wire.onRequest(onRequestHandler);
  
  TWI0.MCTRLA |= TWI_ENABLE_bm;           // also enable master side
  TWI0.MSTATUS = TWI_BUSSTATE_IDLE_gc;    // force master bus state to idle
}

void setup() {

  gpioSetup();

  allOutputsOff();

  disablePeripherals();
  
  i2cSetup();

  delay(10); // wait for boost converter to turn on
  
  setShockVoltage(15);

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

void setChannel (uint8_t channel, uint8_t state) { // 0 for high impedance, 1 for high, 2 for low, short not allowed
  if(channel == 1){
    PORTB.OUTCLR = (OutAHSPin | OutALSPin); // reset channel
    asm volatile ("nop\n"); // delay one clock cycle to avoid shoot through

    if (state == 1) { PORTB.OUTSET = OutAHSPin; }
    else if (state == 2) { PORTB.OUTSET = OutALSPin; }
    // state 3 would cause a shoot through
  }

  if(channel == 2){
    PORTA.OUTCLR = (OutBHSPin | OutBLSPin); // reset channel
    asm volatile ("nop\n"); // delay one clock cycle to avoid shoot through

    if (state == 1) { PORTA.OUTSET = OutBHSPin; }
    else if (state == 2) { PORTA.OUTSET = OutBLSPin; }
  }

  if(channel == 3){

    PORTA.OUTCLR = (OutCHSPin | OutCLSPin); // reset channel
    asm volatile ("nop\n"); // delay one clock cycle to avoid shoot through

    if (state == 1) { PORTA.OUTSET = OutCHSPin; }
    else if (state == 2) { PORTA.OUTSET = OutCLSPin; }
  }

  if(channel == 4){

    PORTA.OUTCLR = (OutDHSPin | OutDLSPin); // reset channel
    asm volatile ("nop\n"); // delay one clock cycle to avoid shoot through

    if (state == 1) { PORTA.OUTSET = OutDHSPin; }
    else if (state == 2) { PORTA.OUTSET = OutDLSPin; }
  }
}


void shock(uint8_t user = 3, uint16_t duration = 500, float frequency = 35) { // ms, Hz
  const uint16_t deadTime = 2; // time with all off to avoid shootThrough
  uint16_t cycles = ((duration * frequency) / 1000);
  uint32_t halfCyclePeriod = (uint32_t)(500000.0f / frequency); // µs per half-cycle
  uint32_t onTime_us = halfCyclePeriod - deadTime;

  // step 1, turn off some things
  PORTA.OUT = 0;
  PORTB.OUT = 0;

  for (uint16_t i = 0; i < cycles; i++) {

    // step 2, High side A/C + Low side B/D
    if (user & 1) { PORTA.OUT |= OutAHSPin | OutDLSPin; }
    if (user & 2) { PORTA.OUT |= OutCHSPin; PORTB.OUT = OutBLSPin; }
    waitUs(onTime_us); // let current pass through human
    allOutputsOff();
    delayMicroseconds(deadTime);
    
    // step 4, Low side A/C + HIGH side B/D
    if (user & 1) { PORTA.OUT |= OutALSPin | OutDHSPin; }
    if (user & 2) { PORTA.OUT |= OutCLSPin; PORTB.OUT = OutBHSPin; }
    waitUs(onTime_us); // let current pass through human
    allOutputsOff();
    delayMicroseconds(deadTime);

  }

  // Last step, turn everything low to charge bootstrap
  PORTA.OUT = OutALSPin | OutCLSPin | OutDLSPin;
  PORTB.OUT = OutBLSPin;

}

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

void loop() {


  // if (!(PORTA.IN & ShockSignalPin)) { // this would be better off as an interrupt. Sometimes im lazy
  //   shock();
  // }

  // if (shockRequest) {
  //   shock(shockRequest);
  //   shockRequest = 0; // reset shock request
  // }


  allOutputsOff();
  delay(3);
  setChannel(1, 1);
  setChannel(4, 2);
  setChannel(2, 1);
  setChannel(3, 2); // uncommenting this line causes PinBHS to no longer toggle at all
  delay(100);
  
  allOutputsOff();
  delay(3);
  setChannel(1, 2);
  setChannel(4, 1);
  setChannel(2, 2);
  setChannel(3, 1);
  delay(100);

}

