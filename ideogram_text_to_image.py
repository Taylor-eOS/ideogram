import batch
import ideogram
import utils
from settings import DEFAULT_W, DEFAULT_H

WIDTH = int(input(f"Image width ({DEFAULT_W}): ").strip() or DEFAULT_W)
HEIGHT = int(input(f"Image height ({DEFAULT_H}): ").strip() or DEFAULT_H)

def run_generation(prompt):
    return ideogram.run_generation(prompt, "ideogram", WIDTH, HEIGHT, [])

def main():
    utils.check_size(WIDTH, HEIGHT)
    prompts = [ideogram.prepare_prompt(prompt, wrap=True) for prompt in batch.choose_prompts("Prompt")]
    ideogram.prepare_runtime()
    batch.run_all(prompts, run_generation)

if __name__ == "__main__":
    main()
