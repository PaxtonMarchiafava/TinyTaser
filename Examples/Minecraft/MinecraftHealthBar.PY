
import pyautogui
import tkinter
import time
import serial
import numpy as np
from PIL import Image
from datetime import datetime
from pathlib import Path
import cv2

healthBarArea = (600, 1000, 320, 35) # area in full screenshot that health bar shows up # left right width height

trackingTime = 1 # variable to enable if we want time readouts
usingSerial = 0 # variable to enable serial communications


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
│  │       detect if menu is showing        │  │
│  │┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐│  │
│  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  │
└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘
'''



# folder = Path("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\minecraftGameplay")
folder = Path(Path(__file__).resolve().parent / "gameplayImages")

def imagePreProcess(image: Image.Image, cropType) -> Image.Image:
    if trackingTime:
        preProcessStart = datetime.now()
        

    if cropType == 1: # regular menu
        width, height = image.size
        left = width * 0.2
        top = height * 0.25
        right = width - (width * 0.2)
        bottom = height - (height * 0.25)
        finalImage = image.crop((left, top, right, bottom))
    if cropType == 2: # pause menu
        width, height = image.size
        left = width * 0.4
        top = height * 0.43
        right = width - (width * 0.4)
        bottom = height - (height * 0.48)
        finalImage = image.crop((left, top, right, bottom))
    # finalImage.save("_______CROPPED.png")
    
    if trackingTime:
        print("Image preProcess took: " + str(datetime.now() - preProcessStart))

    return finalImage

def isTaseWorthy(imageObj):

    if trackingTime:
        start = datetime.now()

    # image = Image.open(imageObj).convert("RGB")

    # color check
    croppedImage = np.array(imagePreProcess(imageObj, 1))
    target = np.array([198, 198, 198])
    tol = 15
    mask = np.all(np.abs(croppedImage - target) <= tol, axis=-1)
    count = int(mask.sum())

    if trackingTime:
      print("colorCheck: " + str(datetime.now() - start))
      start = datetime.now()
    
    if (count > (0.03 * (croppedImage.shape[0] * croppedImage.shape[1]))):
        return False
      
    # regen all white check
    if getHealth(imageObj, "B") > 1:
      return False

    # image check
    example = np.array(imagePreProcess(imageObj, 2))
    example = example[:, :, ::-1].copy()
    photo = cv2.imread(Path(__file__).resolve().parent / "searchImages" / "bug.png")

    result = cv2.matchTemplate(photo, example, cv2.TM_CCOEFF_NORMED)
    _, score, _, _ = cv2.minMaxLoc(result)

    if trackingTime:
        print("imageCheck: " + str(datetime.now() - start))

    if (score > 0.8):
        return False
    else:
        return True


'''
┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐
│  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  │
│  │└──────┘└──────┘└──────┘└──────┘└──────┘│  │
│  │               run functions            │  │
│  │┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐│  │
│  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  ┌┐  └┘  │
└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘
'''

def getHealth(imageObj, colorChannel): # returns how much health the user currently has from 1 to 20 
  
  health = 0
  
  # fullHealthBarImage = pyautogui.screenshot(region=healthBarArea)
  left, top, width, height = healthBarArea
  cropBox = (left, top, left + width, top + height)
  fullHealthBarImage = imageObj.crop(cropBox)
  

  imageArray = []
  
  for i in range(20): # for each half heart
    x1 = (fullHealthBarImage.width / 20) * i
    x2 = (x1 + (fullHealthBarImage.width / 20)) - (fullHealthBarImage.width / 80)
    cropSection = (x1, 0, x2, fullHealthBarImage.height * (7/9))
  
    # imageArray.append(fullHealthBarImage.crop(cropSection))
    redPhoto = fullHealthBarImage.crop(cropSection).getchannel(colorChannel)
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

def dataToTaser (user: int):
  print("Sending data to gateway arduino: User: " + str(user))
  gateway.write(bytes([user]))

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

  if usingSerial:
    gateway = serial.Serial()  # open serial port
    setupSerial()

  health = 0
  newHealth = 0

  while (True):
    if trackingTime:
      cycleStartTime = datetime.now()
      tempTime = cycleStartTime
    
    time.sleep(0.5)
    
    screenshot = pyautogui.screenshot()
    
    
    if isTaseWorthy(screenshot):
      if trackingTime:
        print("Taseworthy completed in: " + str(datetime.now() - tempTime))
        tempTime = datetime.now()
      newHealth = getHealth(screenshot, "R")
      if trackingTime:
        print("New health set in: " + str(datetime.now() - tempTime))
        tempTime = datetime.now()
      
      
    else:  
      if trackingTime:
        print("Taseworthy completed in: " + str(datetime.now() - tempTime))
        tempTime = datetime.now()
      

    if (health > newHealth): # means heath has decreased
      if usingSerial:
        dataToTaser(3)
      print("⚡⚡⚡⚡")

    if (health != newHealth):
      health = newHealth
    
    if trackingTime:
      print("total cycle completed in: " + str(datetime.now() - cycleStartTime))

    print(health)

if __name__ == "__main__":
  run()
