# Hexplorer

**A hexapod exploration robot** · Sixpoint Dynamics · Computer Engineering Project, Group 1
Final delivery: **29 December 2026**

Hexplorer is a six-legged walking robot with 18 servos (three per leg) and a 3D-printed body of about
20–30 cm. An operator can drive it over Wi-Fi using live video, or it can traverse a loop-free maze on
its own until it reaches an ArUco marker. It climbs, crawls under or goes around obstacles, rights
itself when flipped, and is mirrored live by a 3D twin and a dashboard with plots and tunable gait
parameters.

## Committed features

| Feature | Pass criterion |
|---|---|
| Walking | Forward, backward, turning in place, ≥ 0.15 L/s, tripod and wave gaits |
| Uneven terrain | Height variations up to 20% H |
| Gap crossing | Crouch ≤ 60% H; pass an 80% H, 3 L gap on live video only; 3 of 5 trials |
| Obstacles and steps | Climb up to 30% H; taller: detect within 1 L, go around or crawl under (autonomous) |
| Self-righting | Upside down to standing within 30 s; 3 of 5 trials |
| Maze traversal | Reach the destination marker in a loop-free maze (autonomous) |
| Live camera view | ≥ 320×240, ≥ 10 fps, ≤ 1 s delay, within 5 m |
| Remote mode and switching | Gamepad or GUI control; switch between remote and autonomous |
| Safety | Stop within 1 s of losing communication; physical switch cuts servo power |
| 3D simulation | Mirrors all 18 joint angles at ≥ 5 Hz |
| 2D plots | ≥ 5 live plots: joint angles, foot trajectories, roll/pitch, current/voltage, gait phase |
| Manual variable control | Gait type, step height, step length, speed, body height — each with a visible effect |

H = standing height, L = body length (defined in the proposal, measured on the finished robot).

## Architecture

- **ESP32 DevKit (main controller)** — everything real-time: gait, kinematics, leveling,
  self-righting, state machine, safety. Drives 18 MG996R servos through two PCA9685 boards and reads
  7× VL53L0X ToF, MPU6050 and INA226 on one I²C bus.
- **ESP32-CAM** — only streams MJPEG video (`hexcam.local:81/stream`).
- **Laptop** — the bridge (only gateway to the robot), perception, maze behavior, dashboard, 3D twin
  and virtual robots.

| Link | Transport | Port | Rate |
|---|---|---|---|
| Bridge → robot (commands) | UDP | 4210 | ~20 Hz |
| Robot → bridge (telemetry) | UDP | 4211 | ~50 Hz |
| ESP32-CAM → perception, dashboard | HTTP MJPEG | 81 | ≥ 10 fps |
| Bridge ↔ laptop programs | WebSocket, JSON | 8765 | ~20 Hz to UI |

## Modules

| Module | Scope | Main folders |
|---|---|---|
| **M1** Mechanical & power | Body, legs, mounts, power chain, `geometry.yaml` | `mechanical/`, `electrical/`, `interfaces/geometry.yaml` |
| **M2** Electronics, firmware & safety | HAL, comms + watchdog, state machine, safety, calibration, camera | `firmware/`, `firmware-cam/`, `interfaces/protocol.h` |
| **M3** Perception | Orientation (robot), ToF, walls, obstacles, ArUco (laptop) | `firmware/src/estimation/`, `laptop/perception/` |
| **M4** Gait, kinematics & behavior | IK/FK, gaits, body control, sequences, maze behavior | `gait/`, `laptop/behavior/` |
| **M5** Simulation & dashboard | Bridge, dashboard, 3D twin, recorder, virtual robots | `laptop/bridge/`, `dashboard/`, `sim/` |

## Repository layout

```
hexplorer/
├── interfaces/        shared contract (protocol.h, protocol.md, conventions.md, geometry.yaml, calibration.yaml)
├── config/            network, gait parameter ranges, battery thresholds
├── gait/              C++17 motion library, no Arduino code               [M4]
├── firmware/          ESP32 DevKit (PlatformIO)                           [M2]
│   └── src/           hal/ comms/ fsm/ safety/ estimation/[M3]
├── firmware-cam/      ESP32-CAM video server                              [M2]
├── laptop/
│   ├── common/        Python mirror of protocol.h                         [M2+M5]
│   ├── bridge/                                                            [M5]
│   ├── perception/                                                        [M3]
│   └── behavior/                                                          [M4]
├── dashboard/         web UI and 3D twin                                  [M5]
├── sim/               fake, kinematic and MuJoCo robots                   [M5]
├── tools/             code generation, calibration, replay
├── mechanical/        CAD, STL, BOM                                       [M1]
├── electrical/        schematics, wiring, pin map                         [M1+M2]
├── data/              NOT in git: recordings (shared drive)
└── docs/              manual, module specs, decision records, source PDFs
```

## Working rules (manual ch. 12)

1. **Interfaces first.** `interfaces/` is agreed before module code depends on it; later changes go
   through a PR approved by every affected module, with a protocol version bump.
2. **One source of truth.** Code, URDF and the MuJoCo model are generated from the YAML files in
   `interfaces/` — never typed by hand.
3. **Same motion code everywhere.** `gait/` runs unchanged on the ESP32 and in simulation.
4. **`main` always builds.** Work on branches; merge through reviewed pull requests.
5. **New code runs on the virtual robot before the real one.**

Integration order: protocol test → fake robot ↔ bridge ↔ dashboard → kinematic robot → MuJoCo closed
loop → power bench → I²C bench → single leg → robot on stand → floor remote → floor autonomous.

## Documents

- [Project proposal](docs/source/project-proposal.pdf)
- [Design manual](docs/source/design-manual.pdf) · [summary](docs/manual.md)
- [Module documentation](docs/source/module-documentation.pdf) · [per-module specs](docs/modules/)
- Presentations: [proposal](docs/source/proposal-presentation.pptx), [module design overview](docs/source/module-design-overview.pptx)

## Team

Metehan Özel · Ali Eren Akbaş · Yusuf Çınar · Ahmet Aydın · Mehmet Eroğlu · Furkan Kerim Dereci ·
Ahmet Furkan Bilgin · Selim Enes Dündar · Muhammed Hüseyin Araboğa · Cansu Badel Güler
