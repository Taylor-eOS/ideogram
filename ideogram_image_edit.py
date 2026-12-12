from pathlib import Path
from PIL import Image
import batch
import ideogram
import utils

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

def image_size(path):
    with Image.open(path) as image:
        return image.size

REFERENCES = [utils.choose_file("Image to edit", Path(__file__).resolve().parent, EXTENSIONS)]
WIDTH, HEIGHT = image_size(REFERENCES[0])

def run_generation(prompt):
    return ideogram.run_generation(prompt, REFERENCES[0].stem, WIDTH, HEIGHT, REFERENCES)

def main():
    utils.check_size(WIDTH, HEIGHT)
    prompts = [ideogram.prepare_prompt(prompt, wrap=False) for prompt in batch.choose_prompts("Edit instruction")]
    ideogram.prepare_runtime()
    batch.run_all(prompts, run_generation)

if __name__ == "__main__":
    main()
