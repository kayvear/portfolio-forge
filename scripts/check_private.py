"""Stop private words from reaching this public repo.

The words live in private/blocked-words.txt, which git ignores: one word or
phrase per line, `#` for comments, and a trailing `*` to match any ending.
Words joined by underscores or punctuation, as in code, are matched too.
Matches are reported by location only, so the output is safe to share.

    python3 scripts/check_private.py                  check every file git would commit
    python3 scripts/check_private.py --staged         check staged files
    python3 scripts/check_private.py --message FILE   check a commit message
    python3 scripts/check_private.py --install        run both checks on every commit

Exit codes: 0 clean, 1 private word found, 2 the check could not run.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

HOOKS = {
    "pre-commit": '#!/bin/sh\nexec python3 "$(git rev-parse --show-toplevel)'
    '/scripts/check_private.py" --staged\n',
    "commit-msg": '#!/bin/sh\nexec python3 "$(git rev-parse --show-toplevel)'
    '/scripts/check_private.py" --message "$1"\n',
}


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def git_common_dir() -> Path:
    """The main checkout's .git folder, even when run from a worktree."""
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").decode().strip())


def load_pattern(path: Path) -> re.Pattern[str]:
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    words = [line for line in lines if line and not line.startswith("#")]
    if not words:
        raise ValueError(f"{path} has no words in it")
    parts = []
    for word in words:
        body = r"[\W_]+".join(re.escape(piece) for piece in word.removesuffix("*").split())
        parts.append(rf"(?<![^\W_]){body}" + ("" if word.endswith("*") else r"(?![^\W_])"))
    return re.compile("|".join(parts), re.IGNORECASE)


def find(pattern: re.Pattern[str], name: str, text: str) -> list[str]:
    return [f"{name}:{text.count(chr(10), 0, m.start()) + 1}" for m in pattern.finditer(text)]


def paths(*args: str) -> list[str]:
    return [p for p in git(*args, "-z").decode().split("\0") if p]


def check_files(pattern: re.Pattern[str], staged: bool) -> list[str]:
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    if staged:
        names = paths("diff", "--cached", "--name-only", "--diff-filter=d")
    else:
        names = paths(
            "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "--full-name"
        )
    hits = []
    for number, name in enumerate(names, start=1):
        if pattern.search(name):
            hits.append(f"file name (file {number} of {len(names)})")
            continue
        if staged:
            content = git("show", f":{name}")
        elif (root / name).is_file():
            content = (root / name).read_bytes()
        else:
            continue
        # Dropping null bytes lets the check read UTF-16 text as well.
        text = content.replace(b"\0", b"").decode("utf-8", errors="ignore")
        hits += find(pattern, name, text)
    return hits


def install() -> None:
    if subprocess.run(["git", "config", "core.hooksPath"], capture_output=True).stdout.strip():
        raise ValueError("git's core.hooksPath is set, so hooks in .git/hooks would never run")
    folder = git_common_dir() / "hooks"
    folder.mkdir(exist_ok=True)
    for name, script in HOOKS.items():
        hook = folder / name
        if hook.exists() and hook.read_text() != script:
            raise ValueError(f"{hook} already exists; not overwriting it")
        hook.write_text(script)
        hook.chmod(0o755)
    print("Private word check will run on every commit.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check for private words.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--staged", action="store_true", help="check staged files")
    mode.add_argument("--message", type=Path, metavar="FILE", help="check a commit message")
    mode.add_argument("--install", action="store_true", help="run on every commit")
    args = parser.parse_args()

    try:
        pattern = load_pattern(git_common_dir().parent / "private" / "blocked-words.txt")
        if args.install:
            install()
            return 0
        if args.message:
            hits = find(pattern, "commit message", args.message.read_text(encoding="utf-8"))
        else:
            hits = check_files(pattern, args.staged)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Private word check could not run: {error}", file=sys.stderr)
        return 2

    if hits:
        print("Private words found:", *sorted(set(hits)), sep="\n  ", file=sys.stderr)
        return 1
    print("No private words found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
