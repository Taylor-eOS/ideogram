import sys
from itertools import groupby
from pathlib import Path
from PIL import Image
import batch
import ideogram
import utils
from settings import ALIGN, MAX_PIXELS

EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

def natural_key(path):
    chunks = ((digit, "".join(chars)) for digit, chars in groupby(path.name, str.isdigit))
    return [(0, int(text)) if digit else (1, text.casefold()) for digit, text in chunks]

def list_images():
    folder = Path(__file__).resolve().parent
    images = [path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in EXTENSIONS]
    return sorted(images, key=natural_key)

def choose_image():
    images = list_images()
    if not images:
        sys.exit("No images found in the script folder")
    for number, image in enumerate(images, 1):
        print(f"{number}. {image.name}")
    choice = input("Image to edit (number): ").strip()
    if not choice.isdigit() or not 1 <= int(choice) <= len(images):
        sys.exit(f"Invalid choice: {choice}")
    return images[int(choice) - 1]

REFERENCES = [choose_image()]
EDGE = int(input("Longest edge pixels (blank keeps image size): ").strip() or 0)

def check_references():
    if not REFERENCES[0].is_file():
        sys.exit(f"Image not found: {REFERENCES[0]}")

def output_size():
    with Image.open(REFERENCES[0]) as image:
        width, height = image.size
    scale = min(EDGE / max(width, height) if EDGE else 1.0, (MAX_PIXELS / (width * height)) ** 0.5)
    return max(ALIGN, int(width * scale) // ALIGN * ALIGN), max(ALIGN, int(height * scale) // ALIGN * ALIGN)

def run_generation(prompt):
    width, height = output_size()
    return ideogram.run_generation(prompt, "ideogram_edit", width, height, REFERENCES)

def main():
    check_references()
    utils.check_size(*output_size())
    prompts = [ideogram.prepare_prompt(prompt, wrap=False) for prompt in batch.choose_prompts("Edit instruction")]
    ideogram.prepare_runtime()
    batch.run_all(prompts, run_generation)

if __name__ == "__main__":
    main()
