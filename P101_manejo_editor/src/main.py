import glob
import os.path
import string
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_FOLDER = ACTIVITY_DIR / "data"
INPUT_FOLDER = ACTIVITY_DIR / "temp" / "input"
OUTPUT_FOLDER = ACTIVITY_DIR / "temp" / "output"
SUBMISSION_FOLDER = ACTIVITY_DIR / "submission"


def main():
    if os.path.exists(INPUT_FOLDER):
        for file in glob.glob(f"{INPUT_FOLDER}/*"):
            os.remove(file)
    else:
        os.makedirs(INPUT_FOLDER, exist_ok=True)

    n = 1000
    for file in sorted(glob.glob(f"{DATA_FOLDER}/*")):
        with open(file, "r", encoding="utf-8") as f:
            text = f.read()

        raw_filename_with_extension = os.path.basename(file)
        raw_filename_without_extension = os.path.splitext(raw_filename_with_extension)[0]
        for i in range(1, n + 1):
            new_filename = f"{raw_filename_without_extension}_{i:05d}.txt"
            with open(INPUT_FOLDER / new_filename, "w", encoding="utf-8") as f2:
                f2.write(text)

    sequence = []
    for file in sorted(glob.glob(f"{INPUT_FOLDER}/*")):
        with open(file, "r", encoding="utf-8") as f:
            for line in f:
                sequence.append((file, line))

    translator = str.maketrans("", "", string.punctuation)
    pairs_sequence = []
    for _, line in sequence:
        cleaned = line.lower().translate(translator).replace("\n", "")
        pairs_sequence.extend((word, 1) for word in cleaned.split())

    pairs_sequence = sorted(pairs_sequence)

    result = []
    for key, value in pairs_sequence:
        if result and result[-1][0] == key:
            result[-1] = (key, result[-1][1] + value)
        else:
            result.append((key, value))

    if os.path.exists(OUTPUT_FOLDER):
        for file in glob.glob(f"{OUTPUT_FOLDER}/*"):
            os.remove(file)
    else:
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    SUBMISSION_FOLDER.mkdir(parents=True, exist_ok=True)

    for folder in (OUTPUT_FOLDER, SUBMISSION_FOLDER):
        with open(folder / "part-00000", "w", encoding="utf-8") as f:
            for key, value in result:
                f.write(f"{key}\t{value}\n")
        with open(folder / "_SUCCESS", "w", encoding="utf-8") as f:
            f.write("")


if __name__ == "__main__":
    main()
