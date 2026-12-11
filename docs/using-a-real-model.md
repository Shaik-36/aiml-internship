# Adding a real model

The app runs without one. This makes it better, not functional.

## Get a key

Sign up at console.groq.com. It is free and it does not ask for a payment
card. Create an API key and copy it. It is shown once.

## Use it

Set it in the terminal where you run the backend, then start the backend:

    export GROQ_API_KEY=your_key_here        # macOS or Linux
    set GROQ_API_KEY=your_key_here           # Windows, Command Prompt
    $env:GROQ_API_KEY="your_key_here"        # Windows, PowerShell

    uvicorn app.main:app --reload

Check `/api/health`. It should now say `"mode": "model"`. Answers stop
carrying the `[demo mode]` label.

## The key never goes in a file

There is deliberately no `.env` file in this repository. A key you type into
a file is a key you can commit by accident, and a key that reaches a public
repository is found automatically within minutes.

A key you type into a terminal disappears when you close it.

`.gitignore` already blocks `.env` in case you add one anyway.

## If a key has been seen by anyone

Delete it at console.groq.com and make another. It takes ten seconds and
costs nothing. Never paste one into a group chat, including a chat where you
are asking for help, and including a key you are about to delete. Blur it in
screenshots.
