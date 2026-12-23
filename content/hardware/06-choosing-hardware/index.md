---
title: "Choosing the Right Hardware"
description: "A quick reference for matching hardware to the job."
order: 6
---

| Hardware Type | Primary Strengths | Bottleneck / Trade-Off | Best Real-World Workload | SPL Cars Role |
|---|---|---|---|---|
| **CPU** | Complex branching, OS control, ultra-low single-thread latency | Few cores (4–288) and limited DDR5 bandwidth (~50–90 GB/s on desktops, several hundred on servers) | App logic, tokenization, databases, orchestration | **Elite R&D Engineers** solving custom prototypes |
| **Consumer / Workstation GPU** | Thousands of CUDA + Tensor Cores, fast GDDR VRAM (8–96 GB), full CUDA support | Capped VRAM capacity compared to HBM datacenter boards | Local LLMs, fine-tuning, image/video generation, prototyping | **Local Assembly Plant** with a private annex warehouse |
| **Datacenter AI GPU** | Massive HBM3e/HBM4 (80–288 GB at ~3–22 TB/s) + NVLink multi-GPU fusion | High cost (\$30k+), high power draw (700W–1,400W) | Frontier model training & high-concurrency cloud serving | **Industrial Mega-Factory** with skyscraper HBM towers & rail tunnels |
| **Cloud TPU** | Systolic array efficiency, minimal control overhead, massive optical pod scaling | Less flexible for non-matrix code or custom research kernels | Giant-scale LLM training & high-volume Google Cloud serving | **Automated Stamping Tunnel** built for one flagship model |
| **Cloud Inference Chip** (e.g., Groq LPU, Inferentia) | On-chip SRAM or tuned pipelines for extreme tokens/sec & low cost per query | Not built for training frontier models from scratch | Real-time voice agents, coding assistants, high-volume APIs | **Express Highway Courier Fleet** built for rapid delivery |
| **Edge NPU** | Ultra-low power (1–10W), zero-copy shared RAM, 100% offline privacy | Built only for small, quantized (INT4/INT8) models | On-device transcription, camera effects, local OS assistants | **Electric City Scooter** parked in your driveway |
