---
title: "Comparing AI Chips"
description: "GPU, TPU, inference chip, and NPU side by side."
order: 4
---

| Chip Class | Primary Role | Where Weights Live | Key Superpower | SPL Cars Equivalent |
|---|---|---|---|---|
| **Datacenter GPU** (NVIDIA B200, Rubin) | Frontier training & heavy serving | Massive HBM3e/HBM4 (192–288 GB) | Maximum versatility & ecosystem (CUDA) | Full-scale flexible mega-factory |
| **Cloud TPU** (Google Ironwood, TPU 8t/8i) | Giant-scale training & batch serving | High-capacity HBM | Systolic array efficiency at pod scale | Automated flagship stamping tunnel |
| **Cloud Inference Chip** (Groq LPU / AWS Inferentia) | Ultra-fast, low-cost cloud serving | Ultra-fast on-chip SRAM or tuned HBM | Extreme tokens/sec & lowest cost per query | Express highway courier fleet |
| **On-Device NPU** (Apple Neural Engine / Ryzen AI) | Local phone & laptop AI features | Shared low-power device RAM (LPDDR) | Ultra-low power (1–10W), offline privacy | Nimble electric city scooter |

**The recurring theme** across every single chip we just covered—from 8–22 TB/s HBM on GPUs to 150 TB/s on-chip SRAM on LPUs—is that **when a model is generating text, the math engines are rarely the bottleneck.** Keeping those calculators fed is the real battle—which brings us to the final piece of the silicon puzzle: [Memory and Bandwidth](../05-memory-and-bandwidth/index.md).
