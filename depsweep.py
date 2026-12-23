#!/usr/bin/env python3
"""zulaf: find and delete stale dependency folders in your projects."""
import argparse
import os
import shutil
import sys
import time

# folder name -> files in the parent that prove it can be rebuilt
KINDS = {
    "node_modules": ("package.json",),
    ".venv": ("requirements.txt", "pyproject.toml", "Pipfile"),
    "venv": ("requirements.txt", "pyproject.toml", "Pipfile"),
    "target": ("Cargo.toml", "pom.xml"),
    "vendor": ("composer.json", "go.mod", "Gemfile"),
}
SKIP = {".git", ".hg", ".svn"}


def last_touched(project):
    """Newest mtime of any file in the project, ignoring dependency folders."""
    newest = 0.0
    for root, dirs, files in os.walk(project):
        dirs[:] = [d for d in dirs if d not in KINDS and d not in SKIP]
        for name in files:
            try:
                newest = max(newest, os.lstat(os.path.join(root, name)).st_mtime)
            except OSError:
                pass
    return newest


def size_of(path):
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            try:
                total += os.lstat(os.path.join(root, name)).st_size
            except OSError:
                pass
    return total


def find(base):
    for root, dirs, files in os.walk(base):
        for name in list(dirs):
            if name in SKIP:
                dirs.remove(name)
            elif name in KINDS:
                dirs.remove(name)
                path = os.path.join(root, name)
                if not os.path.islink(path) and any(m in files for m in KINDS[name]):
                    yield root, path


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1000 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1000


def main():
    ap = argparse.ArgumentParser(prog="depsweep.py", description="Clean up stale dependency folders.")
    ap.add_argument("base", help="folder that holds your projects")
    ap.add_argument("--days", type=int, default=90, help="untouched for this long (default 90)")
    ap.add_argument("--only", action="append", choices=KINDS, help="limit to a folder name")
    ap.add_argument("--delete", action="store_true", help="really delete; without it nothing changes")
    ap.add_argument("--yes", action="store_true", help="do not ask before deleting")
    args = ap.parse_args()
    if args.days < 0:
        ap.error("--days cannot be negative")
    if not os.path.isdir(args.base):
        ap.error(f"{args.base} is not a folder")
    now, stale, fresh, ages = time.time(), [], 0, {}
    for project, path in find(os.path.abspath(args.base)):
        if args.only and os.path.basename(path) not in args.only:
            continue
        if project not in ages:
            ages[project] = (now - last_touched(project)) / 86400
        if ages[project] < args.days:
            fresh += 1
            continue
        stale.append((size_of(path), int(ages[project]), path))
    stale.sort(reverse=True)
    for size, age, path in stale:
        print(f"{human(size):>10}  {age:>5}d  {os.path.relpath(path, args.base)}")
    total = human(sum(s for s, _, _ in stale))
    print(f"{len(stale)} stale folder(s), {total}; {fresh} recent one(s) left alone")
    if not args.delete:
        print("dry run: add --delete to remove them")
        return 0
    if not stale:
        return 0
    if not args.yes:
        try:
            answer = input(f"Delete {len(stale)} folder(s)? Type yes: ")
        except EOFError:
            answer = ""
        if answer.strip() != "yes":
            print("\nnothing deleted")
            return 1
    failed = 0
    for _, _, path in stale:
        try:
            shutil.rmtree(path)
            print(f"deleted {path}")
        except OSError as exc:
            failed += 1
            print(f"could not delete {path}: {exc}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
