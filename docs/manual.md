# Hexplorer — Design Manual (summary)

The full manual is [source/design-manual.pdf](source/design-manual.pdf) (4 Nov 2026). It is the design
baseline: shared conventions, chosen hardware, architecture, technology stack and working rules. It
does **not** decide how each module is designed; that is the job of the [module specs](modules/).

| Chapter | Topic | In this repo |
|---|---|---|
| 1 | About the manual, status labels (Decided / Proposed / Candidate / Open) | — |
| 2 | Product and architecture | [README](../README.md) |
| 3 | Commitment baseline (committed, target, out of scope) | [README](../README.md) |
| 4 | Shared conventions | [interfaces/conventions.md](../interfaces/conventions.md) |
| 5 | Hardware baseline | [electrical/](../electrical/), [interfaces/geometry.yaml](../interfaces/geometry.yaml) |
| 6 | Design boundaries and architectural rules | below |
| 7 | Technology stack | below |
| 8–9 | Writing a module document, module guides | [modules/](modules/) |
| 10 | Interfaces and communication | [interfaces/protocol.md](../interfaces/protocol.md) |
| 11 | Repository layout | [README](../README.md) |
| 12 | Development and testing rules | [README](../README.md) |

## Architectural rules (6.1)

1. Real-time motion on the robot. Nothing in a motion loop depends on Wi-Fi.
2. Heavy and interactive work on the laptop.
3. One command path: remote and autonomous send the same high-level command; behavior never sends joint angles.
4. One gateway: only the bridge talks to the robot.
5. The robot is safe on its own: link loss → stable stop within 1 s.
6. Commanded, not measured, joint angles.
7. One source of truth: geometry, calibration and parameter ranges are defined once and generated.
8. Same motion code everywhere.

## Technology stack (7)

| Area | Tools |
|---|---|
| CAD and printing | Fusion 360 / Onshape / FreeCAD; PrusaSlicer / Cura / Bambu Studio; PETG, PLA |
| Electrical | KiCad / Fritzing / draw.io; spreadsheets for power and torque budgets |
| Firmware | PlatformIO, Arduino-ESP32 + FreeRTOS, C++17 |
| Firmware libraries | Adafruit PWM Servo Driver, Pololu VL53L0X, MPU6050 lib, INA226 lib, esp32-camera |
| Motion library | C++17, CMake, GoogleTest or Catch2 |
| Physics simulation | MuJoCo (C++) |
| Laptop software | Python 3 + uv; asyncio, websockets |
| Vision | OpenCV (`cv2.aruco`), NumPy |
| Dashboard / twin | Vite, three.js + urdf-loader, uPlot, Gamepad API |
| Analysis | Jupyter, matplotlib, SymPy |
| Collaboration | Git, GitHub (PRs, issues, Actions) |
| Docs | Markdown, LaTeX, draw.io / Excalidraw / Mermaid, Pandoc |
