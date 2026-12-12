import readline
import sys
from pathlib import Path
from settings import INPUT_FILE_NAME, STOP_FILE_NAME

INPUT_FILE = Path(__file__).resolve().parent / INPUT_FILE_NAME
STOP_FILE = Path(__file__).resolve().parent / STOP_FILE_NAME

def load_prompts():
    if not INPUT_FILE.is_file():
        sys.exit(f"Input file not found: {INPUT_FILE}")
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

def choose_prompts(label, first_only=False):
    hint = "use first list prompt" if first_only else "use prompt list"
    answer = input(f"{label} ({hint}): ").strip()
    if answer:
        return [answer], False
    prompts = load_prompts()
    return (prompts[:1] if first_only else prompts), True

def remove_stop_file():
    try:
        STOP_FILE.unlink(missing_ok=True)
    except OSError as error:
        print(f"Could not delete {STOP_FILE}: {error}")

def run_all(items, job):
    failed = []
    for number, item in enumerate(items, 1):
        if STOP_FILE.is_file():
            remove_stop_file()
            sys.exit(f"Stop file found and deleted, not starting job {number} of {len(items)}")
        if not job(item):
            failed.append(number)
    if failed:
        sys.exit(f"Jobs that failed: {', '.join(str(number) for number in failed)}")
    print(f"\nAll {len(items)} jobs finished")
