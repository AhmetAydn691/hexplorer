# Module specifications

Version 0.1 · 7 November 2026. Full text with diagrams:
[../source/module-documentation.pdf](../source/module-documentation.pdf). Each spec follows the
11-section template of manual chapter 8.

| Module | Promises | Code |
|---|---|---|
| **M1 Mechanical & power** | P1 leg geometry (stand, crouch ≤ 60% H, 30% H step, roll) · P2 torque within MG996R · P3 power + switch · P4 sensor mounts | `mechanical/`, `electrical/` |
| **M2 Electronics, firmware & safety** | P1 servo output · P2 telemetry · P3 stop ≤ 1 s on link loss · P4 OE e-stop + battery · P5 live video | `firmware/`, `firmware-cam/` |
| **M3 Perception** | P1 obstacles/steps within 1 L · P2 walls (distance, angle) · P3 orientation + upside-down · P4 ArUco goal marker | `firmware/src/estimation/`, `laptop/perception/` |
| **M4 Gait, kinematics & behavior** | P1 walking ≥ 0.15 L/s · P2 20% H terrain · P3 crouch walking · P4 climb 30% H · P5 self-righting ≤ 30 s · P6 five parameters · P7 maze | `gait/`, `laptop/behavior/` |
| **M5 Simulation & dashboard** | P1 3D twin ≥ 5 Hz · P2 five plots · P3 parameters · P4 control + modes · P5 video · P6 MuJoCo maze loop | `laptop/bridge/`, `dashboard/`, `sim/` |

When behaviour or an interface changes, the pull request updates the matching module spec
(manual 12.5).
