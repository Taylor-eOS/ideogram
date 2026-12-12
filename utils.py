import os
import sys
import json
import time
import shutil
import random
import subprocess
import urllib.request
from pathlib import Path
from settings import SD_CPP_URL, HF_URL, SRC_DIR, BUILD_DIR, MODELS_DIR, OUT_DIR, LOG_FILE_NAME, HEADERS, ALIGN, MAX_PIXELS, SEED

FILES = {}

def find_sd_cli():
    return next((path for path in BUILD_DIR.rglob("sd-cli") if path.is_file()), None)

def ensure_sd_cli():
    sd_cli = find_sd_cli()
    if not sd_cli:
        missing = [tool for tool in ("git", "cmake", "make", "c++") if shutil.which(tool) is None]
        if missing:
            sys.exit(f"Missing build tools: {', '.join(missing)}. Run: sudo apt install git cmake build-essential")
        if not SRC_DIR.exists():
            subprocess.run(["git", "clone", "--depth", "1", "--recurse-submodules", "--shallow-submodules", SD_CPP_URL, str(SRC_DIR)], check=True)
        subprocess.run(["cmake", "-S", str(SRC_DIR), "-B", str(BUILD_DIR), "-DCMAKE_BUILD_TYPE=Release"], check=True)
        subprocess.run(["cmake", "--build", str(BUILD_DIR), "--config", "Release", "-j", str(os.cpu_count() or 2)], check=True)
        sd_cli = find_sd_cli()
        if not sd_cli:
            sys.exit("The build finished but sd-cli was not found")
    FILES["sd_cli"] = str(sd_cli)

def list_repo_files(repo):
    request = urllib.request.Request(f"{HF_URL}/api/models/{repo}", headers=HEADERS)
    with urllib.request.urlopen(request, timeout=60) as response:
        return [item["rfilename"] for item in json.load(response)["siblings"]]

def find_local_names(repo, suffix, prefix):
    folder = MODELS_DIR / repo.replace("/", "--")
    if not folder.is_dir():
        return []
    return [path.name for path in folder.iterdir() if path.is_file() and path.name.startswith(prefix) and path.name.endswith(suffix)]

def resolve_name(repo, suffix, prefix=""):
    local = find_local_names(repo, suffix, prefix)
    if len(local) == 1:
        return local[0]
    names = list_repo_files(repo)
    matches = [name for name in names if Path(name).name.startswith(prefix) and name.endswith(suffix)]
    if len(matches) != 1:
        sys.exit(f"{repo}: expected one file starting with '{prefix}' and ending with '{suffix}', found {matches}. Files in the repo: {names}")
    return matches[0]

def download(repo, name):
    destination = MODELS_DIR / repo.replace("/", "--") / Path(name).name
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        return str(destination)
    partial = destination.with_name(destination.name + ".part")
    print(f"Downloading {destination.name}")
    request = urllib.request.Request(f"{HF_URL}/{repo}/resolve/main/{name}", headers=HEADERS)
    with urllib.request.urlopen(request, timeout=60) as response, open(partial, "wb") as handle:
        shutil.copyfileobj(response, handle, 1 << 20)
    partial.replace(destination)
    return str(destination)

def check_size(width, height):
    if width <= 0 or height <= 0 or width % ALIGN or height % ALIGN:
        sys.exit(f"The size {width}x{height} is not allowed, both sides must be positive multiples of {ALIGN}")
    if width * height > MAX_PIXELS:
        sys.exit(f"The size {width}x{height} has more than {MAX_PIXELS} pixels, raise MAX_PIXELS in settings.py if you want this")

def make_output(stem, seed):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUT_DIR / f"{stem}_{seed}.png"

def log_result(command, output):
    prompt = " ".join(command[-1].split())
    try:
        with open(LOG_FILE_NAME, "a", encoding="utf-8") as handle:
            handle.write(f"{output.name}\n{prompt}\n")
    except OSError as error:
        print(f"Could not write {LOG_FILE_NAME}: {error}")

def run_sd(command, output):
    started = time.time()
    result = subprocess.run(command)
    if result.returncode != 0:
        print(f"sd-cli failed with exit code {result.returncode}. Code -9 means the system ran out of memory")
        return False
    print(f"Saved {output} in {(time.time() - started) / 60:.1f} minutes")
    log_result(command, output)
    return True
