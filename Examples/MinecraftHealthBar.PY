
import pyautogui
import tkinter
import time
import serial

healthBarArea = (600, 1000, 320, 35) # area in full screenshot that health bar shows up


'''
┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐
│  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  │
│  │└──────┘└──────┘└──────┘└──────┘└──────┘│  │
│  │             Setup Functions            │  │
│  │┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐│  │
│  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  │
└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘
'''

def displayHealthArea():
  image = pyautogui.screenshot(region=healthBarArea)
  image.show()
  
def fullScreenScreenshot():
  image = pyautogui.screenshot(region=(0, 0, tkinter.Tk().winfo_screenwidth(), tkinter.Tk().winfo_screenheight()))
  image.save("EntireScreen.png")
  image.show()

'''
┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐
│  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  │
│  │└──────┘└──────┘└──────┘└──────┘└──────┘│  │
│  │               run functions            │  │
│  │┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐│  │
│  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  │
└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘
'''

def getHealth(): # returns how much health the user currently has from 1 to 20 
  
  health = 0
  
  fullHealthBarImage = pyautogui.screenshot(region=healthBarArea)

  imageArray = []
  
  for i in range(20):
    x1 = (fullHealthBarImage.width / 20) * i
    x2 = (x1 + (fullHealthBarImage.width / 20)) - (fullHealthBarImage.width / 80)
    cropSection = (x1, 0, x2, fullHealthBarImage.height * (7/9))
  
    # imageArray.append(fullHealthBarImage.crop(cropSection))
    redPhoto = fullHealthBarImage.crop(cropSection).getchannel("R")
    # redPhoto.show()

    redHist = redPhoto.histogram()

    sum = 0
    for i, val in enumerate(redHist):
      sum += i * val
    sum /= redPhoto.width * redPhoto.height
    # print(sum)

    if sum > 100:
      health += 1

  return health

def setupSerial():
  global gateway

  gateway = serial.Serial()  # open serial port
  gateway.port = 'COM10'
  gateway.baudrate = 115200
  gateway.timeout = 3 # read timeout value. we dont read here
  gateway.open()

  while (not gateway.is_open):
    print("Damn com port wont open")
    gateway.open()
    time.sleep(1)
  print("com port open")
  # time.sleep(4)

def dataToTaser (voltage, user):
  print("Sending data to gateway arduino: Volatge: " + voltage + " User: " + user)
  gateway.write(bytes([voltage, user]))

'''
┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐
│  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  │
│  │└──────┘└──────┘└──────┘└──────┘└──────┘│  │
│  │                run fr tho              │  │
│  │┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐│  │
│  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  │
└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘
'''

def run():

  gateway = serial.Serial()  # open serial port
  setupSerial()

  health = 0
  newHealth = 0

  while (1==1):
    time.sleep(0.05)
    newHealth = getHealth()

    if (health > newHealth): # means heath has decreased
      dataToTaser(30, 3)
      print("⚡⚡⚡⚡")

    if (health != newHealth):
      health = newHealth

    print(health)

if __name__ == "__main__":
  run()
