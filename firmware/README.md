# firmware/ — ESP32 DevKit [M2]

PlatformIO, Arduino-ESP32 with FreeRTOS, C++17. Links the `gait/` library.

```
src/
  hal/          PCA9685 x2, 7 VL53L0X, MPU6050, INA226, LED, buzzer; servo write first each tick
  comms/        UDP 4210 in / 4211 out, validate + clamp, watchdog (stop within 1 s)
  fsm/          boot -> idle -> armed -> active (remote | autonomous), fault, e-stop
  safety/       OE e-stop, battery thresholds, fault response
  estimation/   [M3] complementary filter: roll, pitch, upside-down flag
```

Two cores: one control task per tick (latest command → motion step → servo write → one sensor read);
Wi-Fi/UDP run on the other core and hand over only the latest command.
