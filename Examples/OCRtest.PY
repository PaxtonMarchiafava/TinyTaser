import easyocr
import numpy as np
from PIL import Image
import cv2
from symspellpy import SymSpell, Verbosity
from datetime import datetime
from pathlib import Path

trackingTime = 1 # variable to enable if we want time readouts

# create OCR reader
reader = easyocr.Reader(['en'])

# Make dictionary for OCR correction
sym_spell = SymSpell(max_dictionary_edit_distance=2, prefix_length=7)
preset_words = ["SEARCH", "CRAFTING", "LOOM", "LARGE", "CHEST", "FURNACE", "INVENTORY", "CRAFTING", "BARREL", "CARTOGRAPHY", "TABLE", "ACACIA", "BOAT", "WITH", "REPAIR", "NAME", "PRIMARY", "POWER", "SECONDARY", "BIRCH", "BLAST", "BREWING", "STAND", "CHERRY", "CRAFTER", "DARK", "DISPENSER", "DROPPER", "ENCHANT", "ENDER", "REPAIR", "DISENCHANT", "ITEM", "HOPPER", "JUNGLE", "MANGROVE", "MINECART", "TRADES", "NOVICE", "CARTOGRAPHER", "FARMER", "PALE", "GAME", "MENU", "BACK", "ADVANCEMENTS", "STATISTICS", "OPTIONS", "WORLD", "SAVE", "AND", "QUIT", "TITLE", "POPLAR", "SHULKER", "UPGRADE", "GEAR", "SMOKER", "SPRUCE", "STONECUTTER", "WANDERING", "TRADER"] # removed To and Oak. The number 0 was causing false positives

for word in preset_words:
    sym_spell.create_dictionary_entry(word, count=1)

# folder = Path("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\minecraftGameplay")
folder = Path("C:\\Users\\paxto\\OneDrive\\Desktop\\LocalProjects\\TinyTaser\\Examples\\minecraftGameplay\\")
    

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

def getEditDistance(ocr_word):
    if trackingTime:
        getEditDistanceStart = datetime.now()
    
    ocr_word = ocr_word.upper()
    suggestions = sym_spell.lookup(ocr_word, Verbosity.CLOSEST, max_edit_distance=2)
    
    if trackingTime:
        print("getEditDistance took: " + str(datetime.now() - getEditDistanceStart))
        
    
    if suggestions:
        # suggestions[0].term is the corrected word
        print(f"OCR: '{ocr_word}' -> Corrected to: '{suggestions[0].term}' (Distance: {suggestions[0].distance})")
        return suggestions[0].distance
    else:
        # If it's too far from any preset word, leave it or handle it as unknown
        print(f"OCR: '{ocr_word}' -> No close match found in preset list.")
        return -1

def extract_text_easyocr(file_path: str) -> str:
    
    # Load image
    image = Image.open(file_path).convert("RGB")
    
    if trackingTime:
        ocrStart = datetime.now()    
    
    # preProcess image
    cropped_image = imagePreProcess(image)
    # cropped_image.save("cropped_preview.png")

    # Convert to numpy array for EasyOCR
    image_array = np.array(cropped_image)

    # actually do the reading
    results = reader.readtext(image_array, detail=0, allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz", canvas_size=320, mag_ratio=1.0)

    # split results by the space
    results = [word for result in results for word in result.split()]

    if trackingTime:
        print("OCR took: " + str(datetime.now() - ocrStart))

    return results

numFiles = 0
start = datetime.now()

for file in folder.iterdir():
    if file.is_file():
        numFiles += 1
        print("    " + str(file))
        wordBank = extract_text_easyocr(file)
        print(wordBank)
        for word in wordBank:
            if (getEditDistance(word) >= 0):
                break


# wordBank = extract_text_easyocr("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\minecraftGameplay\\beacon.png")
# wordBank = extract_text_easyocr("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\minecraftGameplay\\Loom.png")
# print(wordBank)
# for word in wordBank:
#     getEditDistance(word)

    
print()
print(datetime.now() - start)
print(str((datetime.now() - start) / numFiles) + " per file")
