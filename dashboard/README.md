# dashboard/ — web UI and 3D twin [M5]

Vite, three.js with `urdf-loader`, uPlot and the browser Gamepad API.

- **3D twin:** URDF generated from `interfaces/geometry.yaml`, posed by the 18 commanded joint angles
  and body roll/pitch, ≥ 5 Hz.
- **Plots (≥ 5):** joint angles, foot trajectories, roll and pitch, current and voltage, gait phase.
- **Controls:** the five gait parameters (ranges from `config/`), mode switch, arm, actions, e-stop.
- **Video:** MJPEG directly from `hexcam.local:81/stream`.
