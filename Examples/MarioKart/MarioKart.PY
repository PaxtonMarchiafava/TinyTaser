
import pyautogui
import tkinter
import time
import serial
import numpy as np
from PIL import Image
from datetime import datetime
from pathlib import Path
import tensorflow as tf
import cv2

modelPath = "balls"

coinArea = (600, 1000, 320, 35)

usingSerial = 0 # variable to enable serial communications


def fullScreenScreenshot():
  image = pyautogui.screenshot(region=(0, 0, tkinter.Tk().winfo_screenwidth(), tkinter.Tk().winfo_screenheight()))
  image.save("EntireScreen.png")
  image.show()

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

def run():

  if usingSerial:
    gateway = serial.Serial()  # open serial port
    setupSerial()

  coins = 0
  newCoins = 0
  
  model = tf.keras.models.load_model(modelPath)

  while (True):
    
    screenshot = pyautogui.screenshot(region=coinArea).resize((60, 45), Image.Resampling.LANCZOS)
    
    logits = model.predict(screenshot)
    probabilities = tf.nn.softmax(logits, axis=-1).numpy()
    predictionIndex = np.argmax(probabilities, axis=1)
    
    if max(predictionIndex) < 11 and probabilities[predictionIndex] > 0.5 and probabilities[12] < 0.1:
        newCoins = max(predictionIndex)
      

    if (coins > newCoins): # means heath has decreased
      if usingSerial:
        dataToTaser(3)
      print("⚡⚡⚡⚡")
      print("⚡⚡⚡⚡")
      print("⚡⚡⚡⚡")

    if (coins != newCoins):
      coins = newCoins
    print(coins)


if __name__ == "__main__":
  run()
