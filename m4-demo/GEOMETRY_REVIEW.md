# geometry.yaml v0: review from M4 (Ali), 2026-12-01

> **Update 2026-12-02:** M1 has since published v1. The numbers below are for v0. Re-run
> `python3 tools/audit_geometry.py` for v1: H = 76.6 mm, 0.6 H = 46.0 mm (needs femur axis 14.4 mm, minimum in yaml 30 mm),
> max step height at 45 mm is 16 mm (5 deg margin), CoM 38.4 mm inside the support triangle, torque 44%. The main
> findings (crouch, 0.8 H gap, step height, short legs) still apply.

For M1. Nothing in geometry.yaml was changed. All numbers come from the yaml itself and from M4's kinematics
(checked against a MuJoCo model built from the same yaml). Reproduce with `python3 tools/audit_geometry.py`.
H = floor to top of body shell in the default standing pose (proposal slide 5). Here the plate top at a
45 mm femur-axis height gives H = 68.1 mm. If H should include the hip servo tops (+17.5 mm) it is 85.6 mm.

## 1. Crouch and the gap do not fit (project promise: crouch <= 0.6 H, pass an 0.8 H gap)
| | value |
|---|---|
| 0.6 H, 0.8 H | 40.9 mm, 54.5 mm |
| Lowest walking pose in yaml (femur axis 30 mm) | plate top at 53.1 mm = 78% of H |
| Femur-axis height that 0.6 H would need | 17.8 mm (yaml minimum is 30 mm) |
| Highest ToF sensor at that pose | 93 mm above ground (they sit 40 mm above the plate) |
| Hip servo tops at that pose | 70.6 mm |

With H = 85.6 mm (servo tops) the crouch limit is 51.4 mm and the plate top at 53.1 mm still misses it.
And even if the plate fit, the sensor brackets and hip servos would hit a 54.5 mm gap.
Also: below about 40 mm femur height the legs run out of range for walking (see 3).

## 2. Legs are short for this body
Femur 36 mm + tibia 53.8 mm = 90 mm of leg under a 203 x 179 mm body. The first draft
(interfaces/geometry.yaml) had femur 80 mm and tibia 120 mm. In the standing pose the feet sit about where the
body outline is: front feet 7.9 mm past the plate edge, rear feet 11 mm inside it. All six feet are
shifted forward of their hip axes (foot_lateral_offset acts the same way on every leg), so the centre of
the feet is 10.9 mm ahead of the body origin. Static stability is fine (CoM is 39 mm inside the tripod triangle).
Question: is the forward shift intended?

## 3. How far a foot can lift and step (from the coupled table and limits, step length 40 mm)
| femur axis height | max step height, 5 deg margin | with 0 margin |
|---|---|---|
| 35 mm | 3 mm | 8 mm |
| 40 mm | 10 mm | 14 mm |
| 45 mm (nominal) | 16 mm | 20 mm |
| 50 mm | 21 mm | 25 mm |
| 55 mm | 26 mm | 30 mm |

Climbing 0.3 H = 20.4 mm is only possible at the nominal height with zero margin (20 mm), so in practice only
with a raised body. Max step length at 45 mm is about 44 mm. yaml says step_height_capability 20-30 mm: true only at 50-55 mm.

## 4. Servo torque
All 18 servos are MG90S: 0.216 N*m stall (datasheet, 6 V; 0.177 at 4.8 V), 4.5x less than the MG996R
(0.98 N*m) in the design documents. The documents' risk table says "stronger servos on load-bearing joints" for
climbing and self-righting. In the yaml nothing is stronger. Robot weight 7.9 N. One femur servo holds
6.0 N with the foot 36 mm out. Three legs together: 18 N, so self-righting by pushing with one side would use
about 44% of the stall torque in the best case, before real servos (often weaker) and before dynamic loads.
MuJoCo stand test: tripod stance uses 34% of stall at the standing reach, 46% at 30 mm reach.

## 5. Other differences from the design documents (known, but worth confirming)
2S battery and 2 regulators in the yaml; documents say 3S and three 20 A bucks. Mass 0.81 kg; documents say 1.8-2.2 kg.

## Questions for M1
1. Which of the promises are being given up, or will legs/servos change? (1 and 4 cannot be met by the current numbers.)
2. How is H measured: plate top, or including the hip servos?
3. Is the forward foot offset intended?
4. Can the coupled femur/tibia table be extended for lower or higher poses?
