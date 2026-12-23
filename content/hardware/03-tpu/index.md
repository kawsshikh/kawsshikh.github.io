---
title: "TPUs: The Dedicated Stamping Tunnel"
description: "What a TPU is and why Google built a chip only for neural network math."
order: 3
---

A GPU is still a **general-purpose assembly plant**. Even with robotic Tensor Core presses bolted onto every Streaming Multiprocessor bay, a GPU still keeps thousands of flexible CUDA workers, warp schedulers, and local workbenches around so it can switch between rendering 3D video games, running physics simulations, or training neural networks.

When Google looked at AI workloads at massive scale, they asked a radical SPL Cars question: **What if SPL Cars stops making custom vehicles altogether, locks in one flagship model, and replaces the entire flexible factory with a single automated stamping tunnel?**

That is a **TPU (Tensor Processing Unit)**—an **ASIC** (Application-Specific Integrated Circuit) stripped of every graphics feature and hardwired exclusively for neural network matrix math.

![TPU Systolic Array Data Flow](../images/tpu-systolic-array.png)

*TPU Systolic Array Data Flow. Source: Google Cloud*
