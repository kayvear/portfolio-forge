import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "check_private.py"
WORD = "zorblatt"  # made up
# Inherited GIT_* variables could point these tests at the real repo.
ENV = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")} | {
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}

# File content, commit message, where the word should be reported.
PLANTED = pytest.mark.parametrize(
    ("content", "message", "location"),
    [
        ("clean\nZorBlatt here\n", "Add notes", "notes.txt:2"),
        ("clean\n", "Add ZorBlatt notes", "commit message:1"),
    ],
    ids=["file", "message"],
)


def run(repo, *command):
    return subprocess.run(command, cwd=repo, env=ENV, capture_output=True, text=True)


def check(repo, *args):
    return run(repo, sys.executable, "scripts/check_private.py", *args)


def commit(repo, message):
    return run(repo, "git", "commit", "-m", message)


def stage(repo, content):
    (repo / "notes.txt").write_text(content)
    run(repo, "git", "add", "notes.txt").check_returncode()


def has_commit(repo):
    return run(repo, "git", "rev-parse", "--verify", "HEAD").returncode == 0


def assert_word_hidden(result):
    assert WORD not in (result.stdout + result.stderr).lower()


@pytest.fixture
def repo(tmp_path):
    run(tmp_path, "git", "init").check_returncode()
    (tmp_path / "scripts").mkdir()
    shutil.copy(SCRIPT, tmp_path / "scripts")
    (tmp_path / ".gitignore").write_text("private/\n")
    (tmp_path / "private").mkdir()
    (tmp_path / "private" / "blocked-words.txt").write_text(f"{WORD}\n")
    return tmp_path


def test_clean_files_pass(repo):
    (repo / "notes.txt").write_text("clean\n")
    result = check(repo)
    assert result.returncode == 0, result.stderr


def test_word_in_file_is_reported_by_location(repo):
    (repo / "notes.txt").write_text("clean\nZorBlatt here\n")
    result = check(repo)
    assert result.returncode == 1
    assert "notes.txt:2" in result.stderr


def test_hooks_allow_clean_commit(repo):
    assert check(repo, "--install").returncode == 0
    stage(repo, "clean\n")
    result = commit(repo, "Add notes")
    assert result.returncode == 0, result.stderr
    assert has_commit(repo)


@PLANTED
def test_hooks_block_planted_word(repo, content, message, location):
    assert check(repo, "--install").returncode == 0
    stage(repo, content)
    result = commit(repo, message)
    assert result.returncode != 0
    assert location in result.stderr
    assert not has_commit(repo)
    assert_word_hidden(result)


@PLANTED
def test_planted_word_commits_without_hooks(repo, content, message, location):
    stage(repo, content)
    assert commit(repo, message).returncode == 0
    assert has_commit(repo)


@pytest.mark.parametrize("place", ["content", "file name", "message"])
def test_output_never_contains_word(repo, place):
    args = []
    if place == "content":
        (repo / "notes.txt").write_text("ZorBlatt\n")
    elif place == "file name":
        (repo / "ZorBlatt.txt").write_text("clean\n")
    else:
        (repo / "private" / "message.txt").write_text("ZorBlatt\n")
        args = ["--message", "private/message.txt"]
    result = check(repo, *args)
    assert result.returncode == 1
    assert_word_hidden(result)


@pytest.mark.parametrize(
    ("entry", "text", "code"),
    [
        ("zorbl*", "zorbl", 1),
        ("zorbl*", "zorblatt", 1),
        ("zorbl*", "xzorbl", 0),
        ("zorbl", "zorbl", 1),
        ("zorbl", "zorblatt", 0),
    ],
)
def test_word_boundaries(repo, entry, text, code):
    (repo / "private" / "blocked-words.txt").write_text(f"{entry}\n")
    (repo / "notes.txt").write_text(f"{text}\n")
    assert check(repo).returncode == code


@pytest.mark.parametrize("args", [[], ["--staged"], ["--message", "message.txt"]])
def test_missing_word_list_cannot_run(repo, args):
    (repo / "message.txt").write_text("clean\n")
    (repo / "private" / "blocked-words.txt").unlink()
    result = check(repo, *args)
    assert result.returncode == 2
    assert "could not run" in result.stderr


def test_hooks_block_commit_when_word_list_is_missing(repo):
    assert check(repo, "--install").returncode == 0
    (repo / "private" / "blocked-words.txt").unlink()
    stage(repo, "clean\n")
    result = commit(repo, "Add notes")
    assert result.returncode != 0
    assert "could not run" in result.stderr
    assert not has_commit(repo)


@pytest.mark.parametrize("problem", ["missing list", "empty list", "hooks path"])
def test_install_refuses_when_check_would_not_work(repo, problem):
    words = repo / "private" / "blocked-words.txt"
    if problem == "missing list":
        words.unlink()
    elif problem == "empty list":
        words.write_text("")
    else:
        run(repo, "git", "config", "core.hooksPath", "elsewhere").check_returncode()
    result = check(repo, "--install")
    assert result.returncode == 2
    assert "could not run" in result.stderr
    assert not (repo / ".git" / "hooks" / "pre-commit").exists()
    assert not (repo / ".git" / "hooks" / "commit-msg").exists()


@pytest.mark.parametrize(
    ("entry", "text"),
    [
        (WORD, "zorblatt_account = 1"),
        (WORD, "my_zorblatt"),
        (WORD, "ZORBLATT_KEY"),
        ("zorb latt", "Zorb\nLatt"),
        ("zorb latt", "zorb_latt"),
        ("zorb latt", "zorb-latt"),
    ],
)
def test_words_joined_as_in_code_are_found(repo, entry, text):
    (repo / "private" / "blocked-words.txt").write_text(f"# clean\n{entry}\n")
    (repo / "notes.txt").write_text(text)
    assert check(repo).returncode == 1


def test_comments_in_word_list_are_ignored(repo):
    (repo / "private" / "blocked-words.txt").write_text(f"# clean\n{WORD}\n")
    (repo / "notes.txt").write_text("# clean\n")
    assert check(repo).returncode == 0


def test_word_in_joined_file_name_is_found(repo):
    (repo / "zorblatt_notes.txt").write_text("clean\n")
    assert check(repo).returncode == 1


def test_word_in_utf16_file_is_found(repo):
    (repo / "notes.txt").write_text(WORD, encoding="utf-16")
    assert check(repo).returncode == 1


def test_staged_check_reads_staged_version(repo):
    stage(repo, f"{WORD}\n")
    (repo / "notes.txt").write_text("clean\n")
    assert check(repo, "--staged").returncode == 1
