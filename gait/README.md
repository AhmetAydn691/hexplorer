# gait/ — motion library [M4]

C++17 library that runs **unchanged** on the ESP32 and in simulation (manual 6.1 rule 8). No Arduino
code here; only the hardware layer in `firmware/` differs.

Submodules (M4 spec §5): kinematics (closed-form IK/FK) · gait generator (phase clock, tripod/wave) ·
body controller (height, crouch, IMU leveling) · sequences (climb, self-righting roll) · parameter
manager.

Closed-form IK per leg (leg frame, manual 4.3), with `r = sqrt(x² + y²) − Lc` and `D² = r² + z²`:

```
q1     = atan2(y, x)
sin q3 = (D² − Lf² − Lt²) / (2·Lf·Lt)
q2     = atan2(z, r) − atan2(−Lt·cos q3, Lf + Lt·sin q3)
```

Build and test: CMake + GoogleTest.
