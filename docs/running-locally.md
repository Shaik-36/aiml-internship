# Running the project on your machine

Two things run: a backend written in Python, and a frontend written in
JavaScript. They are separate programs and you start them separately, in two
terminal windows.

## What you need first

Python 3.10 or newer, and Node 20.9 or newer. Check with:

    python3 --version
    node --version

If either is missing, install it before going further. Nothing else is
needed. There is no database to install and no Docker.

## Start the backend

    cd backend
    pip install -r requirements.txt
    uvicorn app.main:app --reload

It starts on http://127.0.0.1:8000

Leave that window running. The `--reload` flag means it restarts itself every
time you save a Python file.

## Start the frontend

In a second terminal window:

    cd frontend
    npm install
    npm run dev

It starts on http://localhost:3000

Open that address in your browser. Use `localhost`, not `127.0.0.1`: the
development server treats them as different sites, and on `127.0.0.1` the page
loads but the Ask button quietly does nothing. Ask it a question about this project.

## It works with no API key

The first time you run it there is no API key, and that is fine. The app
answers by quoting the documentation it found, and labels every answer
`[demo mode]` so you can see which mode you are in.

Adding a real model is one environment variable. See `using-a-real-model.md`.

## Checking the backend by itself

If the page is not behaving, check the backend on its own first:

    http://127.0.0.1:8000/api/health

It tells you whether the documents loaded, how many chunks there are, and
which model mode it is in. Most problems are visible there before you have to
guess.
