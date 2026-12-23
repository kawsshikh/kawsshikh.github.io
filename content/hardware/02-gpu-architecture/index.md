---
title: "GPU Architecture"
description: "A tour of the parts inside a GPU, from a single core to the memory controllers."
order: 2
---

If a GPU is a mega-factory built to crank out 100,000 cars at once, it isn't just an empty room filled with random workers. Every square millimeter of silicon is organized like a tightly engineered manufacturing plant—from the individual worker holding a wrench up to the central loading docks:

## CUDA Cores / Stream Processors

*Individual Line Workers*

**The silicon:** The smallest arithmetic circuits (FP32 and INT32 ALUs) on the chip, built to add or multiply one pair of numbers per clock tick.

> **At SPL Cars:** Each CUDA core is one assembly-line worker standing at a station with a single hand tool—fast, reliable, and dedicated to tightening one bolt or welding one seam on the chassis in front of them.

## Tensor Cores / Matrix Cores

*Heavy Robotic Matrix Presses*

**The silicon:** Specialized hardware engines bolted right next to standard cores that multiply and accumulate entire grids of numbers (matrices) in a single clock tick.

> **At SPL Cars:** Instead of asking 64 workers to tighten 64 bolts one by one, you install giant multi-head robotic presses. In one synchronized stamp, a **Tensor Core** bolts and welds an entire engine block onto the frame—giving modern AI models their massive speed boost.

## Warp Schedulers

*Zone Supervisors with Megaphones*

**The silicon:** Lightweight control units that broadcast the exact same instruction to a synchronized bundle of **32 threads** (called a **warp**) simultaneously, saving the chip from giving every core its own complex brain.

> **At SPL Cars:** Rather than paying 32 managers to whisper separate instructions to 32 workers, one zone supervisor stands on a catwalk with a megaphone and calls out one step at a time—*"Grab bolt! Position wrench! Tighten!"*—so all 32 workers move in exact lockstep.

## Registers & L1 Cache / Shared Memory

*Waist Tool Belts & Local Workbenches*

**The silicon:** Ultra-fast on-chip SRAM sitting directly inside each compute cluster. **Registers** hold active variables for instant, zero-cycle thread switching, while **Shared Memory** acts as a fast scratchpad where neighboring threads exchange intermediate numbers without making slow trips back to VRAM.

> **At SPL Cars:**
>
> - **Registers** are the **tool belt around each worker's waist**—because every worker keeps their own bolts and wrenches right on their belt, if one car pauses for an inspection, the worker immediately pivots to the next prepped car without wasting a single second.
>
> - **Shared Memory** is the **shared steel workbench** sitting between neighboring stations—worker A sets a sub-assembly onto the table and worker B picks it up immediately, without walking all the way back to the main warehouse.

## Streaming Multiprocessors (SMs) / Compute Units (CUs)

*Self-Contained Assembly Bays*

**The silicon:** The core modular building block of a GPU. A single **SM** bundles dozens of CUDA cores, several Tensor Cores, warp schedulers, registers, and L1/Shared Memory into one complete work cell—and a flagship GPU stamps dozens or over a hundred identical SMs across the silicon die.

> **At SPL Cars:** An SM is one **complete, self-contained assembly bay**—housing its own crew of line workers, robotic presses, megaphone supervisors, and shared workbenches. To scale up production, SPL Cars simply stamps 100+ identical assembly bays side by side across the factory floor.

## Shared L2 Cache & Memory Controllers

*Central Staging Area & High-Speed Loading Docks*

**The silicon:** A large pool of on-chip memory shared across all SMs, wired through a wide memory bus to external **VRAM** (GDDR or HBM) so every assembly zone stays continuously supplied with model weights.

> **At SPL Cars:** **VRAM** is the giant parts warehouse bolted outside the building, the **Memory Controllers** are the wide, multi-lane loading docks bringing pallets inside, and the **Shared L2 Cache** is the central staging zone right in the middle of the plant where every assembly bay grabs fresh bins of parts before its conveyor belt ever runs dry.
