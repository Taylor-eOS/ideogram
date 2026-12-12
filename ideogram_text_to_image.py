import json
import random
import subprocess
import batch
import utils
from settings import DEFAULT_W, DEFAULT_H, GEN_BASE_INSTRUCT, ENCODER_REPO, ENCODER_FILE, SRC_DIR, DIFFUSION_FA, VAE_TILING, VAE_TILE_SIZE, IDEOGRAM_REPO, IDEOGRAM_FILE, FLUX2_VAE_REPO, FLUX2_VAE_FILE, STEPS, SEED

SIGMAS = ""
UPDATE_SD_CPP = False
WIDTH = int(input(f"Image width ({DEFAULT_W}): ").strip() or DEFAULT_W)
HEIGHT = int(input(f"Image height ({DEFAULT_H}): ").strip() or DEFAULT_H)

def update_sd_cpp():
    subprocess.run(["git", "-C", str(SRC_DIR), "fetch", "--depth", "1", "origin"], check=True)
    subprocess.run(["git", "-C", str(SRC_DIR), "reset", "--hard", "FETCH_HEAD"], check=True)
    subprocess.run(["git", "-C", str(SRC_DIR), "submodule", "update", "--init", "--recursive"], check=True)
    utils.build_sd_cpp()

def fetch_ideogram_models():
    utils.FILES["ideogram"] = utils.download(IDEOGRAM_REPO, IDEOGRAM_FILE)
    utils.FILES["encoder"] = utils.download(ENCODER_REPO, ENCODER_FILE)
    utils.FILES["flux2_vae"] = utils.download(FLUX2_VAE_REPO, FLUX2_VAE_FILE)

def build_ideogram_command(prompt, seed, output):
    command = [
        utils.FILES["sd_cli"],
        "--diffusion-model", utils.FILES["ideogram"],
        "--vae", utils.FILES["flux2_vae"],
        "--llm", utils.FILES["encoder"],
        "--steps", str(STEPS),
        "--cfg-scale", "1.0",
        "--sampling-method", "euler",
        "-W", str(WIDTH),
        "-H", str(HEIGHT),
        "--seed", str(seed),
        "-o", str(output),
        "-v",
    ]
    if SIGMAS:
        command += ["--sigmas", SIGMAS]
    if DIFFUSION_FA:
        command += ["--diffusion-fa"]
    if VAE_TILING:
        command += ["--vae-tiling", "--vae-tile-size", VAE_TILE_SIZE]
    return command + ["-p", prompt]

def prepare_prompt(prompt):
    if prompt.startswith("{"):
        json.loads(prompt)
        return prompt
    return json.dumps({"high_level_description": f"{prompt} {GEN_BASE_INSTRUCT}"}, ensure_ascii=False)

def run_generation(prompt):
    print(f"Prompt: {prompt[:100]}")
    seed = SEED if SEED >= 0 else random.randrange(2 ** 31)
    output = utils.make_output("ideogram", seed)
    return utils.run_sd(build_ideogram_command(prompt, seed, output), output)

def main():
    utils.check_size(WIDTH, HEIGHT)
    prompts = [prepare_prompt(prompt) for prompt in batch.choose_prompts("Prompt")]
    utils.ensure_sd_cli()
    if UPDATE_SD_CPP:
        update_sd_cpp()
    fetch_ideogram_models()
    batch.run_all(prompts, run_generation)

if __name__ == "__main__":
    main()
