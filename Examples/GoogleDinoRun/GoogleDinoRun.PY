import numpy as np
import time
import serial
import pyautogui
import mss
from PIL import Image
import cv2
from pathlib import Path
from datetime import datetime

timing = 1

comPort = 7

tasing = 1
taseData = [3, 2, 40] # user, duration (s), frequency(Hz)


def initSerial():
  global serialPort
  serialPort = serial.Serial()
  serialPort.port = "COM" + str(comPort)
  serialPort.baudrate = 115200
  serialPort.timeout = 0.1 # read timeout value. we dont read here

  while True:
    try:
      serialPort.open()
      break # success, leave the loop
    except serial.SerialException as e:
      print("Serial port couldn't open due to:\n", e)
      print("Retrying soon")
      time.sleep(5)

  print("Serial Connected")


def build_template_pyramid(template_gray, scale_range=(0.75, 1.25), scale_steps=10):
  """
  Pre-resize the template at multiple scales ONCE, instead of every frame.
  """
  pyramid = []
  for scale in np.linspace(scale_range[0], scale_range[1], scale_steps):
    resized_template = cv2.resize(
      template_gray, None, fx=scale, fy=scale,
      interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
    )
    th, tw = resized_template.shape[:2]

    if th < 5 or tw < 5:
      continue

    pyramid.append((resized_template, tw, th))

  return pyramid


def locate_icon(screenshot_gray, pyramid, threshold=0.8):
  """
  Multi-scale template matching with cv2, using a pre-built template pyramid.
  Returns (confidence, (x, y, w, h)) of best match, or None if below threshold.
  """
  best_val = -1
  best_loc = None
  best_size = None

  sh, sw = screenshot_gray.shape[:2]

  for resized_template, tw, th in pyramid:

    result = cv2.matchTemplate(screenshot_gray, resized_template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(result)

    if max_val > best_val:
      best_val = max_val
      best_loc = max_loc
      best_size = (tw, th)

    if max_val > threshold:
      break

  if best_val >= threshold and best_loc is not None:
    x, y = best_loc
    w, h = best_size
    return best_val, (x, y, w, h)

  return None


if __name__ == "__main__":
  
  with mss.mss() as sct:
    monitor = sct.monitors[1] # primary monitor
  
    scRegion = {
      "left": monitor["left"] + round(monitor["width"] / 3),
      "top": monitor["top"] + round(monitor["height"] / 4),
      "width": round(monitor["width"] / 3),
      "height": round(monitor["height"] / 4)
    }
    
  if tasing:
    initSerial()
    time.sleep(4) # wait for serial port to actually open
      


  template = cv2.imread(str(Path(__file__).resolve().parent / "restart.PNG"), cv2.IMREAD_GRAYSCALE)

  # Build the resized template pyramid ONCE, before the loop
  template_pyramid = build_template_pyramid(template, scale_range=(0.75, 1.25), scale_steps=10)
      
  runOver = True
  
  if(timing):
    lastCycle = datetime.now()
  
  with mss.mss() as sct:
    while (1==1):
      screenshot = sct.grab(scRegion)

      image = np.array(screenshot)
      image = cv2.cvtColor(image, cv2.COLOR_BGRA2GRAY)
      
      # Image.fromarray(image).save("debug_screenshot.png")
      
      match = locate_icon(image, template_pyramid, threshold=0.8)
      
      if (match != None):
        if (runOver == False):
          if (tasing):
            serialPort.write(bytes(taseData));
          print(match, "⚡⚡⚡⚡⚡")
          time.sleep(taseData[1])
          runOver = True
        
      else:
        runOver = False

      if (timing):
        print(datetime.now() - lastCycle)
        lastCycle = datetime.now()
      
      # time.sleep(0.01)
