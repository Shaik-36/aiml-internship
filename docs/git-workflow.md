# How we work on this repository

Everybody works in the same repository. That means your work and somebody
else's work meet, and the rules below are what stop that meeting being
painful.

## The short version

    pick a ticket  ->  branch  ->  commit  ->  push  ->  pull request
                   ->  review  ->  fix     ->  merge

Never commit to `main` directly. It is protected, so the attempt will be
refused, but the habit matters more than the protection.

## Picking a ticket

Tickets live in the Issues tab. Pick one that is not already assigned, and
assign it to yourself so nobody duplicates your work.

Read the whole ticket before you start, including the acceptance criteria at
the bottom. That list is what your reviewer will check against.

## Making a branch

Start from an up to date `main`:

    git checkout main
    git pull
    git checkout -b 12-fix-the-readme-command

The number at the front is the ticket number. It makes a branch readable six
weeks later, when nobody remembers what "my-fix" was about.

## Committing

Commit when you have finished a thought, not when you have finished the day.
Small commits are easier to review and easier to undo.

Write the message so it finishes the sentence "if applied, this commit
will...":

    git commit -m "Fix the backend start command in the README"

Not "update", not "changes", not "fix". Those tell the next person nothing.

## Opening a pull request

    git push -u origin 12-fix-the-readme-command

GitHub prints a link. Open it, fill in the template, and say which ticket it
closes by writing `Closes #12` in the description. GitHub then closes the
ticket for you when the pull request is merged.

A pull request is a request. You are asking somebody to look at your work
before it becomes everyone's problem.

## Reviewing somebody else's pull request

You review one before yours is merged. This is not a formality.

Pull their branch and run it. A review that only reads the diff on the screen
catches typos and misses everything that matters.

Say what you checked and what you could not check. "Ran it, the fix works,
but I did not test the error path" is a useful review. "Looks good to me" is
not, and it is how broken things reach `main`.

Comment on the code, not the person. "This will crash when the list is empty"
is a fact about the code. "You forgot to handle empty lists" is about them.

## When main has moved under you

Somebody else merged while you were working. Your branch is now behind.

    git checkout main
    git pull
    git checkout your-branch
    git merge main

If the two of you changed different files, that is the end of it.

## When you both changed the same lines

Then git cannot decide for you, and you get a merge conflict. This is normal.
It is not a mistake and it is not a sign anything is broken.

Git marks the disagreement in the file:

    <<<<<<< HEAD
    your version
    =======
    the version coming in from main
    >>>>>>> main

Read the labels carefully. You ran `git merge main`, so `HEAD` is **your**
branch, and the part below the `=======` is what is arriving from `main`. It
is the other way round from what most people assume.

Open the file, decide what the line should actually say, and delete all three
marker lines. The answer is sometimes their version, sometimes yours, and
quite often a third thing that takes both into account.

    git add the-file.py
    git commit

Resolving a conflict badly is how work silently disappears. If you are not
sure which version is right, ask the person who wrote the other one. That is
faster than guessing and it is why they are in the repository with you.
