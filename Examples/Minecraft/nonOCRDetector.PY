
import numpy as np
from PIL import Image
from datetime import datetime
from pathlib import Path
import cv2

trackingTime = 1 # variable to enable if we want time readouts



# folder = Path("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\minecraftGameplay")
folder = Path(Path(__file__).resolve().parent / "gameplayImages")

def imagePreProcess(image: Image.Image) -> Image.Image:
    if trackingTime:
        preProcessStart = datetime.now()
        

    # crop out outer 8th
    width, height = image.size
    left = width // 4
    top = height // 9
    right = width - (width // 5)
    bottom = height - (height // 2)
    finalImage = image.crop((left, top, right, bottom))
    # finalImage.save("___CROPPED.png")

    # convert PIL -> numpy grayscale array for OpenCV
    finalImage = np.array(finalImage.convert("L")) # "L" = grayscale, uint8

    # de-noise
    # finalImage = cv2.fastNlMeansDenoising(finalImage, h=30)
    # cv2.imwrite("___DENOISED.png", finalImage)

    # small blur
    finalImage = cv2.GaussianBlur(finalImage, (7, 7), 0)
    finalImage = cv2.GaussianBlur(finalImage, (7, 7), 0)
    # cv2.imwrite("___BLURRED.png", finalImage)
    
    finalImage = cv2.subtract(finalImage, 90)
    # cv2.imwrite("___DARKENED.png", finalImage)
    
    # auto Stretch? (adaptive threshold)
    finalImage = cv2.adaptiveThreshold(finalImage, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
    # cv2.imwrite("___STRETCHED.png", finalImage)
    

    # convert back to PIL Image before returning (matches your type hint)
    finalImage = Image.fromarray(finalImage)
    
    if trackingTime:
        print("Image preProcess took: " + str(datetime.now() - preProcessStart))

    return finalImage

def isTaseWorthy(image_path):

    
    if trackingTime:
        start = datetime.now()

    image = Image.open(image_path).convert("RGB")

    

    # color check
    img = np.array(image.convert("RGB"))
    target = np.array([198, 198, 198])
    tol = 15

    mask = np.all(np.abs(img - target) <= tol, axis=-1)
    count = int(mask.sum())

    if trackingTime:
      print("colorCheck: " + str(datetime.now() - start))
      start = datetime.now()

    # image check
    example = cv2.imread(image_path)
    photo = cv2.imread(Path(__file__).resolve().parent / "searchImages" / "bug.png")

    result = cv2.matchTemplate(photo, example, cv2.TM_CCOEFF_NORMED)
    _, score, _, _ = cv2.minMaxLoc(result)

    if trackingTime:
        print("imageCheck: " + str(datetime.now() - start))


    if (count > (0.03 * (img.shape[0] * img.shape[1])) or score > 0.8):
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


# wordBank = extract_text_easyocr("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\minecraftGameplay\\beacon.png")
# wordBank = extract_text_easyocr("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\minecraftGameplay\\Loom.png")
# print(wordBank)
# for word in wordBank:
#     getEditDistance(word)

    
print()
print(datetime.now() - start)
print(str((datetime.now() - start) / numFiles) + " per file")
