---
split: false
---

# Checklist

<!-- description: A complete RAG checklist you can tick off: ingestion, chunking, embeddings, retrieval, reranking, generation, evaluation and monitoring. -->

## The Complete RAG Checklist

### Phase 1: Before any question

- [ ] Gather: Every source collected, with adds, updates, deletions, and permission changes tracked?
- [ ] Parse: Files turned into text, with tables and headings intact and failures logged?
- [ ] Clean & Label: Noise removed (but not too much), labels from a fixed list?
- [ ] Chunk: Split into pieces small enough to be precise and big enough to make sense, each with its context?
- [ ] Embed: One model chosen and tested on real questions?
- [ ] Store & Index: Vector, text, and metadata stored together, with a suitable index?

### Phase 2: On every question

- [ ] Guard: Permissions taken from the login, injection attempts blocked?
- [ ] Query processing: Question rewritten to stand alone (plus other strategies where testing shows they help)?
- [ ] Embed the question: Same model, version, dimensions, and prefixes as the chunks?
- [ ] Filter & search: Filtered first, then searched by both meaning and keywords?
- [ ] Fuse: Result lists merged by rank (RRF)?
- [ ] Rerank: Shortlist read alongside the question by a cross-encoder?
- [ ] Top-K: Parents expanded, duplicates removed, only the best chunks kept, strongest at the edges?
- [ ] Generate: Grounded prompt with citations and an "I don't know" option?
- [ ] Fallback: A clarifying question or a human handoff when the answer isn't found?
- [ ] Speed: Answers streamed, searches run in parallel, and cached answers kept within the same permissions?

## Wrapping Up: Your Evaluation Checklist

- [ ] Golden dataset: real questions, expected sources, expected answers, and tricky and unanswerable cases?
- [ ] Retrieval eval: recall and precision measured, and broken down by question type?
- [ ] Generation eval: faithfulness, relevancy, and correctness measured, with the LLM judge checked by a human?
- [ ] End-to-end: full pipeline tested, with noise sensitivity and hallucination rate tracked?
- [ ] Adversarial: injections, permission bypasses, and leaks tested, with over-refusal tracked too?
- [ ] Human audit: a regular, well-chosen sample reviewed with a clear rubric?
- [ ] CI/CD gate: every change tested automatically before it ships?
- [ ] Telemetry: requests traced, latency and cost watched, drift alerts set?

Remember the Sunday morning when the TV wouldn't turn on? With this workflow in place, you don't rush out to buy a new TV. You check the trace, see the remote's batteries are dead, swap them, and get back to your movie.
