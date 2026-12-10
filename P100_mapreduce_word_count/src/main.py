import shutil
import string
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"
INPUT_DIR = ACTIVITY_DIR / "temp" / "input"
OUTPUT_DIR = ACTIVITY_DIR / "temp" / "output"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"


def _reset_dir(directory: Path) -> None:
    if directory.exists():
        shutil.rmtree(directory)
    directory.mkdir(parents=True, exist_ok=True)


def main():
    _reset_dir(INPUT_DIR)
    _reset_dir(OUTPUT_DIR)
    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)

    copies = 1000
    for file_path in sorted(DATA_DIR.glob("*.txt")):
        text = file_path.read_text(encoding="utf-8")
        stem = file_path.stem
        for idx in range(1, copies + 1):
            (INPUT_DIR / f"{stem}_{idx:05d}.txt").write_text(text, encoding="utf-8")

    translator = str.maketrans("", "", string.punctuation)
    pairs = []
    for input_file in sorted(INPUT_DIR.glob("*.txt")):
        for line in input_file.read_text(encoding="utf-8").splitlines():
            cleaned = line.lower().translate(translator)
            for word in cleaned.split():
                pairs.append((word, 1))

    pairs.sort()

    reduced = []
    for key, value in pairs:
        if reduced and reduced[-1][0] == key:
            reduced[-1] = (key, reduced[-1][1] + value)
        else:
            reduced.append((key, value))

    output_lines = "".join(f"{key}\t{value}\n" for key, value in reduced)
    for target_dir in (OUTPUT_DIR, SUBMISSION_DIR):
        (target_dir / "part-00000").write_text(output_lines, encoding="utf-8")
        (target_dir / "_SUCCESS").write_text("", encoding="utf-8")


if __name__ == "__main__":
    main()
