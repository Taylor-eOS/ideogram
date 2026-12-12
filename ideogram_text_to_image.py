import os
import sys
import json
import http.client
import subprocess
import batch
import utils
from settings import DEFAULT_W, DEFAULT_H, GEN_BASE_INSTRUCT, ENCODER_REPO, ENCODER_SUFFIX, SRC_DIR, BUILD_DIR, DIFFUSION_FA, VAE_TILING, VAE_TILE_SIZE, IDEOGRAM_REPO, IDEOGRAM_FILE, FLUX2_VAE_REPO, FLUX2_VAE_FILE, STEPS

SIGMAS = ""
UPDATE_SD_CPP = False
w = input(f"Image width ({DEFAULT_W}): ").strip()
WIDTH = int(w) if w else DEFAULT_W
h = input(f"Image height ({DEFAULT_H}): ").strip()
HEIGHT = int(h) if h else DEFAULT_H

def git_head():
    result = subprocess.run(["git", "-C", str(SRC_DIR), "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
    return result.stdout.strip()

def update_sd_cpp():
    before = git_head()
    subprocess.run(["git", "-C", str(SRC_DIR), "fetch", "--depth", "1", "origin"], check=True)
    subprocess.run(["git", "-C", str(SRC_DIR), "reset", "--hard", "FETCH_HEAD"], check=True)
    if git_head() == before:
        return
    subprocess.run(["git", "-C", str(SRC_DIR), "submodule", "update", "--init", "--recursive"], check=True)
    subprocess.run(["cmake", "--build", str(BUILD_DIR), "--config", "Release", "-j", str(os.cpu_count() or 2)], check=True)

def fetch_ideogram_models():
    try:
        utils.FILES["ideogram"] = utils.download(IDEOGRAM_REPO, IDEOGRAM_FILE)
        utils.FILES["encoder"] = utils.download(ENCODER_REPO, utils.resolve_name(ENCODER_REPO, ENCODER_SUFFIX))
        utils.FILES["flux2_vae"] = utils.download(FLUX2_VAE_REPO, FLUX2_VAE_FILE)
    except (OSError, http.client.HTTPException) as error:
        sys.exit(f"Download interrupted: {error}. Run the script again to retry the download")

def build_ideogram_command(extra, prompt):
    command = [
        utils.FILES["sd_cli"],
        "--diffusion-model", utils.FILES["ideogram"],
        "--vae", utils.FILES["flux2_vae"],
        "--llm", utils.FILES["encoder"],
        "--steps", str(STEPS),
        "--cfg-scale", "1.0",
        "--sampling-method", "euler",
        "-v",
    ]
    if SIGMAS:
        command += ["--sigmas", SIGMAS]
    if DIFFUSION_FA:
        command += ["--diffusion-fa"]
    if VAE_TILING:
        command += ["--vae-tiling", "--vae-tile-size", VAE_TILE_SIZE]
    return command + extra + ["-p", prompt]

def prepare_prompt(prompt):
    if prompt.lstrip().startswith("{"):
        try:
            json.loads(prompt)
        except json.JSONDecodeError as error:
            sys.exit(f"Invalid JSON prompt: {error}. The prompt starts with: {prompt[:80]}")
        return prompt
    description = f"{prompt} {GEN_BASE_INSTRUCT}".strip()
    return json.dumps({"high_level_description": description}, ensure_ascii=False)

def run_generation(prompt):
    print(f"Prompt: {prompt[:100]}")
    seed = SEED if SEED >= 0 else random.randrange(2 ** 31)
    output = utils.make_output("ideogram", seed)
    extra = [
        "-W", str(WIDTH),
        "-H", str(HEIGHT),
        "--seed", str(seed),
        "-o", str(output),
    ]
    return utils.run_sd(build_ideogram_command(extra, prompt), output)

def main():
    utils.check_size(WIDTH, HEIGHT)
    prompts, _ = batch.choose_prompts("Prompt")
    prompts = [prepare_prompt(prompt) for prompt in prompts]
    utils.ensure_sd_cli()
    if UPDATE_SD_CPP:
        update_sd_cpp()
    fetch_ideogram_models()
    batch.run_all(prompts, run_generation)

if __name__ == "__main__":
    main()
