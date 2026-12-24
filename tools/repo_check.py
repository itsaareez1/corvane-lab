#!/usr/bin/env python3
"""Static checks on the repository. Run from its top folder:

    python3 -B tools/repo_check.py

It starts no container and touches no network. It checks that
  1. no file is larger than 5 MB,
  2. no file holds a path into a macOS home folder (lab accounts
     live under /home, so such a path came from the author's computer),
  3. every shell script passes `bash -n`,
  4. every Python file parses,
  5. every Compose file is valid YAML (when PyYAML is installed),
  6. every challenge has a flag hash, and no file holds a flag in clear.
Folders named in .gitignore are skipped.
"""
import ast, hashlib, os, re, subprocess, sys

SKIP = ("lab/ci/downloads", "lab/dfir/dl", "lab/emu/files", "mobile/.tools",
        "mobile/.phone", "mobile/out", ".git")
NOT_PUBLISHED = {"scripts/ch36/cal.py", "scripts/ch36/land.sh",
                 "scripts/ch36/score.py"}
HOME = re.compile(r"/Users/(?!Shared\b|you\b|me\b|[A-Z<\[{$*.])"
                  r"[a-z][a-z0-9_.-]{2,}/")
problems = []

def files():
    for root, dirs, names in os.walk("."):
        rel = os.path.relpath(root, ".")
        dirs[:] = [d for d in dirs if d != "__pycache__" and not any(
            os.path.normpath(os.path.join(rel, d)).startswith(s)
            for s in SKIP)]
        for n in names:
            p = os.path.normpath(os.path.join(rel, n))
            if p not in NOT_PUBLISHED and n != ".DS_Store":
                yield p

def text(p):
    try:
        return open(p, encoding="utf-8").read()
    except (UnicodeDecodeError, OSError):
        return None

hashes = set(re.findall(r'"([0-9a-f]{64})"', open("tools/check_flag.py").read()))
numbers = set(re.findall(r'"(\d\d)": "[0-9a-f]{64}"',
                         open("tools/check_flag.py").read()))
count = 0
for p in files():
    count += 1
    if os.path.getsize(p) > 5 * 1024 * 1024:
        problems.append(f"large file: {p}")
        continue
    t = text(p)
    if t is None:
        continue
    m = HOME.search(t)
    if m:
        problems.append(f"home-folder path in {p}")
    for flag in re.findall(r"CORVANE\{[^}\n]{1,120}\}", t):
        if hashlib.sha256(flag.encode()).hexdigest() in hashes:
            problems.append(f"flag in clear: {p}")
    if p.endswith(".sh"):
        r = subprocess.run(["bash", "-n", p], capture_output=True, text=True)
        if r.returncode:
            problems.append(f"bash -n: {p}: {r.stderr.strip()[:120]}")
    if p.endswith(".py"):
        try:
            ast.parse(t)
        except SyntaxError as e:
            problems.append(f"python syntax: {p}: line {e.lineno}")
    if re.search(r"(^|/)compose[^/]*\.ya?ml$", p):
        try:
            import yaml

            class Compose(yaml.SafeLoader):
                """Docker Compose's own tags for merging files."""

            def plain(loader, node):
                if isinstance(node, yaml.MappingNode):
                    return loader.construct_mapping(node, deep=True)
                if isinstance(node, yaml.SequenceNode):
                    return loader.construct_sequence(node, deep=True)
                return loader.construct_scalar(node)

            for tag in ("!override", "!reset"):
                Compose.add_constructor(tag, plain)
            yaml.load(t, Loader=Compose)
        except ImportError:
            pass
        except Exception as e:
            problems.append(f"yaml: {p}: {str(e)[:100]}")

for d in sorted(os.listdir("challenges")):
    m = re.fullmatch(r"challenge-(\d\d)", d)
    if m and m.group(1) not in numbers:
        problems.append(f"no flag hash for challenge {m.group(1)}")

print(count, "files checked")
for line in problems:
    print("PROBLEM", line)
print(len(problems), "problem(s)")
sys.exit(1 if problems else 0)
