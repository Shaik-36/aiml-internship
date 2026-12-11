# How the assistant works

It is a RAG system. RAG means retrieval augmented generation, which is a long
name for a simple idea: find the relevant text first, then ask the model to
answer using only that text.

## Why not just ask the model directly

Because the model has never seen this project. Ask it how to start this
backend and it will invent a plausible command, because inventing a plausible
command is what it does when it has nothing better.

Giving it the real documentation first turns a guess into a lookup.

## The five steps

    load  ->  split  ->  embed  ->  retrieve  ->  answer

**Load.** Every markdown file in `docs/` is read. This file is one of them,
which means the assistant can answer questions about itself.

**Split.** Each document is cut into chunks of around 700 characters, with
100 characters of overlap between neighbours. Chunk size is a real trade-off.
Too big and one chunk covers three topics, so the part you wanted is diluted.
Too small and it loses the context that made it make sense. The overlap stops
an answer being sliced in half at a boundary.

**Embed.** Each chunk is turned into a list of numbers, so that chunks about
similar things end up close together. With no API key this uses TF-IDF, which
matches words. With a key it uses a real embedding model, which matches
meaning. The difference is easy to see: ask about "starting the server" when
the documentation says "run uvicorn" and watch which one finds it.

**Retrieve.** The question is embedded the same way, and the four closest
chunks are pulled out.

**Answer.** Those four chunks are put into a prompt along with the question,
and the model is told to answer from them only, and to say so when they do
not contain the answer.

## Where the quality actually comes from

People assume step five. It is usually steps two and four.

A model given the wrong four chunks will write a confident, well-written
answer that is wrong. A model given the right four chunks will usually be
fine. Most of the tickets about answer quality are really tickets about
chunking or retrieval.

## Where the API key lives

In the backend environment, and nowhere else.

The browser talks to the backend. The backend talks to the model. The browser
never sees the key, because anything the browser receives can be read by
whoever is using the browser. There is no way to hide a key in a frontend.
