from pathlib import Path

def should_skip(path):
    return ".git" in Path(path).parts

paths = [
    "repo/.git/config",
    "repo/src/main.py",
    "repo/subdir/.git/hooks/pre-commit",
]

for p in paths:
    if should_skip(p):
        print("skip:", p)
        continue
    print("process:", p)