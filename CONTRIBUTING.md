# Contributing

The short version, in order:

    pick a ticket -> branch -> commit -> push -> pull request
                  -> review -> fix -> merge

The long version is in `docs/git-workflow.md`. Read it once properly.

## Rules

**Never commit to `main`.** Branch for everything, however small.

**Name your branch after the ticket.** `12-show-answer-sources`, not `my-fix`.

**Write commit messages that finish this sentence:** "if applied, this commit
will…". So "Fix the backend start command in the README", not "update".

**Link the ticket.** Put `Closes #12` in the pull request description and
GitHub closes it for you when you merge.

**Review one other person's pull request before yours is merged.** Pull their
branch and run it. A review that only reads the diff on screen catches typos
and misses everything that matters. Say what you checked and what you did not.

**Tests must pass.** Run `python -m pytest -q` in `backend/` before you push.
CI runs it again on your pull request, and a red build does not merge.

## Before you open a pull request

- [ ] The app runs and your change works when you use it yourself
- [ ] `python -m pytest -q` passes
- [ ] The page still works at phone width
- [ ] No key, token or password anywhere in the diff
