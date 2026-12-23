# Phase 1: Ingestion & Indexing (Data Preparation)

## 1.1 Gather

<!-- description: RAG data ingestion explained: static, incremental and real-time syncing, content hashes, deletions, permissions and the metadata to capture. -->

Your family's requests came as a Word doc, an Excel sheet, a link, a PDF, and a few texts. Real company knowledge is just as messy. Gather (also called ingestion) collects information from every format people actually use. If the right information never makes it in, nothing later in the pipeline can find it.

| Source | Examples | Watch out for |
| --- | --- | --- |
| Documents | Word, PDF, slides | Scanned PDFs need OCR; tables lose structure |
| Spreadsheets | Excel, Google Sheets, CSV | Meaning lives in rows and columns |
| Web pages | Wikis, help centers | Menus, ads, and footers add noise |
| Messages | Slack, Teams, email | Short, informal, spread across threads |
| Apps & databases | CRM, ticketing, HR tools | Reached through APIs or connectors, not files |

### How Often Does It Change?

How often data changes decides how you bring it in:

|  | Static | Incremental | Real-Time |
| --- | --- | --- | --- |
| Changes | Rarely | Regularly | Constantly |
| Detected by | A new version arriving | ID + hash comparison | Events / webhooks |
| Freshness | Last upload | Last sync | Seconds |
| Cost | Low | Medium | High |
| Examples | Handbooks, manuals | CRM records, policies | Live chats, inventory |

Most real systems mix all three. Incremental is the most common, and it tracks three kinds of change: added (process it), updated (replace the old version), and deleted (remove it and all its pieces).

### Content Hashes: How the Pipeline Knows What Changed

For every record, store two things:

- A unique ID: tells you whether the record exists.
- A content hash: a short fingerprint (e.g., SHA-256) of the content. Change one character and the hash changes completely.

Compare the IDs and hashes in the source with the ones you stored, and you know exactly what was added, updated, deleted, or unchanged (skipped, at no cost).

| ID in source? | ID stored? | Hash matches? | Result |
| --- | --- | --- | --- |
| ✅ | ❌ | — | Added |
| ✅ | ✅ | ❌ | Updated |
| ✅ | ✅ | ✅ | Unchanged (skip) |
| ❌ | ✅ | — | Deleted |

Why hashes, not "last modified" dates? Dates change when a file is re-saved, copied, or moved, even if the content didn't. A hash only changes when the content does. And because it's computed on the raw file, unchanged items are skipped before the expensive steps (parsing, chunking, embedding).

> ⚠️ Compare permissions and metadata too, not just content. If someone loses access to a file but its text doesn't change, the hash still matches and the file gets skipped, old permissions included. Update the stored permissions; there's no need to re-embed.

> 💡 Bonus: Hashes also catch exact copies, like the same file uploaded twice. Mom's Word doc and her WhatsApp copy are different raw files, so their hashes won't match. Those get caught in 1.3, by comparing the cleaned text.

> ⚠️ Don't forget deletions. They're the change most often missed. A sync that only looks for new or changed items never notices what disappeared, so the AI keeps answering from a retired policy or a closed account. It's a privacy issue too: if a customer asks to be removed, they must be gone from the AI's knowledge as well.

### Capture Metadata While Gathering

| Metadata | Why |
| --- | --- |
| Source & location | So answers can cite where they came from |
| Unique ID | To update or delete the exact record later |
| Content hash | To detect changes and exact copies |
| Last updated | To favor recent information |
| Owner | To know who to ask when something looks wrong |
| Permissions | So the AI never shows someone a document they can't see |

> 💡 Permissions are easy to overlook. If a file is HR-only in the source, the AI must respect that too.

### Key Takeaways

- Match ingestion to how often data changes: static, incremental, or real-time.
- IDs tell you what exists; hashes tell you what changed. Deletions are the most often missed, and permission changes need their own check.
- Capture metadata, especially permissions, along with the content.

