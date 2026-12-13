import os
import sys
import time
import shutil
import subprocess
import urllib.request
from itertools import groupby
from pathlib import Path
from settings import SD_CPP_URL, HF_URL, SRC_DIR, BUILD_DIR, MODELS_DIR, OUT_DIR, LOG_FILE_NAME, HEADERS, ALIGN, MAX_PIXELS

FILES = {}

def find_sd_cli():
    return next((path for path in BUILD_DIR.rglob("sd-cli") if path.is_file()), None)

def build_sd_cpp():
    subprocess.run(["cmake", "-S", str(SRC_DIR), "-B", str(BUILD_DIR), "-DCMAKE_BUILD_TYPE=Release"], check=True)
    subprocess.run(["cmake", "--build", str(BUILD_DIR), "--config", "Release", "-j", str(os.cpu_count() or 2)], check=True)

def update_sd_cpp():
    subprocess.run(["git", "-C", str(SRC_DIR), "fetch", "--depth", "1", "origin"], check=True)
    subprocess.run(["git", "-C", str(SRC_DIR), "reset", "--hard", "FETCH_HEAD"], check=True)
    subprocess.run(["git", "-C", str(SRC_DIR), "submodule", "update", "--init", "--recursive"], check=True)
    build_sd_cpp()

def ensure_sd_cli():
    sd_cli = find_sd_cli()
    if not sd_cli:
        if not SRC_DIR.exists():
            subprocess.run(["git", "clone", "--depth", "1", "--recurse-submodules", "--shallow-submodules", SD_CPP_URL, str(SRC_DIR)], check=True)
        build_sd_cpp()
        sd_cli = find_sd_cli()
    FILES["sd_cli"] = str(sd_cli)

def download(repo, name):
    destination = MODELS_DIR / repo.replace("/", "--") / Path(name).name
    if not destination.exists():
        destination.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {destination.name}")
        request = urllib.request.Request(f"{HF_URL}/{repo}/resolve/main/{name}", headers=HEADERS)
        with urllib.request.urlopen(request, timeout=60) as response, open(destination, "wb") as handle:
            shutil.copyfileobj(response, handle, 1 << 20)
    return str(destination)

def check_size(width, height):
    if width % ALIGN or height % ALIGN or width * height > MAX_PIXELS:
        sys.exit(f"Size {width}x{height} needs multiples of {ALIGN} and at most {MAX_PIXELS} pixels")

def fit_size(width, height, edge):
    scale = min(edge / max(width, height) if edge else 1.0, (MAX_PIXELS / (width * height)) ** 0.5)
    return max(ALIGN, int(width * scale) // ALIGN * ALIGN), max(ALIGN, int(height * scale) // ALIGN * ALIGN)

def natural_key(path):
    chunks = ((digit, "".join(chars)) for digit, chars in groupby(path.name, str.isdigit))
    return [(0, int(text)) if digit else (1, text.casefold()) for digit, text in chunks]

def list_files(folder, extensions):
    files = [path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in extensions]
    return sorted(files, key=natural_key)

def choose_file(label, folder, extensions):
    files = list_files(folder, extensions)
    if not files:
        sys.exit(f"No matching files found in {folder}")
    if len(files) == 1:
        return files[0]
    for number, path in enumerate(files, 1):
        print(f"{number}. {path.name}")
    choice = input(f"{label} (1): ").strip() or "1"
    if not choice.isdigit() or not 1 <= int(choice) <= len(files):
        sys.exit(f"Invalid choice: {choice}")
    return files[int(choice) - 1]

def make_output(stem, seed):
    return OUT_DIR / f"{stem}_{seed}.png"

def log_result(command, output):
    prompt = " ".join(command[-1].split())
    with open(LOG_FILE_NAME, "a", encoding="utf-8") as handle:
        handle.write(f"{output.name}\n{prompt}\n")

def run_sd(command, output):
    started = time.time()
    result = subprocess.run(command)
    if result.returncode != 0:
        print(f"sd-cli failed with exit code {result.returncode} (-9 means out of memory)")
        return False
    print(f"Saved {output} in {(time.time() - started) / 60:.1f} minutes")
    log_result(command, output)
    return True
