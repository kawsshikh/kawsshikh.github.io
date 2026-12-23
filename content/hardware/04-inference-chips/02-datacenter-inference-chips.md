---
title: "Datacenter Inference Chips"
description: "LPUs, wafer-scale chips, and cloud ASICs built for fast, cheap tokens."
order: 2
---

In the cloud, millions of users send prompts simultaneously, and milliseconds of delay ruin voice assistants, coding agents, and real-time search. Datacenter inference chips trade training flexibility for extreme **tokens-per-second speed** and **cost-per-token efficiency**:

- **SRAM-First Streaming Chips (e.g., Groq LPU):** Standard GPUs spend most of their time waiting on external HBM/VRAM to feed weights into the math cores. Language Processing Units (LPUs) eliminate external HBM altogether, packing hundreds of megabytes of ultra-fast **on-chip SRAM** directly onto the silicon die—delivering **80–150+ TB/s** of internal memory bandwidth. The catch is capacity: each chip holds only about 500 MB or less, so a large model is spread across hundreds of linked chips. Because the weights stay in SRAM, tokens stream out at hundreds of words per second with deterministic, zero-jitter timing.

- **Wafer-Scale Chips (e.g., Cerebras):** Cerebras applies the same SRAM-first idea to one dinner-plate-sized chip cut from a whole silicon wafer, and it can train models as well as serve them.

- **Cloud Inference ASICs (e.g., AWS Inferentia, Meta MTIA):** Hyperscalers design custom inference chips tailored specifically to their serving workloads—maximizing low-precision FP8/INT4 math per watt so serving billions of daily requests doesn't bankrupt the power bill.

> **At SPL Cars:** These are **dedicated express highway couriers**: instead of keeping a massive parts warehouse across town, each courier van carries the exact pre-built modules inside its cabin and races down a private expressway straight to the customer's door.
