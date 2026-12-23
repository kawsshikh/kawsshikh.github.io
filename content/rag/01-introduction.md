---
topic: RAG
full_name: Retrieval-Augmented Generation
stage: grounding
story: You're on your first business trip, and five family members have sent gift requests in five formats. Your partner wants an Apple Watch Series 11 (not the Series 10 on sale), Dad wants Lagavulin 16 for under $100, your sister wants an SPF 50 sunscreen, your brother wants a soccer ball, and Mom wants matcha powder (she later said to skip the scarf). An AI assistant has to find the right request for every question, before your flight boards. In Evaluation, a TV that won't turn on stands in for a RAG system giving bad answers: the remote is retrieval, and the TV is generation.
description: How AI answers questions from your own documents, from chunking and vector search to evaluation.
---

# Introduction

![RAG in one picture: search the files, funnel the right pieces together, and deliver the right gift](images/01-intro-duty-free-traveler.jpeg)

## What is RAG?

<!-- description: What is RAG? Retrieval-Augmented Generation explained in plain words: find the right pieces of your documents, then let an LLM answer from them. -->

Have you ever uploaded a file to an LLM and asked questions about it? If you did, you've already done RAG by hand:

- **Retrieval:** You had hundreds of files, but you picked the one most likely to contain the answer.
- **Augmentation:** You uploaded that file with your question, adding it to the prompt as extra context.
- **Generation:** The LLM read it and answered based on what it found.

That's Retrieval-Augmented Generation. A real RAG system does the same thing automatically, across thousands of documents, in milliseconds. It's also more precise: instead of a whole file, it finds the exact paragraphs (called chunks) that answer your question.

## The Story: Everyone Wants Something From Your Trip

<!-- description: A simple story that explains RAG: five family members, five file formats, and one AI assistant that has to find what each person wants. -->

![Family members sending gift requests in different formats to a traveler's phone](images/02-story-family-requests.jpeg)

You're going on your first business trip, all expenses paid. You tell the whole family (Mom, Dad, your sister, your brother, and your partner) and ask what they'd like you to bring back. "Just send me what you want, and I'll get it."

You never said how to send it, so everyone does it their own way:

- Mom emails a Word document with her list (matcha powder, a silk scarf), then sends the same list on WhatsApp, just in case.
- Dad sends an Excel sheet comparing whisky prices, because of course he does.
- Your sister drops a link to the exact sunscreen she wants.
- Your brother sends a PDF of a store flyer with one item circled: a soccer ball.
- Your partner texts:

> "I know you aren't very good with surprises, and I'm fed up with your dumb souvenirs. For this trip, just gift me an Apple Watch Series 11. That will be good."

Five people, five formats, plus gift hints from past birthdays buried somewhere in your phone.

![The traveler in a duty-free shop trying to remember who asked for which gift](images/03-story-what-did-mom-want.jpeg)

Fast-forward to the end of the trip. You're in a duty-free shop, 20 minutes before boarding, and you want to ask one question, "What did Mom want?", and get the right answer instantly.

That's the problem RAG solves.

## Why Not Just Upload Everything?

<!-- description: Why not paste every document into an LLM? Context limits, cost, speed and missed details, and how RAG solves them by sending only relevant chunks. -->

![A long airport security line while an agent with a megaphone calls passengers forward](images/04-tsa-line.jpeg)

Picture the airport the day you fly out. The TSA line is strictly single file: 10,000 passengers for 100 flights. Your flight boards first, but you and 19 others got stuck in traffic and are scattered between positions 8,000 and 9,000. Nobody can skip ahead, so your plane can't leave, and every flight behind it backs up. (In a fantasy world, of course. In real life, don't expect anyone to wait for you unless you're a VVIP.)

An LLM has the same problem. It can only process a limited amount of text (tokens) at once. Dump every message, document, and spreadsheet into one prompt, and the model either hits that limit or misses the answer buried at "position 9,000". It's also slow and expensive to reread everything for every question.

The fix: a TSA agent walks down the line calling "Flight 212, boarding now!" and pulls just the 20 of you to the front. RAG does the same: break the documents into small chunks, find only the ones relevant to the question, and send just those to the model.

> 💡 Bonus: Documents are fetched at question time, so when Mom texts "Actually, skip the scarf," the AI knows as soon as that message is synced. No retraining required.

## When Not to Use RAG

<!-- description: When RAG is the wrong choice: how to decide between RAG, a longer prompt, fine-tuning, a database query and an API call. -->

RAG isn't the answer to everything. If only Mom had sent a list, you'd just read it. Before you build a pipeline, check whether something simpler fits:

| Your situation | Better fit | Why |
| --- | --- | --- |
| A few short documents that rarely change | Put them straight into the prompt | They fit, so there's nothing to search |
| You want a different tone, style, or format | Better prompting first, then fine-tuning | These change how the model behaves; RAG changes what it knows |
| Totals and counts across all your data | A database or spreadsheet query | They need every row, not the best few chunks |
| Live values, like stock levels or flight status | An API call | An indexed copy is already out of date |
| Lots of changing or private documents, and answers that need sources | RAG ✅ | This is what it's built for |

These aren't either/or. Many real systems use RAG for documents and a database or API for everything else.

## RAG Roadmap

<!-- description: The full RAG pipeline at a glance: 6 ingestion and indexing steps, then 8 retrieval and generation steps, each with a one-line explanation. -->

![RAG pipeline: Phase 1 ingestion and indexing in 6 steps, Phase 2 retrieval and generation in 8 steps](images/05-rag-pipeline-map.jpeg)

A RAG system works in two phases. Phase 1 prepares your knowledge before anyone asks a question. Phase 2 uses it to answer each question as it comes in.

Let's go through the steps one by one and see how each one makes the RAG system better.

### Phase 1: Ingestion & Indexing (Offline)

Before anyone asks a question, we prepare the knowledge.

| Step | What it does | Family version |
| --- | --- | --- |
| 1.1 Gather | Collect data from every source | Collect every message, file, and link |
| 1.2 Parse | Turn files into readable text | Open each one and read it |
| 1.3 Clean & Label | Remove noise, add tags | Cross out clutter, add sticky notes |
| 1.4 Chunk | Split into small pieces | One request per card |
| 1.5 Embed | Turn meaning into numbers | Understand what each card means |
| 1.6 Store & Index | Save for fast search | File the cards so you can find them fast |

### Phase 2: Retrieval & Generation (Live)

Every time someone asks a question, we find the right pieces and answer from them.

| Step | What it does | Family version |
| --- | --- | --- |
| 2.1 Question | Receive whatever the user types | "mom stuff??" |
| 2.2 Query Processing | Check it, then rewrite it | Work out what you really meant |
| 2.3 Embed the Question | Turn the question into numbers | Put it on the same map as the cards |
| 2.4 Filter & Search | Narrow down, then search two ways | Only look at the right person's cards |
| 2.5 Fuse | Merge the two result lists | Pick what's high on both shortlists |
| 2.6 Rerank | Read the best candidates closely | Tell the request from the complaint |
| 2.7 Top-K | Keep only the best few | Eat just enough at the buffet |
| 2.8 Generate the Answer | Answer from those pieces, with sources | Buy only what's on the list |