## 1.2 Parse

<!-- description: Document parsing for RAG: extract text from PDFs, scans, tables and spreadsheets without losing structure, and choose the right parser. -->

![A machine turning letters, spreadsheets, web pages, and chats into one common format](images/06-parse-common-format.jpeg)

Open Mom's Word doc or your brother's PDF in Notepad and you'll see gibberish. Every file type packs its data differently. It's like getting letters in five languages: before you can compare them, you translate each into a common language, without losing which parts were headings, lists, or tables. That translation is parsing.

Parsing takes only the added or updated items from Gather and:

- Extracts the text from the file format.
- Keeps the structure: headings, lists, and tables stay distinct.
- Records where each piece came from: file, page, position.

Its job is to extract faithfully: everything, noise included. Deciding what's useful is the next step's job.

| Format | What goes wrong | What helps |
| --- | --- | --- |
| Digital PDFs | Multi-column text read in the wrong order | Layout-aware parsing |
| Scanned PDFs | No text at all, just a picture of text | OCR |
| Tables | Rows and columns flattened into a word jumble | Table detection; keep as HTML/Markdown |
| Spreadsheets | Multiple sheets, merged cells, formulas | Parse per sheet; keep the header row |
| Charts | The meaning is visual | OCR or a vision model |
| Web pages | Content buried in menus and banners | Main-content extraction |

Tables matter a lot for Dad's whisky spreadsheet. Understand this about dads (at least mine): they aren't impressed when you buy the thing. They're impressed when you buy it at the price it's actually worth. Pay a dime more, and you clearly haven't grown up properly.

Flatten that spreadsheet into a jumble of words, and you lose which price belongs to which whisky. Now you can't tell whether $95 is a fair deal or a scam.

> 🎁 Gift outcome: You pay $120 for a $95 bottle. Dad thanks you for the whisky and then says nothing else for the rest of dinner.

In practice, parsing a PDF flyer gives you labeled pieces (Title, NarrativeText, ListItem, Table, Footer), each with its page number. Two things to notice: a table's plain text comes out as a jumble (so keep its HTML version too), and the footer is still there. That's correct: parsing keeps everything, and cleaning comes next. Attach Gather's ID and hash to every piece, or you can't cite, update, or delete it later.

Choosing a parser:

- Open source: unstructured (all-rounder), PyMuPDF / pdfplumber (fast PDFs), Docling (strong on layout and tables)
- Cloud: LlamaParse, Azure Document Intelligence, AWS Textract, Google Document AI
- Vision LLMs: for very messy docs, charts, and handwriting (slower and pricier)

A common pattern: a fast parser for simple files, a heavy one only for scans and table-heavy docs.

> ⚠️ Watch for empty output. A scanned PDF parsed with a "fast" strategy returns almost nothing, and no error. Log failures (corrupted files, password-protected PDFs, empty scans) and set them aside. Skip them silently, and the AI just "doesn't know" something, and nobody knows why.

### Key Takeaways

- Parse turns files into structured text: headings, lists, and tables, not just words.
- Pick the strategy to match the document; check for empty output.
- Carry Gather's ID and hash with every piece, and log failures.

## 1.3 Clean & Label

<!-- description: How to clean documents and add metadata labels for RAG: remove noise and duplicates, avoid over-cleaning, and make filtering possible. -->

![Crossing out clutter on documents with a red marker and adding sticky-note labels](images/07-clean-and-label.jpeg)

Every request is now plain text. But Mom's list ends with "Sent from my iPhone", your brother's flyer repeats the club's address on every page, and Dad forwarded the whisky list twice. You'd naturally do two things:

- Cross out the clutter: signatures, repeated addresses, duplicates. That's cleaning.
- Stick a note on each one: "Dad · Whisky · Budget: $100 · Needed by Friday." Those are labels.

### Clean

