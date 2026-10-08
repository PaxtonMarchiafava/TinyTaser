
import numpy as np
from PIL import Image
from datetime import datetime
from pathlib import Path
import cv2

trackingTime = 1 # variable to enable if we want time readouts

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

    # convert back to PIL Image before returning (matches your type hint)
    # finalImage = Image.fromarray(finalImage)
    
    if trackingTime:
        print("Image preProcess took: " + str(datetime.now() - preProcessStart))

    return finalImage

def isTaseWorthy(image_path):

    if trackingTime:
        start = datetime.now()

    image = Image.open(image_path).convert("RGB")

    # color check
    croppedImage = np.array(imagePreProcess(image, 1))
    target = np.array([198, 198, 198])
    tol = 15
    mask = np.all(np.abs(croppedImage - target) <= tol, axis=-1)
    count = int(mask.sum())

    if trackingTime:
      print("colorCheck: " + str(datetime.now() - start))
      start = datetime.now()
    
    if (count > (0.03 * (croppedImage.shape[0] * croppedImage.shape[1]))):
        return False

    # image check
    # example = cv2.imread(image_path)
    example = np.array(imagePreProcess(image, 2))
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


numFiles = 0
start = datetime.now()

for file in folder.iterdir():
    if file.is_file():
        numFiles += 1
        print(str(file))
        if isTaseWorthy(file):
            print("    tase")
        else:
            print("menu")
    
print()
print(datetime.now() - start)
print(str((datetime.now() - start) / numFiles) + " per file")
