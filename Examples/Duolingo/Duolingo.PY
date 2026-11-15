import pygetwindow
import mss
import numpy as np
import cv2
import time
import os
from pathlib import Path
import serial

comPort = 10

tasing = 1
taseData = [3, 2, 40] # user, duration (s), frequency(Hz)

script_dir = Path(__file__).resolve().parent





def getSamsungFlowOffset(): # requires only one instance of flow open
  for window in pygetwindow.getWindowsWithTitle("Samsung Flow"):
    # print(f"Title:   {window.title}")
    # print(f"Left: {window.left} " + f"Top: {window.top} " + f"Width: {window.width} " + f"Height: {window.height} ")
    if ((window.left > 10) and (window.top > 10)):
      return [window.left, window.top, window.width, window.height]
  print("flow not detected????")

if __name__ == "__main__":

  if tasing:
      serialPort = serial.Serial()  # open serial port
      serialPort.port = "COM" + str(comPort)
      serialPort.baudrate = 115200
      serialPort.timeout = 0.1 # read timeout value. we dont read here
      try:
        serialPort.open()
      except serial.SerialException as e:
        print("Serial port couldnt open due to \n", e)
      time.sleep(4) # wait for serial port to actually open

  time.sleep(2) # give the people some time to open flow
  while(1 != 0):  

    time.sleep(0.05)

    offset = getSamsungFlowOffset()

    if offset:
      left, top, width, height = offset
      left += 10
      top += 34
      width -= 20
      height -= 44

      with mss.mss() as sct:
          screenshot = sct.grab({
              "left": left,
              "top": round(top + (height / 2)),
              "width": width,
              "height": round(height / 2)
          })

      image = np.array(screenshot)
      image = cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)

      cv2.imwrite(str(Path(script_dir) / "SamsungFlow.png"), image)

      idealRed = (238, 85, 84)
      idealGreen = (146, 210, 50)
      colorAllowance = 10
      red_mask = (
          (image[:, :, 2] > idealRed[0] - colorAllowance) & (image[:, :, 2] < idealRed[0] + colorAllowance) &  # Red
          (image[:, :, 1] > idealRed[1] - colorAllowance)  & (image[:, :, 1] < idealRed[1] + colorAllowance) &  # Green
          (image[:, :, 0] > idealRed[2] - colorAllowance)  & (image[:, :, 0] < idealRed[2] + colorAllowance)    # Blue
      )
      green_mask = (
          (image[:, :, 2] > idealGreen[0] - colorAllowance) & (image[:, :, 2] < idealGreen[0] + colorAllowance) &  # Red
          (image[:, :, 1] > idealGreen[1] - colorAllowance)  & (image[:, :, 1] < idealGreen[1] + colorAllowance) &  # Green
          (image[:, :, 0] > idealGreen[2] - colorAllowance)  & (image[:, :, 0] < idealGreen[2] + colorAllowance)    # Blue
      )
      
      cv2.imwrite(str(Path(script_dir) / "red.png"), red_mask.astype(np.uint8) * 255)
      cv2.imwrite(str(Path(script_dir) / "green.png"), green_mask.astype(np.uint8) * 255)      

      red_portion = (np.sum(red_mask) / red_mask.size)
      green_portion = (np.sum(green_mask) / green_mask.size)


      if 0 < red_portion - green_portion - 0.0005:
        print("⚡⚡⚡⚡⚡⚡⚡")
        if (tasing):
          serialPort.write(bytes(taseData));
        time.sleep(taseData[1] + 1)
      else:
          print(red_portion - green_portion)

