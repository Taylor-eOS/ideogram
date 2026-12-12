from pathlib import Path
from PIL import Image
import batch
import ideogram
import utils

EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

def image_size(path):
    with Image.open(path) as image:
        return image.size

REFERENCES = [utils.choose_file("Image to edit", Path(__file__).resolve().parent, EXTENSIONS)]
EDGE = int(input("Longest edge pixels (keep size): ").strip() or 0)
WIDTH, HEIGHT = utils.fit_size(*image_size(REFERENCES[0]), EDGE)

def run_generation(prompt):
    return ideogram.run_generation(prompt, "ideogram_edit", WIDTH, HEIGHT, REFERENCES)

def main():
    prompts = [ideogram.prepare_prompt(prompt, wrap=False) for prompt in batch.choose_prompts("Edit instruction")]
    ideogram.prepare_runtime()
    batch.run_all(prompts, run_generation)

if __name__ == "__main__":
    main()
