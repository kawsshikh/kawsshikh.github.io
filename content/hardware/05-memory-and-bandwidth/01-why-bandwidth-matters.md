---
title: "Why LLMs Are Limited by Bandwidth"
description: "Capacity decides if a model fits. Bandwidth decides how fast it answers."
order: 1
---

In AI, **compute** (how fast a chip multiplies numbers, measured in TFLOPS) has scaled much faster than **memory bandwidth** (how fast bytes travel from RAM into the chip, measured in GB/s or TB/s).

During real-time text generation (decoding), an LLM predicts **one token at a time** (a token is a word or a piece of one). Because model weights do not stay permanently inside the tiny processor cores, generating a single token requires streaming **essentially all of the model's active weights** out of the memory warehouse, through the math units, and then doing it all over again for the very next token. (Mixture-of-experts models read only the experts they pick for each token, which is a big part of their appeal.)

- **Capacity (GB)** decides **if** the model fits in the warehouse at all. *(If a 70B model needs ~40 GB and your card only has 16 GB, it spills over onto slow system roads and crawls.)*

- **Bandwidth (GB/s or TB/s)** sets the ceiling on **how many tokens per second** stream onto your screen.

![GPU Memory Hierarchy: Speed vs. Capacity](../images/gpu-memory-hierarchy.jpg)

*GPU Memory Hierarchy: Speed vs. Capacity. Source: Medium*
