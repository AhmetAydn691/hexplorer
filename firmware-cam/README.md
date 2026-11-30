# firmware-cam/ — ESP32-CAM video server [M2]

Runs **only** an MJPEG server at `hexcam.local:81/stream` (≥ 320×240, ≥ 10 fps, ≤ 1 s delay within
5 m). Never talks to the main ESP32. Own 5 V lead with 470 µF; USB unplugged on robot power.
