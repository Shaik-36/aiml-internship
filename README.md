# AIML Internship

An onboarding assistant. Ask it a question about this project and it answers
from the project's own documentation.

It is a working full stack application: a Next.js frontend, a FastAPI backend,
and a RAG pipeline built with LangChain. You will be changing it, not building
it from scratch, which is how joining any real team works.

## Run it

You need **Python 3.10 or newer** and **Node 20.9 or newer**. Nothing else. No
database to install, no Docker, no API key.

Two terminal windows.

**Terminal one, the backend:**

    cd backend
    pip install -r requirements.txt
    uvicorn app.main:app --reload

**Terminal two, the frontend:**

    cd frontend
    npm install
    npm run dev

Open http://localhost:3000 and ask it something.

If anything goes wrong, open http://localhost:8000/api/health first. It tells
you what loaded and what mode you are in, and it answers most questions before
you have to ask one.

## It works with no API key

Out of the box it retrieves the right documentation and answers by quoting it,
labelled `[demo mode]`. Adding a real model is one environment variable and is
described in `docs/using-a-real-model.md`.

## Where things are

    backend/
      app/
        main.py         the HTTP endpoints
        rag.py          load, split, embed, retrieve, answer
        embeddings.py   turns text into vectors, with no API key needed
        models.py       the two chat models it can run with
      tests/            run with: python -m pytest -q
    frontend/
      app/page.js       the whole user interface
    docs/               what the assistant answers from. Editing these
                        changes what it knows.
    KNOWN_ISSUES.md     things that are wrong on purpose. Read before
                        filing a bug.

## Working on it

Read `docs/git-workflow.md` before your first change. It covers branches,
commits, pull requests, reviewing someone else's work, and what to do when two
people change the same lines.

Every pull request runs the tests automatically. A red build does not merge.

## The one rule about keys

Never paste an API key into the group chat, not even when asking for help, and
not even one you are about to delete. Blur it in screenshots. If you think a
key has been seen, delete it and make a new one. It takes ten seconds and costs
nothing.
