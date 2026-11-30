# sim/ — virtual robots [M5]

They speak the real UDP protocol, so nothing above the bridge can tell them from hardware
(manual 12.3):

1. **Fake robot:** synthetic telemetry.
2. **Kinematic robot:** the `gait/` library on the PC, no physics.
3. **MuJoCo robot:** physics, torque-limited servos, simulated ToF, IMU and camera, maze scene.
