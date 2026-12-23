---
title: "The Memory Hierarchy"
description: "SRAM, HBM, GDDR, and system RAM, from fastest to largest."
order: 2
split: false
---

Just like the **SPL Cars** plant layers storage from a worker's waist belt out to the regional warehouse, AI hardware balances **speed** against **size** across four memory tiers:

## On-Chip SRAM: Registers & L1/L2 Cache

*Waist Tool Belts & Floor Tables*

**The silicon:** Tiny pools of ultra-fast memory etched directly onto the processor die itself (kilobytes to tens of megabytes), moving data at **tens to 100+ TB/s** in a handful of clock cycles.

> **At SPL Cars:** Bolts in the worker's pocket and parts staged right on the assembly table—instant access, zero travel time, but almost zero storage room.

## HBM: High-Bandwidth Memory — HBM3e / HBM4

*Vertical Skyscraper Warehouse*

**The silicon:** Used on datacenter GPUs and TPUs. Instead of spreading memory chips flat around the circuit board, engineers stack memory dies vertically like skyscrapers right beside the processor on a silicon interposer—delivering **80 GB to 288 GB** of capacity at roughly **3 TB/s to 22 TB/s**.

> **At SPL Cars:** A multi-story automated parts tower bolted straight into the side of the factory wall, feeding parts across thousands of parallel conveyor lanes at once.

## GDDR6 / GDDR7 VRAM

*Dedicated Factory Annex*

**The silicon:** Used on consumer graphics cards and workstations (8 GB to 32+ GB). Memory chips sit flat around the GPU on the circuit board, delivering **300 GB/s to 1,800 GB/s**—plenty fast for gaming and local AI, without the five-figure cost of HBM stacking.

> **At SPL Cars:** A dedicated single-story warehouse right next door to the assembly bay, linked by a wide private loading dock.

## System RAM: DDR5 & Unified LPDDR5X

*Front-Office File Room vs. Open-Floor Warehouse*

**The silicon:** Standard desktop/laptop DDR5 feeds the CPU over a narrow bus (~50–90 GB/s)—great for operating systems, painful for large AI math. **Unified Memory** architectures (like Apple Silicon) knock down the wall between CPU and GPU, letting both share one wide pool of high-speed LPDDR5X (up to 400–800+ GB/s) without copying data across a PCIe cable.

> **At SPL Cars:** Standard DDR5 is a narrow hallway to the front office; Unified Memory tears down the partition so both the R&D engineers and the assembly crew pull straight from one giant central warehouse.
