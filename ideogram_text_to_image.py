import batch
import ideogram
import utils
import last_values_helper

WIDTH = int(last_values_helper.ask_last("Image width", "width"))
HEIGHT = int(last_values_helper.ask_last("Image height", "height"))

def run_generation(prompt):
    return ideogram.run_generation(prompt, "ideogram", WIDTH, HEIGHT, [])

def main():
    utils.check_size(WIDTH, HEIGHT)
    prompts = [ideogram.prepare_prompt(prompt, wrap=True) for prompt in batch.choose_prompts("Prompt")]
    ideogram.prepare_runtime()
    batch.run_all(prompts, run_generation)

if __name__ == "__main__":
    main()
