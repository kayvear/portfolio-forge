---
name: work
description: Takes one task through design, build and review, stopping for the user's approval of the plan and of the commit. Use when the user types /work with a goal.
argument-hint: <goal>
---

Take this goal through the project's agents: $ARGUMENTS

You coordinate. The agents do the work, and each starts without this conversation, so give it the goal, the plan's path and any decisions the user has made.

1. **Prepare.** If there's no goal, ask for one. If the working tree has uncommitted changes, stop and ask what to do with them. If any branch has commits that aren't in `main`, name it and ask whether to merge it first, because new work starts from `main` and would miss it. Otherwise create a branch named `work/<short-name>` from `main` and run `uv sync --all-packages`.
2. **Design.** Run the `design` agent. Show the user the plan and its open decisions, including whether to record an ADR. **Wait for a clear yes.** Send requested changes back to `design`.
3. **Build.** Run the `build` agent with the approved plan, and tell it the user approved it. Use `ops` for setup or migration work.
4. **Review.** Run the `review` agent. If it finds problems, send them to `build`, then review again. After two rounds of fixes, stop and show the user what's left.
5. **Check.** Run the tests, ruff and the private word check yourself.
6. **Hand back.** Tell the user what they can do now, the review verdict and anything unverified. Show the proposed commit message. **Wait for a clear yes** before committing. Don't push or merge unless asked.

Run agents in the background so the user can keep talking to you. Steps 3 to 5 need no input from the user. If something blocks you, finish what you can and then ask one clear question.
