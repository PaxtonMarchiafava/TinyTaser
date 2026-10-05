import easyocr
import numpy as np
from PIL import Image
import cv2
from symspellpy import SymSpell, Verbosity
from datetime import datetime


'''
Item List:
Chest
Trapped Chest
Barrel
Shulker Box (all colors)
Ender Chest
Hopper
Dispenser
Dropper
Chiseled Bookshelf (UI-like interaction, though not a traditional inventory screen)
Crafting Table
Furnace
Blast Furnace
Smoker
Brewing Stand
Stonecutter
Loom
Grindstone
Smithing Table
Cartography Table
Crafter
Enchanting Table
Anvil
Chipped Anvil
Damaged Anvil
Beacon
Jukebox (has a small interface in modern versions)
Lectern (book reading interface)
Command Block
Repeating Command Block
Chain Command Block
Structure Block
Jigsaw Block
Villager (trading GUI)
Wandering Trader (trading GUI)
Horse
Donkey
Mule
Llama
Trader Llama
Camel
Chest Boat (inventory GUI)
Minecart with Chest
Minecart with Hopper
Bundle
Written Book / Writable Book (reading/writing screen)
Recovery Compass? (No GUI)
Map? (No GUI)
Knowledge Book (special GUI/recipe interaction)
'''

# create OCR reader
reader = easyocr.Reader(['en']) # add more language codes as needed

# Make dictionary for OCR correction
sym_spell = SymSpell(max_dictionary_edit_distance=2, prefix_length=7)
preset_words = ["SEARCH", "CRAFTING", "LOOM", "LARGE CHEST", "FURNACE", "INVENTORY", "CRAFTING", "BARREL"]
for word in preset_words:
    sym_spell.create_dictionary_entry(word, count=1)
    
start = datetime.now()

def imagePreProcess(image: Image.Image) -> Image.Image:

    # crop out outer 8th
    width, height = image.size
    left = width // 8
    top = height // 7
    right = width - (width // 8)
    bottom = height - (height // 3)
    finalImage = image.crop((left, top, right, bottom))
    # finalImage.save("___CROPPED.png")

    # convert PIL -> numpy grayscale array for OpenCV
    finalImage = np.array(finalImage.convert("L")) # "L" = grayscale, uint8

    # de-noise
    # finalImage = cv2.fastNlMeansDenoising(finalImage, h=30)
    # cv2.imwrite("___DENOISED.png", finalImage)

    # small blur
    finalImage = cv2.GaussianBlur(finalImage, (7, 7), 0)
    # cv2.imwrite("___BLURRED.png", finalImage)
    
    # auto Stretch? (adaptive threshold)
    finalImage = cv2.adaptiveThreshold(finalImage, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
    # cv2.imwrite("___STRETCHED.png", finalImage)
    

    # convert back to PIL Image before returning (matches your type hint)
    finalImage = Image.fromarray(finalImage)

    return finalImage

# check word distance
def getEditDistance(ocr_word):
    ocr_word = ocr_word.upper()
    suggestions = sym_spell.lookup(ocr_word, Verbosity.CLOSEST, max_edit_distance=2)
    
    if suggestions:
        # suggestions[0].term is the corrected word
        print(f"OCR: '{ocr_word}' -> Corrected to: '{suggestions[0].term}' (Distance: {suggestions[0].distance})")
    else:
        # If it's too far from any preset word, leave it or handle it as unknown
        print(f"OCR: '{ocr_word}' -> No close match found in preset list.")
    # return suggestions[0].distance

def extract_text_easyocr(file_path: str) -> str:
    # Load and crop image
    image = Image.open(file_path).convert("RGB")
    cropped_image = imagePreProcess(image)
    # cropped_image.save("cropped_preview.png")

    # Convert to numpy array for EasyOCR
    image_array = np.array(cropped_image)

    # actually do the reading
    results = reader.readtext(image_array, detail=0, allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz", canvas_size=800, mag_ratio=1.0)
    return results


wordBank = extract_text_easyocr("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\Barrel.png")
print(wordBank)
for word in wordBank:
    getEditDistance(word)
    
wordBank = extract_text_easyocr("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\Furnace.png")
print(wordBank)
for word in wordBank:
    getEditDistance(word)
    
wordBank = extract_text_easyocr("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\LargeChest.png")
print(wordBank)
for word in wordBank:
    getEditDistance(word)
    
wordBank = extract_text_easyocr("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\Loom.png")
print(wordBank)
for word in wordBank:
    getEditDistance(word)
    
wordBank = extract_text_easyocr("C:\\Users\\paxtcogh\\Desktop\\Projects\\OCR\\craftingTable.png")
print(wordBank)
for word in wordBank:
    getEditDistance(word)
    
print()
print(datetime.now() - start)