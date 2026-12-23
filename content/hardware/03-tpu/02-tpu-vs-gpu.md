---
title: "TPU vs. GPU"
description: "Where TPUs shine, and why GPUs are still everywhere."
order: 2
---

- **Where TPUs Shine:** Massive, predictable matrix multiplications—such as training frontier LLMs or serving high-volume cloud inference inside **TPU Pods** (where thousands of TPUs link directly over high-speed optical interconnects without needing host CPUs in between).

- **Where GPUs Still Win:** Flexibility and ecosystem. Because a TPU removes programmable shader cores and branch-friendly schedulers, irregular code, custom research operators, and non-matrix tasks run awkwardly on it—whereas a GPU's **CUDA** ecosystem handles any new model architecture on day one.
