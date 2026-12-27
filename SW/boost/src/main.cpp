

// code for boost converter on the tiny taser
// V3.8

// using the compiler flag -Os


#include <Arduino.h>
#include <Wire.h> // i2c

#include <avr/sleep.h> // sleep
#include <avr/interrupt.h>
#include <avr/power.h>
#include <avr/io.h>

#define boostGate PIN6_bm // pa6
#define stage1FeedbackPin PIN3_bm // pa7
#define stage2FeedbackPin PIN7_bm // pa7

#define twiSlaveAddy 0x69 // TWI slave address

volatile uint32_t shockVoltageSetpoint = 15000; // initialize boost. Matches what TaserControl asks for, in case its message never arrives
volatile uint16_t ADCClosedLoopTarget = 0; // target boost loop tries to keep feedback at

/*
┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐
│  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  │
│  │└──────┘└──────┘└──────┘└──────┘└──────┘│  │
│  │          Everything Functions          │  │
│  │┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐│  │
│  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  │
└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘
*/

#define maxShockVoltage 30 // V, highest voltage that can be requested. Feedback saturates at ~122V so this must stay well below that

void updateTarget() {
  float AdcVref = 2500; // mv — 2.5V internal reference
  float voltageDividerRatio = 1.0 / (1000.0 / (1000.0 + 48000.0)); // 39k - 1120

  ADCClosedLoopTarget = ((shockVoltageSetpoint * 1023UL) / (AdcVref * voltageDividerRatio));
}

void twiReceive(int byteCount) {
  if (Wire.available()) {
    uint8_t requestedVoltage = Wire.read();
    if (requestedVoltage > maxShockVoltage) requestedVoltage = maxShockVoltage;
    shockVoltageSetpoint = requestedVoltage * 1000UL; // data comes in in volts, convert to mv
  }

  while (Wire.available()) // clear buffer of any extra data
    Wire.read();

  updateTarget();
}

// adc reading in mV adjucted for voltage divider. costs a few hundred cpu cycles which fucks the boost timing when called within the feedback loop
uint32_t getShockVoltage() {
  uint32_t adcValue = ADC0.RES;
  uint32_t AdcVref = 2500; // mv — 2.5V internal reference
  uint32_t voltageDividerRatio = 40; // 100k - 2.5k

  // (adcValue / 1023) is ratio of voltage to ref voltage
  // * ref to get actual voltage at adc
  // * divider ratio to get voltage before divider
  // * 1000 to convert to mv
  return (((adcValue * AdcVref * voltageDividerRatio) / 1023UL)); // bitshift rather than divide for speed?
}

// Sets PA3 and PA6 to state
void setPin(uint8_t pin, bool state) {
  if (state) {
    PORTA.OUTSET = pin;
  } else {
    PORTA.OUTCLR = pin;
  }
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

void ADCSetup() {

  ADC0.CTRLA |= ADC_RESSEL_10BIT_gc; // 10-bit resolution

  ADC0.CTRLA |= ADC_FREERUN_bm; // enable free running mode

  VREF.CTRLA = VREF_ADC0REFSEL_2V5_gc;   // 2.5V internal reference
  ADC0.CTRLC &= ~ADC_REFSEL_gm;          // use internal VREF

  ADC0.CTRLC |= ADC_PRESC_gm; // clock prescaler

  ADC0.MUXPOS |= ADC_MUXPOS_AIN7_gc; // Set pin PA7 as ADC input

  ADC0.CTRLA |= ADC_ENABLE_bm;

  PORTA.PIN7CTRL = PORT_ISC_INPUT_DISABLE_gc; // disable digital input buffer on PA7
  ADC0.COMMAND = ADC_STCONV_bm; // start first conversion (free-run continues automatically)

}

void disablePeripherals() {
  // ADC0.CTRLA &= ~ADC_ENABLE_bm; // disable adc
  SPI0.CTRLA &= ~SPI_ENABLE_bm; // disable spi
  USART0.CTRLB &= ~USART_RXEN_bm; // disable usart rx?
  USART0.CTRLB &= ~USART_TXEN_bm; // disable usart tx?
  // TCA0.SINGLE.CTRLA &= ~TCA_SINGLE_ENABLE_bm; // disable 16-bit Timer/Counter Type A
  // TCB0.CTRLA &= ~TCB_ENABLE_bm; // disable 16-bit Timer/Counter Type B
  // AC0.CTRLA &= ~AC_ENABLE_bm; // disable Analog Comparator
  // TWI0.MCTRLA &= ~TWI_ENABLE_bm; // disable twi
  
  // CCP = CCP_IOREG_gc;
  // CLKCTRL.MCLKCTRLA = CLKCTRL_CLKSEL_OSCULP32K_gc;
  
  // BOD.CTRLA &= BOD_SAMPFREQ_1KHZ_gc;
}

void gpioSetup () {
  PORTA_DIRSET = boostGate; // gate as out

  setPin(boostGate, false); // ensure init low

  PORTA.OUTCLR = boostGate;

  // set_sleep_mode(SLEEP_MODE_PWR_DOWN);
  // sei();
}

void i2cSetup () {
  Wire.begin(twiSlaveAddy);
  Wire.onReceive(twiReceive);
}

void setup() {

  gpioSetup();

  ADCSetup();
  
  disablePeripherals();
  
  i2cSetup();
  
  updateTarget(); // haulting uC
  
  delay(5); // let the system settle before boosting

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

void delayCpuCycles(uint16_t cycles) {
  while (cycles--) {
    asm volatile ("nop\n");
  }
}

void loop() {

  cli();
  int32_t onTime = ((int32_t)ADCClosedLoopTarget - (int32_t)ADC0.RES);// >> 1;
  
  sei();
  if (onTime > 25) onTime = 25; // inductor saturation limit
  if (onTime < 0) onTime = 0;
  cli();

  if (onTime > 0) {
    setPin(boostGate, true);
    delayCpuCycles(onTime);
    setPin(boostGate, false);
  }
  sei();

  delayCpuCycles(26 - onTime);

  // setPin(boostGate, false);
  // delayCpuCycles(300);
  // setPin(boostGate, true);
  // delayCpuCycles(5);


}

