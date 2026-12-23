---
title: "Why GPUs?"
description: "Why AI runs on GPUs instead of CPUs, told through a car factory."
order: 1
---

Remember asking your parents for a laptop "for school and coding," only to immediately insist it needed a dedicated graphics card? That single requirement instantly gave away the real urgency—it wasn't spreadsheets, it was keeping up with the 3D games your classmates were playing.

You already knew the CPU mattered, yet no matter how powerful a CPU you bought, rendering complex 3D worlds without a GPU was painful. The exact same bottleneck governs modern AI.

To see why, imagine you are the founder of **SPL Cars**.

You hire **16 elite engineers** at \$500k a year to invent a futuristic vehicle from scratch. They spend a year designing blueprints, diagnosing electrical faults, testing edge cases, and verifying that every system works together. Once they unveil the prototype, critics love it—and **100,000 pre-orders** flood in overnight.

Do you put those 16 engineers on the factory floor to hand-build all 100,000 cars? Of course not. Even though each engineer is brilliant and versatile enough to assemble a car from start to finish, 16 people working step-by-step would take years to clear that backlog.

Instead, you build a massive assembly line staffed with **thousands of specialized line workers** at \$40k–\$60k a year each. Each worker handles one narrow, repeatable action—tightening a single bolt, welding one seam, spraying one panel—working in parallel across thousands of stations so a finished car rolls off the line every few hours. Even better, because the stations are **reprogrammable**, if next year's model changes a bolt pattern, the line adapts to the new instructions almost immediately.

- **The CPU is your team of 16 elite engineers:** Fast at complex, sequential reasoning and unpredictable decisions, but limited in how many identical jobs they can crank out at once.

- **The GPU is your floor of thousands of assembly-line workers:** Built for massive parallel throughput on simple, repetitive math—and flexible enough to run whatever new model architecture you hand it next.
