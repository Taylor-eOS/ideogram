import json
import random
import utils
from settings import GEN_BASE_INSTRUCT, ENCODER_REPO, ENCODER_FILE, DIFFUSION_FA, VAE_TILING, VAE_TILE_SIZE, IDEOGRAM_REPO, IDEOGRAM_FILE, FLUX2_VAE_REPO, FLUX2_VAE_FILE, STEPS, SEED, SIGMAS, UPDATE_SD_CPP

def fetch_ideogram_models():
    utils.FILES["ideogram"] = utils.download(IDEOGRAM_REPO, IDEOGRAM_FILE)
    utils.FILES["encoder"] = utils.download(ENCODER_REPO, ENCODER_FILE)
    utils.FILES["flux2_vae"] = utils.download(FLUX2_VAE_REPO, FLUX2_VAE_FILE)

def prepare_runtime():
    utils.ensure_sd_cli()
    if UPDATE_SD_CPP:
        utils.update_sd_cpp()
    fetch_ideogram_models()

def prepare_prompt(prompt, wrap, instruction=GEN_BASE_INSTRUCT):
    if prompt.startswith("{"):
        json.loads(prompt)
        return prompt
    if wrap:
        return json.dumps({"high_level_description": f"{prompt} {instruction}"}, ensure_ascii=False)
    return prompt

def build_ideogram_command(prompt, seed, output, width, height, references):
    command = [
        utils.FILES["sd_cli"],
        "--diffusion-model", utils.FILES["ideogram"],
        "--vae", utils.FILES["flux2_vae"],
        "--llm", utils.FILES["encoder"],
        "--steps", str(STEPS),
        "--cfg-scale", "1.0",
        "--sampling-method", "euler",
        "-W", str(width),
        "-H", str(height),
        "--seed", str(seed),
        "-o", str(output),
        "-v",
    ]
    for reference in references:
        command += ["-r", str(reference)]
    if SIGMAS:
        command += ["--sigmas", SIGMAS]
    if DIFFUSION_FA:
        command += ["--diffusion-fa"]
    if VAE_TILING:
        command += ["--vae-tiling", "--vae-tile-size", VAE_TILE_SIZE]
    return command + ["-p", prompt]

def run_generation(prompt, stem, width, height, references):
    print(f"Prompt: {prompt[:200]}")
    seed = SEED if SEED >= 0 else random.randrange(2 ** 31)
    output = utils.make_output(stem, seed)
    command = build_ideogram_command(prompt, seed, output, width, height, references)
    succeeded = utils.run_sd(command, output)
    if succeeded and not references:
        utils.log_result(command, output)
    return succeeded
