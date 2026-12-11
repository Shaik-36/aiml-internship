# Known issues

Things that are wrong with this project on purpose, or that we know about
and have not fixed yet. Read this before filing a bug for one of them.

## A fault we know about, and left in on purpose

Ask the assistant, in demo mode, "tell me about quantum physics".

It answers with a passage about writing commit messages.

Here is exactly why. TF-IDF matches words. The only word in that question
which appears anywhere in this documentation is "tell", from the line "those
tell the next person nothing" in the git workflow document. One word matched,
so one chunk came back, and the chunk is nonsense as an answer.

Now ask it "what is RAG?". That question also matches on exactly one word,
and the answer is correct.

So a single word match is sometimes a perfect hit and sometimes pure noise,
and TF-IDF has no way to tell the two apart. It does not know that "rag" is
what this project is about and "tell" is a filler word. There is no score
threshold that separates them either: measured on this corpus, real questions
score around 0.15 to 0.20 and "tell me about quantum physics" reaches 0.14.

Two things reduce it, and neither is a trick:

The prompt tells the model to answer only from the documentation and to say
when it cannot. A real model given a passage about commit messages and a
question about physics will say the documentation does not cover it. The demo
mode answerer cannot, because all it does is quote.

Real embeddings understand that the question and the passage are about
unrelated things, whatever words they share.

There is a ticket about measuring this properly rather than arguing about it.
