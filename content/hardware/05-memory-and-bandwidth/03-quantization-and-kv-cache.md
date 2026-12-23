---
title: "Quantization and the KV Cache"
description: "Two everyday techniques that shape how much memory a model needs."
order: 3
---

Because bandwidth is precious, AI engineers lean on two everyday techniques. One shrinks the model; the other spends memory to save work:

- **Quantization (Lighter, Compact Packaging):** Storing every model weight as a 16-bit decimal (FP16) takes **2 bytes per parameter** (a 70B model needs ~140 GB). **Quantization** rounds weights down to 8-bit (FP8/INT8) or 4-bit (INT4/FP4) numbers—shrinking that 70B model to **~35–40 GB** so it fits onto a single workstation or datacenter GPU and streams down the conveyor belt **2× to 4× faster** with minimal quality loss.

- **The KV Cache (The Live Conversation Clipboard):** As a chat grows longer, the model avoids recomputing earlier tokens by storing their attention keys and values in VRAM (**the KV Cache**). Longer prompts and bigger batch sizes expand this clipboard inside VRAM—meaning high-context sessions need extra warehouse headroom beyond the model weights alone.
