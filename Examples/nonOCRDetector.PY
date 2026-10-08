
import numpy as np
from PIL import Image
from datetime import datetime
from pathlib import Path

trackingTime = 1 # variable to enable if we want time readouts



folder = Path("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\minecraftGameplay")

def isTaseWorthy(image):
    
    img = np.array(Image.open(image).convert("RGB"))
    target = np.array([198, 198, 198])
    tol = 10

    mask = np.all(np.abs(img - target) <= tol, axis=-1)
    count = int(mask.sum())

    # print(count)
    # print(0.03 * (img.shape[0] * img.shape[1]))
    
    if (count > (0.03 * (img.shape[0] * img.shape[1]))):
        return False
    else:
        return True
    
        


numFiles = 0
start = datetime.now()

for file in folder.iterdir():
    if file.is_file():
        numFiles += 1
        print("    " + str(file))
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
