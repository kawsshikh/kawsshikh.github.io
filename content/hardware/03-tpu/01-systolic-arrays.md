---
title: "Systolic Arrays"
description: "How a TPU passes data between neighbors instead of going back to memory."
order: 1
---

To understand why TPUs consume far less power and achieve massive throughput on giant AI models, look at how a GPU moves parts compared to how a TPU's **Systolic Array** moves data:

- **The GPU Assembly Bay Way (Constant Trips to the Table):** In a GPU, every time a worker or robotic press finishes one math step, it sets the intermediate result back down on the local workbench (Shared Memory/Registers) or sends it back to the staging dock so the next instruction can pick it up. That constant reading and writing burns time and electricity.

- **The TPU Systolic Array Way (Bucket-Brigade Handoff):** Named after the rhythmic *systole* heartbeat pumping blood forward in waves, a **Systolic Array** (such as a 128 × 128 or 256 × 256 grid of multiply-accumulate cells) eliminates those workbench round-trips.

  1. **Pre-loaded Weights:** Each station in the grid already holds one model weight in place.

  2. **Wave-by-Wave Flow:** Input numbers enter from the left edge of the tunnel. On every single clock tick—like a metronome beat—each station multiplies its held weight by the incoming number, adds the result to the running total arriving from above, and **passes both the input and the updated sum directly to its immediate neighbor** to the right and below.

  3. **Zero Memory Detours:** By the time a wave of numbers exits the far edge of the grid, thousands of matrix multiplications have finished without ever touching main memory in between.

> **At SPL Cars:** Instead of workers walking back and forth to a parts table after every bolt, workers stand shoulder-to-shoulder in a giant grid: as a car frame glides smoothly down the tunnel, each station snaps its pre-assigned part on in one rhythmic beat and slides it straight into the next station's hands.
