import readline
import sys
from settings import OUT_DIR, INPUT_FILE_NAME, STOP_FILE_NAME

INPUT_FILE = OUT_DIR / INPUT_FILE_NAME
STOP_FILE = OUT_DIR / STOP_FILE_NAME

def load_prompts():
    lines = INPUT_FILE.read_text(encoding="utf-8-sig").splitlines() + [""]
    prompts = []
    current = []
    for line in lines:
        if line.strip():
            current.append(line.strip())
        elif current:
            prompts.append(" ".join(current))
            current = []
    if not prompts:
        sys.exit(f"No prompts found in {INPUT_FILE}")
    return prompts

def choose_prompts(label):
    answer = input(f"{label} (empty to use {INPUT_FILE_NAME}): ").strip()
    return [answer] if answer else load_prompts()

def run_all(items, job):
    failed = []
    for number, item in enumerate(items, 1):
        if STOP_FILE.is_file():
            STOP_FILE.unlink()
            sys.exit(f"Stop file found and deleted, not starting job {number} of {len(items)}")
        if not job(item):
            failed.append(number)
    if failed:
        sys.exit(f"Jobs that failed: {', '.join(str(number) for number in failed)}")
    print(f"\nAll {len(items)} jobs finished")
