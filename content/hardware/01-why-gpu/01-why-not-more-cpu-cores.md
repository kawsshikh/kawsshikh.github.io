---
title: "Why Not Just Add More CPU Cores?"
description: "Cost, heat, and coordination limits that stop CPUs from scaling like GPUs."
order: 1
---

Look at the payroll math at **SPL Cars**: one elite R&D engineer costs **\$500,000 a year**, whereas that exact same budget hires **10 assembly-line workers**. If you already have a massive assembly floor ready to bolt parts together, hiring thousands of \$500k engineers to tighten single screws makes zero sense.

Chipmakers face the exact same budget—except instead of dollars, their currency is **silicon area, electricity, and heat**:

- **Silicon Cost & Power per Core:** Every CPU core carries heavy "management overhead" (branch predictors, out-of-order schedulers, and large private caches). That makes each core physically large and power-hungry—burning several watts at 5+ GHz just to run basic arithmetic. A GPU core strips out that overhead, letting engineers pack **dozens of simple math cores** into the space and power budget of a single CPU core.

- **Heat Density (The Thermal Wall):** While a full AI GPU draws huge total power across the whole board, it spreads that energy across thousands of slower, simpler math units. Cramming 2,000 high-speed, complex CPU cores onto one chip would concentrate extreme heat into tiny hotspots that even massive cooling systems couldn't carry away fast enough.

- **Coordination Traffic Jams:** Even if you cooled them, thousands of independent CPU cores constantly checking shared memory would spend more time syncing notes with each other than doing actual math.
