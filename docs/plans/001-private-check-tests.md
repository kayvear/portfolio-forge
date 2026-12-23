# Plan 001: Tests for the private word check

**Goal:** `uv run pytest` proves that the private word check catches planted words, blocks the commit and never prints the word. This covers the last item in Phase 0's "Done when" list.

**Files**
- `tests/test_check_private.py` (new): the fixture, two small helpers and the tests below.
- `scripts/check_private.py`: no change. If a test exposes a bug, build stops and reports it.

**Approach**
- **Run it as a user would.** Tests call the script and `git` with `subprocess`, because exit codes, output and hooks are what matter. No new dependencies.
- **One fixture, `repo`.** In `tmp_path` it runs `git init`, copies the real script to `scripts/check_private.py` (the hooks look for it there), writes a `.gitignore` containing `private/`, and writes `private/blocked-words.txt` with a made-up word, `zorblatt`. Without the `.gitignore`, the check would flag its own word list.
- **Keep it away from the real repo.** The script finds its word list through git, so every subprocess runs with `cwd=repo` and an environment with all inherited `GIT_*` variables removed. Otherwise a test run started from a git hook could reach the real repo and list. Set `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1` so personal git settings (signing, hook paths) can't interfere, and set a made-up author and committer. Keep `PATH`, since the hooks call `python3`.
- **Helpers.** `check(repo, *args)` runs the script with `sys.executable`; `commit(repo, message)` runs `git commit`. Both return the completed process without raising.

**Tests**

| Case | Expected |
|---|---|
| Clean files | Exit 0 |
| Word in a file, in different capitals | Exit 1, output gives `notes.txt:2` |
| Hooks installed, clean file and message | Commit succeeds |
| Hooks installed, word in a staged file, clean message | Commit fails, output gives `notes.txt:2`, no commit exists |
| Hooks installed, clean file, word in the message | Commit fails, output gives `commit message:1`, no commit exists |
| Same two planted commits, hooks not installed | Both succeed, which proves the hooks do the blocking |
| Word in file content, a file name or a commit message | Exit 1, and the word is in neither stdout nor stderr, in any capitals |
| List has `zorbl*` | Matches `zorbl` and `zorblatt`, not `xzorbl` |
| List has `zorbl` | Matches `zorbl`, not `zorblatt` |
| Word list missing | Exit 2 for the full, `--staged` and `--message` checks |
| Word list missing, hooks installed | A clean commit fails with "could not run", no commit exists |

The two blocked-commit tests also assert that the word isn't in git's output. Finish with the full test run, ruff and the private word check on this repo.

**Out of scope:** changes to the script, worktrees, comment-only word lists, refusing to overwrite existing hooks, branch names and pull request text.

**Decisions for the user:** None.