Without cleaning, junk gets searched. A question about "returns" might match a footer reading "Returns & Exchanges · Page 4" instead of the actual policy.

| Problem | Example | Fix |
| --- | --- | --- |
| Headers / footers | "© 2026 Riverside Youth Sports · Page 2" | Drop Header / Footer elements |
| Boilerplate | Disclaimers, an address on every page | Remove text repeated across pages |
| Messy whitespace | Sentences split across lines | Collapse and rejoin |
| Odd characters | Curly quotes, â€™ | Normalize |
| Email clutter | "Sent from my iPhone", quoted replies | Strip signatures and quotes |
| Near-duplicates | Same doc, slightly different date; Mom's list as a Word doc and a WhatsApp message | Similarity check (e.g., MinHash) |
| Sensitive data | Phone numbers, IDs | Redact or mask |

> ⚠️ Don't over-clean. Strip all dashes and "Ages 8–14" becomes "Ages 8 14". Remove "repeated" text and you might delete a real table header. Clean conservatively and check what you removed.

> 💡 Redact or restrict? Redacting hides data from everyone. If some users should see it, keep it and rely on Gather's permissions instead.

### Label

Without labels, the AI searches everything, every time. With labels it can narrow down first: "only HR policies, only from 2026." That's called metadata filtering.

Gather metadata copies what the source already knows (owner, date, permissions). Labels are created by reading the content:

| Label | Example | Helps with |
| --- | --- | --- |
| Document type | policy, invoice, flyer | "Only search policies" |
| Department | HR, Finance | Routing questions |
| Topics | returns, pricing | Narrowing the search |
| Section | "Electronics Policy > Returns" | Context for each piece |
| Effective date | "Valid from Jan 2026" | Preferring current info |
| Audience | customers, employees | The right version of an answer |

Three ways to create labels: rules (folder or file names; free but needs tidy sources), classifiers (cheap at scale but need training examples), and LLMs (flexible but cost more and need checking). Use rules first, and an LLM only for what rules can't figure out.

> 💡 Use a fixed list of allowed values. If documents get labeled "HR", "Human Resources", and "hr", a filter for "HR" misses two of them.

### Key Takeaways

- Clean removes the noise parsing kept, but don't over-clean.
- Labels add meaning the source didn't provide, and power filtering.
- Rules first, LLMs for the rest, from a fixed list of values.

## 1.4 Chunk

<!-- description: RAG chunking strategies compared: fixed-size, overlap, document-aware, semantic and parent-child chunking, with examples of what each gets wrong. -->

![Scissors splitting Apple from Watch: one partner gives an apple, the other wanted the watch](images/08-chunk-apple-vs-watch.jpeg)

Remember uploading one file to an LLM? You had thousands of files, but you saw them as separate pieces and picked the one most likely to have the answer. Step one is chunking; step two is retrieval.

But even the file you picked wasn't all relevant. If you asked about Dad's budget, the answer was one row in his spreadsheet. So chunks must be:

- Small enough that you're not sending pages of irrelevant text.
- Big enough that each chunk still makes sense on its own.

To show how risky this is, let's chunk the riskiest text in the whole story. Yes, your partner's:

> "I know you aren't very good with surprises, and I'm fed up with your dumb souvenirs. For this trip, just gift me an Apple Watch Series 11. That will be good."

### 1. Fixed-Size Chunking

Cut every N words (really, tokens or characters), no matter what the text says. Every 4 words:

"I know you aren't" · "very good with surprises," · "and I'm fed up" · "with your dumb souvenirs." · "For this trip, just" · "gift me an Apple" · "Watch Series 11. That" · "will be good."

"Apple Watch" is split in two. Ask "What gift does my partner want?" and the best match says… an apple.

> 🎁 Gift outcome: You come home with an apple. Better book somewhere else to sleep tonight.

### 2. Fixed-Size with Overlap (Rolling Window)

