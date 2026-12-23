---
title: "Training vs. Inference Hardware"
description: "How the two jobs stress silicon in opposite ways."
order: 1
---

Training and inference stress silicon in opposite ways:

- **Training (Heavy Manufacturing):** Processes massive batches of data at once, runs both forward and backward passes (backpropagation), updates billions of weights, and requires high numerical precision (BF16/FP32) so tiny learning adjustments don't get rounded away.

- **Inference (Express Delivery):** Drops backward passes and gradient updates completely, often compresses weights down to lightweight **4-bit or 8-bit formats (INT4, INT8, FP8)**, and faces one brutal bottleneck: **generating one token at a time** as fast and cheaply as possible for an impatient human watching the screen.

Because inference doesn't need training machinery, chipmakers can trim what only training needs and build two specialized classes of inference silicon: [datacenter inference chips](02-datacenter-inference-chips.md) and [edge NPUs](03-edge-npus.md).
