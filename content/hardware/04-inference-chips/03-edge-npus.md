---
title: "Edge NPUs"
description: "The small, low-power AI chips inside phones and laptops."
order: 3
---

You shouldn't need to send a request across the internet to a 1,000-watt datacenter GPU just to blur your webcam background, transcribe a voice note, or autocomplete a text message.

Modern phones, laptops, and cars embed an **NPU (Neural Processing Unit)**—such as Apple's Neural Engine, Qualcomm Hexagon, or Intel/AMD AI engines—directly inside the main System-on-Chip (SoC) right beside the CPU and integrated GPU:

- **Built for Battery Life (A Few Watts, Not Hundreds):** While a datacenter GPU burns 700–1,400 watts, a mobile or laptop NPU runs on **1 to 10 watts**—crunching quantized INT8 and INT4 neural network layers quietly in the background without spinning up loud fans or draining your battery in twenty minutes.

- **Zero-Copy Shared Memory:** Sitting directly on the same silicon package as the CPU, an NPU reads quantized model weights straight from the device's unified LPDDR memory—keeping personal photos, voice recordings, and private documents 100% offline on your device.

> **At SPL Cars:** An NPU is a **nimble electric city scooter** parked in your own driveway: it won't haul steel beams or manufacture a new car from scratch, but for short daily errands around the neighborhood, it is silent, instant, and costs almost zero fuel.