Same cut, but each chunk overlaps the previous one (every 4 words, sliding 2). Now "an Apple Watch Series" exists as a chunk. But so does "gift me an Apple", which matches the question better because it contains "gift". You also store almost every word twice (15 chunks instead of 8). Overlap is still the most common fix for fixed-size chunking, typically 10–20% of the chunk size.

> 🎁 Gift outcome: A coin flip between the Apple Watch and the apple. Better odds, still gambling with your living arrangements.

### 3. Document-Aware Chunking (Structure-Based)

Split where the text itself says an idea ends: headings, paragraphs, sentences, table rows. The common version is recursive splitting: try paragraphs first, then sentences, then words only as a last resort.

- I know you aren't very good with surprises, and I'm fed up with your dumb souvenirs.
- For this trip, just gift me an Apple Watch Series 11. ✅
- That will be good. ← an orphan. What will be good?

This is where structure shines for real documents: split policies by heading, and split Dad's whisky spreadsheet by row, with the header row attached, so "$95" always stays next to "Lagavulin 16".

> 🎁 Gift outcome: You buy the Apple Watch. 🎉 But "That will be good" never reaches the AI. Small price to pay.

### 4. Semantic Chunking

Split where the meaning changes: embed each sentence, keep neighbors together while their meaning is close, and start a new chunk when it shifts.

- I know you aren't very good with surprises, and I'm fed up with your dumb souvenirs.
- For this trip, just gift me an Apple Watch Series 11. That will be good. ✅ No orphans.

The catch: slower and pricier (every sentence needs an embedding), needs a tuned "shift" threshold, and chunk sizes vary a lot.

> 🎁 Gift outcome: Apple Watch, bought with confidence. You're sleeping at home tonight.

### 5. Parent-Child Chunking

Small chunks to search, big chunks to answer. The three sentences are small "child" chunks; the whole message is their "parent". Ask "What gift does my partner want?", child 2 matches almost perfectly, and the LLM receives the whole message. It knows the gift, that it shouldn't be a surprise, and that souvenirs are banned.

The catch: more moving parts, more text sent to the LLM, and if the "parent" is a 50-page document, you're back to sending everything.

> 🎁 Gift outcome: Apple Watch, no surprise wrapping stunt, and absolutely no souvenir fridge magnet on the side. You may even get to pick the next movie.

### Strategy Scorecard

| Strategy | Splits by | Gift outcome | Cost | Best for |
| --- | --- | --- | --- | --- |
| Fixed-size | Word/token count | 🍎 An apple | Lowest | Quick prototypes |
| Fixed + overlap | Count, sliding window | 🎲 Coin flip | Low | A solid default for plain text |
| Document-aware | Headings, sentences, rows | ⌚ Watch (mostly) | Low–Medium | Policies, docs, spreadsheets |
| Semantic | Changes in meaning | ⌚ Watch | Medium–High | Long text with mixed topics |
| Parent-child | Small to search, big to answer | ⌚ Watch + happy partner | High | Answers that need context |

Chunk size matters as much as strategy. Allow chunks of up to 90 characters, and the message splits into two perfect chunks. Cap them at 50, and the complaint is cut mid-sentence, "11." ends up alone in its own chunk (hello, Series 10), and "That will be good." is orphaned again.

> 💡 In practice, strategies are combined: document-aware splitting (respect headings and tables), overlap inside long sections, and parent-child where context matters. Hash each chunk too: when Mom edits one line, only the chunks whose hash changed need re-embedding.

### Give Every Chunk a Name Tag

Splitting Dad's spreadsheet by row works because each row keeps its header. Regular documents need the same care. Take a chunk from Mom's Word doc that just says "Buy two tins, ceremonial grade." On its own, who wants it? Two tins of what?

The fix is to add a short context header to each chunk before embedding it:

