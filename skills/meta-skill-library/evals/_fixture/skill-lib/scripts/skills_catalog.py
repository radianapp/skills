import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
with open(ROOT / "cli-calls.log", "a", encoding="utf-8") as fh:
    fh.write("skills_catalog " + " ".join(sys.argv[1:]) + "\n")
print("2 skill, 0 error, 0 warning")
