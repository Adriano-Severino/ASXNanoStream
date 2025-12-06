# ASXNanoStream Protocol (NSP)
> **High-Efficiency Serial Protocol for Low-Bandwidth IoT & Telemetry**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/Platform-Embedded%20|%20IoT-blue)](https://github.com/)
[![Status](https://img.shields.io/badge/Status-Active%20Development-green)](https://github.com/)

## 🚀 Overview

**ASXNanoStream** is a text-based, ultra-compact interpreted protocol designed for **constrained environments** (LoRaWAN, Sigfox, Satellite, Microcontrollers).

Unlike standard formats like JSON or XML which introduce significant overhead, ASXNanoStream combines **Run-Length Encoding (RLE)**, **Delta Encoding**, and **Imperative Commands** into a single human-readable stream.

---

## ⚡ Real-World Benchmark

We compared ASXNanoStream against standard JSON for transmitting a 32x32 LED Matrix frame (1024 pixels) typical in smart city displays.

| Protocol | Payload Size | Cost (Sat @ $0.01/kB) | Efficiency |
|----------|--------------|-----------------------|------------|
| **JSON (Standard)** | 3,096 bytes | $0.03096 | 0% (Baseline)|
| **ASXNanoStream** | **21 bytes** | **$0.00021** | **🚀 99.3%** |

> *Simulation code available in `benchmark_graph.py`*

---

## 📊 Visual Benchmark
![Benchmark Graph](docs/images/benchmark_graph.png)

## 📖 Protocol Specification

### 1. Command Reference
ASXNanoStream uses a concise syntax to define state, time, and space.

| Command | Description | Example |
|:-------:|-------------|---------|
| `1b` / `0b` | **Binary State** (On/Off, High/Low) | `1b` (Turn On) |
| `+Nv` / `-Nv` | **Analog Delta** (Voltage Change) | `+10v` (Rise 10 units) |
| `x[N]-` | **Loop/Repeat** (Executes N times) | `x5-1b` (Blink 5 times) |
| `&` | **End Loop** | Marks end of repeat block |
| `ms` | **Time Duration** (Milliseconds) | `500ms` (Wait 0.5s) |
| `z` | **Move Down** (New Line) | `z` (Next row) |
| `w` | **Move Up** | `w` (Previous row) |
| `t` | **Move Back** | `t` (Left) |
| `F` | **Move Forward** | `F` (Right) |
| `#` | **Separator** | Delimiter for commands |

### 2. Grammar (EBNF)
For parser implementers, the syntax is defined as:

```ebnf
stream = { command_block } ;
command_block = [ loop_prefix ], action, [ time_suffix ], [ separator ] ;

(* Control Structures *)
loop_prefix = "x", integer, "-" ;
separator = "#" | "&" ;

(* Actions *)
action = binary_action | analog_action | spatial_action ;
binary_action = integer, "b" ;
analog_action = [ sign ], integer, "v" ;
spatial_action = "z" | "w" | "t" | "F" ;

(* Time Domain *)
time_suffix = integer, "ms" ;
integer = digit, { digit } ;
```

---

## 💡 Examples

### 1. Digital Control (IoT Heartbeat)
*Scenario:* Blink an LED 5 times (ON/OFF) with 353ms interval.

**Code:**
```text
x5-1b353ms0b353ms&
```

### 2. Analog Telemetry (ECG Signal) - PROOF OF CONCEPT ONLY

> ⚠️ **MEDICAL DISCLAIMER**  
> This ECG implementation is a **research prototype for data compression engineering only**.  
> It is **NOT** a medical device and has **NOT** been validated, certified, or approved by any regulatory agency (FDA, ANVISA, CE, or equivalent).  
> **DO NOT USE** for clinical diagnosis, patient monitoring, or any medical decision-making.  
> Any medical application requires:
> - Clinical validation studies
> - Regulatory approval (FDA 510(k), CE Mark, etc.)
> - Compliance with IEC 60601 standards
> - Review by qualified medical professionals

*Scenario:* Transmit a heart wave (Rise, Drop, Stabilization). Instead of sending raw values (1024, 1034, 1029), we send deltas.

**Code:**
```text
+10v1ms -5v1ms -2v1ms x4-0v1ms#&
```
*Translation:* Rise 10v, Drop 5v, Drop 2v, then hold steady (0v variation) for 4 cycles.

![ECG Graph](docs/images/ECGgraph.png)

*This example demonstrates data compression feasibility only. Signal reconstruction accuracy (PRD < 2%) was measured against MIT-BIH Arrhythmia Database for engineering validation purposes.*


## Note: This implementation is a Proof of Concept for data engineering

### 3. Matrix Display (The 99% Compression Case)
*Scenario:* A mostly black screen with a line in the middle.

**Code:**
```text
x500-0bx24-1bx500-0bz
```

---

![Matrix Image](docs/images/Matrix.png)
![Matrix Image](docs/images/Matrix_graph.png)

## 🛠️ Usage (Python)

Clone the repository and run the example:

```bash
git clone https://github.com/Adriano-Severino/ASXNanoStream.git
cd ASXNanoStream
python3 benchmark_graph.py
```

## 🤝 Contributing
We welcome contributions! Please submit Pull Requests for parsers in C++, Rust, and JavaScript.

## 📄 License
This project is licensed under the MIT License - see the `LICENSE` file for details.