> [Mom's gift list · Matcha] Buy two tins, ceremonial grade.

Now both vector search and keyword search can connect it to "What did Mom want?" This is often called contextual retrieval: an LLM writes a one-line summary of where each chunk sits in its document, and that line is stored with the chunk. It improves search without changing anything else in the pipeline.

### Key Takeaways

- Chunks must be small enough to be precise and big enough to make sense.
- Respect structure where it exists; use overlap, parent-child, or context headers to protect context.
- Test chunk sizes on real questions. The wrong size breaks even a good strategy.

## 1.5 Embed

<!-- description: What are embeddings? How text becomes vectors that capture meaning, how cosine similarity works, and how to choose an embedding model for RAG. -->

![An alien holding up a picture of a glass of water so its meaning is understood](images/09-embed-alien-water.jpeg)

Say you've perfected every human language. An alien lands in your backyard and says: "bIQ." You've never heard it. You freeze, it stares, and a few minutes later it collapses. First contact, ruined.

A week later, a second alien knocks. Same word, but this time it holds up a picture: a glass of water. You didn't know the word, but the moment you saw the meaning, you understood. (Fun fact: "bIQ" really is the Klingon word for water.)

Words are just labels; what matters is what they mean. Keyword search (Ctrl+F) only matches letters, so it fails both ways:

- Different words, same meaning: search "sad" and miss upset or heartbroken (which you will be if you bring the wrong presents).
- Same word, different meanings: the apple you eat and the Apple Watch look identical. That's how you ended up with fruit.

Embeddings are the picture card. An embedding model turns text into a list of numbers (a vector) that captures its meaning. Think of it as a map of meaning: texts that mean similar things land close together, even with no words in common.

- "Gift me an Apple Watch" ↔ "I'd love a smartwatch": neighbors
- "Gift me an Apple Watch" ↔ "An apple a day": far apart, despite sharing "apple"

At question time, the question becomes a vector too, and RAG looks for the closest chunks, usually by cosine similarity (how closely two vectors point in the same direction).

### Choosing a Model: Stick Figure or Portrait?

Ask three people to draw a human: one draws a stick figure in 5 seconds, one adds a face and clothes, and a professional artist spends an hour on a portrait. Embedding models are the same. A small model sees your partner's message as "about a gift." A large one sees "a specific gift, no surprises, done with souvenirs."

|  | What it is | Affects |
| --- | --- | --- |
| Parameters | The size of the model's "brain" | Quality, and speed/cost per embedding |
| Dimensions | Numbers per vector (384, 768, 1536, 3072…) | Storage and search speed |

How to choose:

- Start small or mid-sized. For everyday content, it's usually enough.
- Specialist fields (legal, medical, scientific): try a larger or domain-specific model.
- Test on your data: 20–50 real questions; check that the right chunks come back.
- No real difference? Pick the smaller one. It saves time, storage, and money on every query, forever.

Also check: max input length (longer chunks get silently cut off), language support, hosting (API vs. self-hosted for sensitive data), and cost. For a shortlist, check the Retrieval scores on [MTEB](https://huggingface.co/spaces/mteb/leaderboard), but the chart-topper may still lose on your data.

> ⚠️ Switching is expensive. Vectors from different models can't be compared, so documents and questions must use the same model. Changing models means re-embedding everything.

### Key Takeaways

- Embeddings store meaning, not words, so "smartwatch" can find "Apple Watch".
- Bigger models capture more nuance but cost more. Test before upgrading.
- Use the same model for documents and questions.

## 1.6 Store & Index

<!-- description: Vector stores and indexes explained: how Flat, IVF and HNSW search work, their trade-offs in speed, accuracy and memory, and which to choose. -->

Back to 5th-grade math. Ten points: (1,10), (3,5), (6,8), (10,44), (11,75), (13,44), (56,34), (11,21), (98,10), (46,89). Which is closest to (99, 43)? With a calculator, you measure all ten and pick the smallest: (98, 10). Now, closest to (34, 55)? Start over: ten more calculations.

But plot them on a chart, and you'd just glance near (34, 55) and measure the few points there. A vector store is that chart: every chunk plotted on the map of meaning, with hundreds of dimensions instead of 2 and millions of points instead of 10.

Each entry stores three things: the vector (to search by meaning), the chunk text (what the LLM reads), and the metadata & labels (to filter, cite, update, and delete). This is where earlier steps pay off: the source ID lets you delete every chunk of a removed document, and labels let you filter ("only Dad's requests") before searching.

### Indexes: Finding Jerry

![Finding Jerry three ways: Flat checks everyone, IVF narrows by region, HNSW moves through layers](images/10-index-flat-ivf-hnsw.jpeg)

Plot twist: your trip isn't a holiday. It's a classified operation to find Jerry, and you have no other information.

- Flat index: ask everyone. Check the ID of all 8 billion people. You'll find Jerry, guaranteed, in about a lifetime. Flat (brute force) compares the question with every vector: 100% accurate, slow at scale. Fine for up to tens of thousands of chunks.
- IVF: follow the leads. Jerry is in the US. Then Los Angeles. Then one street. IVF groups vectors into clusters in advance and searches only the closest ones. Fast and memory-light, but if Jerry is just across the border in the next cluster, you'll miss him. Searching more clusters reduces that risk.
- HNSW: fly, take the train, then walk. No leads, just a great travel network and a radio that says "warmer" or "colder". Fly between continents, take the train between cities, walk the streets to Jerry's door. HNSW links vectors in layers, from long hops at the top to short steps at the bottom. Very fast and very accurate, but uses more memory and takes time to build.

| Index | Jerry analogy | Speed | Accuracy | Memory | Best for |
| --- | --- | --- | --- | --- | --- |
| Flat | Ask all 8 billion people | Slow at scale | 100% | Medium | Small collections, testing |
| IVF | Country → city → street | Fast | High (tunable) | Low | Very large collections |
| HNSW | Fly → train → walk | Very fast | Very high | High | Most RAG systems |

Every index except flat is approximate (ANN, approximate nearest neighbor): very close matches, very fast, but not guaranteed to be the closest. How often it finds the true closest matches is called recall, and you can trade a little speed for more of it (by searching more clusters in IVF, or exploring more neighbors in HNSW).

Back to our 10 points: if (98, 10) lands in a cluster IVF doesn't search, IVF answers (56, 34) instead, even though (98, 10) is closer. Jerry was across the border. (With 10 points this is exaggerated; at real scale, tuned indexes find the right answer the vast majority of the time.)

> 💡 HNSW is the most used index by a wide margin. It's the main index in most vector databases (Qdrant, Weaviate, pgvector, and others). FAISS is a library: it searches, but you manage storage, metadata, and updates. A vector database (Qdrant, Weaviate, Milvus, Pinecone, Chroma, or Postgres with pgvector) handles all of that for you.

### Key Takeaways

- A vector store keeps the vector, the text, and the metadata together.
- Indexes trade a little accuracy for a lot of speed. HNSW is the usual default.
- Filter on labels before searching, and use the source ID to delete cleanly.

## Phase 1 Recap

<!-- description: A quick recap of RAG ingestion and indexing: gather, parse, clean and label, chunk, embed, then store and index, with one lesson from each step. -->

| Step | Family version | One-line lesson |
| --- | --- | --- |
| Gather | Collect every message and file | Track adds, updates, and deletions |
| Parse | Read each one | Keep the structure, especially tables |
| Clean & Label | Cross out clutter, add sticky notes | Don't over-clean; use fixed label values |
| Chunk | One request per card | Don't come home with an apple 🍎 |
| Embed | Understand the meaning | "bIQ" means water 💧 |
| Store & Index | File the cards for fast lookup | HNSW for most cases, and watch your recall |

Your knowledge is ready. Now a question comes in: "What did Mom want?" Let's see how RAG finds the answer before your flight boards. ✈️

