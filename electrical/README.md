# electrical/ — schematics, wiring, pin map [M1 + M2]

Power chain: 3S LiPo → fuse → shunt (INA226) → switch → PDB → three 20 A row bucks (6.0–6.5 V) → servos.
PDB 5 V → both ESP32 boards. Single-point ground. Servo power never passes through the PCA9685 boards.

I²C bus (400 kHz, 11 devices): PCA9685 #1 0x40 · PCA9685 #2 0x41 · INA226 0x44 · MPU6050 0x68 · VL53L0X 0x30–0x36.
