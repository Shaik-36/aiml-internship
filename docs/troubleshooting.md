# When something is not working

Start at `http://127.0.0.1:8000/api/health`. It answers most of these before
you have to ask anyone.

## uvicorn: command not found

The package installed but its shortcut is not on your PATH. Use:

    python3 -m uvicorn app.main:app --reload

## Address already in use

Something is already on that port, often a copy of this app you forgot to
stop. Either stop it, or run on another port:

    uvicorn app.main:app --reload --port 8001

## The page loads but every question fails

The frontend cannot reach the backend. Check the backend terminal is still
running and that `/api/health` answers in a browser.

## Health says documents: 0

The backend cannot find the `docs/` folder. It looks for it next to the
`backend/` folder. If you moved either one, set `DOCS_DIR` to the full path.

## Answers are irrelevant but the app is working

This is a retrieval problem, not a model problem. The question is finding the
wrong chunks. Look at what `/api/search?q=your+question` returns: those are
the chunks the model was given. If they are wrong, no model could have
answered well.

## Health says mode demo after I set the key

The variable is set in a different terminal window from the one running the
backend. They are separate. Set it and start the backend in the same window.

## npm install fails

Check your Node version is 20.9 or newer with `node --version`. If it is older,
install a newer one. Deleting `node_modules` and `package-lock.json` and
running `npm install` again fixes most of the rest.
