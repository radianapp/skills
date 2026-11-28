import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
with open(ROOT / "cli-calls.log", "a", encoding="utf-8") as fh:
    fh.write("skills_check " + " ".join(sys.argv[1:]) + "\n")
print("0 HIGH, 0 MEDIUM, 0 LOW")
