# Study notes: what I built for M4 and how to learn it

Read this top to bottom once. It goes from the idea to the files. Every section says which file to open.

## 1. What M4 is
M4 = the "legs brain". It does three things:
1. **Kinematics**: convert between foot positions and joint angles (`src/kinematics.c`).
2. **Gait**: decide when each leg lifts and where it puts down (`python/gait.py`, `gait_path.py`).
3. **Behavior**: decide where the robot goes, from sensors (`python/wall_follow.py`).
The output on the real robot would be 18 angles (6 legs x 3 joints) sent to the servos. Here we only simulate.

## 2. The robot in 60 seconds
- 6 legs. Each leg has 3 joints: **coxa** (swings the leg left/right, axis up), **femur** (lifts, axis sideways), **tibia** (the lower leg, axis sideways).
- Sizes: femur 36 mm, tibia 53.8 mm. Everything comes from `geometry.yaml` (made by M1). Never edit it by hand.
- Zero pose: leg straight out, femur horizontal, tibia pointing down. Signs: coxa + = counter-clockwise from above, femur + = knee up, tibia + = foot outward.
- Legs: FL, ML, RL (left side, front to rear), FR, MR, RR. Tripod groups: A = FL, MR, RL; B = FR, ML, RR.

## 3. Kinematics: the core idea
**FK** (angles to foot): add up the leg segments. Open `hx_leg_fk` in `src/kinematics.c`. Horizontal distance `d = 0.02 + Lf cos(q2) + Lt sin(q2+q3)`, height `z = h_f + Lf sin(q2) - Lt cos(q2+q3)`, then the coxa angle rotates it.
**IK** (foot to angles), `hx_leg_ik`:
1. The foot sits 14.5 mm to the side of the leg plane, so first find the coxa angle with that offset (`u = sqrt(x²+y²-l²)`, `q1 = atan2(y,x) - atan2(l,u)`).
2. Now it is a flat two-link arm problem (femur + tibia). The law of cosines gives the knee angle: `sin q3 = (r²+h²-Lf²-Lt²)/(2 Lf Lt)`.
3. Then `q2` follows. We always take the knee-up solution.
Why it matters: no iteration, so it is fast enough for every control tick on the ESP32.
**Limits** (`hx_check_limits`): coxa ±35°, femur and tibia ranges, plus a table that couples femur and tibia (some pairs collide). We keep a 5° safety margin.
**How we know it is right** (`test/test_kinematics.cpp`): hand numbers, round trips (IK then FK must return the start), and M1's 762-row oracle.
Exercise: change one number in a test and see which test fails. Try to explain why.

## 4. The "no hard-coded numbers" pipeline
`geometry.yaml` -> `tools/gen_geometry.py` -> `build/generated/hx_geometry.h` -> C code. CMake runs the generator automatically. Python reads the same yaml through `python/hexlib.py`. Result: when M1 changed the design, I replaced one file and everything followed. Same idea for MuJoCo (`tools/gen_mujoco.py`).

## 5. Python calling C
`CMakeLists.txt` also builds `libhexplorer_motion.so`. `python/hexlib.py` loads it with `ctypes`. So the plots and animations use the **same C code** that would run on the robot, not a copy.

## 6. Gaits (`python/gait.py`, `gait_path.py`)
- A **gait** = a phase offset per leg. Phase runs 0 to 1 each cycle. A leg is in the air (swing) for part of it and on the ground (stance) for the rest. The ground part is the **duty** (duty 0.5 means half the time on the ground).
- **Tripod**: groups A and B, offsets 0 and 0.5, duty 0.5. Always 3 feet on the ground. Fast.
- **Wave**: one leg at a time, rear to front, duty 5/6. Slow, very stable.
- Foot path (`foot_target`): stance = straight line backward; swing = half-ellipse forward and up.
- Body speed = step_length x frequency / duty. Check: 40 mm x 0.5 / 0.5 = 40 mm/s, which MuJoCo confirmed.
- Bug story to remember: a test caught that my wave ran front to rear; the sign of the phase offset was wrong. This is why we write tests.

## 7. The five live parameters
gait type, step height, step length, speed, body height. They live in `python/gait_animation.py`. Ranges come from `config/gait_params.yaml`. The 30 mm default there is too high for this robot, so my default is 15 mm.

## 8. Behavior: maze (`python/maze.py`, `wall_follow.py`)
- Maze: random tree (no loops) built by depth-first search; goal = farthest cell.
- Sensors: distances front/left/right with a maximum range from the yaml.
- Rule (`decide`): if the left is open turn left; else forward if open; else right; else turn back. Keeping a hand on the wall finds the exit in any loop-free maze.
- Tests check 125 mazes: always reaches the goal, never walks through a wall, gives up instead of looping forever.

## 9. MuJoCo: the physics check
- MuJoCo is a physics engine. We load a model, give it joint angle targets, and it simulates gravity, contact, friction and servo torque limits.
- Two models: mine (generated from the yaml, simple shapes, default) and M1's CAD model (`--m1-model`). Same joints and names, so the same code runs on both.
- `mujoco_stand.py`: does it stand, and how hard do the servos work? `mujoco_walk.py`: walk and measure speed, drift, tilt and torque.
- Main results: speed matches the maths (100%), no slipping even at very low friction, femur servo peak 54% of stall, the model and the C kinematics agree to 9 decimals.
- `mj.sh` only makes the venv's MuJoCo visible to Python.

## 9b. Added later: smoother swing, turning, backward, climbing, maze with legs
- **Smooth swing** (`gait_path.py`): forward motion is `-0.5 cos(pi t)` (zero speed at the ends) and lift is `sin(pi t)^1.5`. Less jerk means lower servo torque peaks (wave at 0.85 cycles/s: 94% to 71% of stall). A first version with `sin` lift broke the limits, because the foot was high while still far back; tests caught it.
- **Backward**: a negative step length. **Turning**: every foot also moves on an arc around the body centre (`yaw_step`, radians per step). Both are checked on MuJoCo against the gait maths (96% and 97%).
- **Frames**: `hx_body_to_leg` / `hx_leg_to_body` in C. Turning needs them: rotate in the body frame, then go back to the leg frame for the IK.
- **Climbing** (`--step-up`): a box in the way. The gait is blind (open loop); the compliant servos and the raised body let it get over 26 mm; at 30 mm it stalls.
- **Maze with legs** (`maze_walk.py`): the plan is a list of "turn" and "one cell" commands; each becomes gait commands. Without feedback the heading drifted and the error reached 177 mm; with a simple P controller on the IMU yaw it stays at 32 mm. This is the main control lesson: open loop drifts, feedback fixes it.
- **Self-righting** was tried and did not work with a simple push; then the team cancelled it because stronger servos cost too much. Dropping a feature for cost is a normal engineering decision.

## 10. Findings about the design (what an engineer adds beyond code)
See `GEOMETRY_REVIEW.md` and `STATUS.md`. Short version: step height is limited to about 15 mm, crouching to 0.6 H is not possible with this geometry, the legs are short, and torque margin looks fine on paper but real servos may be weaker.

## 10b. The cover and the height H
The project promises are ratios of H (floor to top of the body in the stand pose). Today's robot is naked; the final one has a cover, so H gets bigger. The cover moves with the body, so it adds the same height when standing and when crouched. Example: naked, standing top 76.6 mm and lowest top 61.6 mm (80%). Cover 18.5 mm: 95.1 and 80.1 (84%). The ratio rises toward 100%, so "crouch to 0.6 H" gets harder. Lesson: when a requirement is a ratio, check what the denominator includes. `tools/audit_geometry.py` section 1b shows it.

## 11. How to learn it, in order (about 4 hours)
1. Run the four demos (`DEMO_GUIDE.md`). Watch first.
2. Read `src/kinematics.c` (82 lines) with `test/test_kinematics.cpp` beside it.
3. Read `python/gait_path.py` and `gait.py` (about 90 lines). Draw one tripod cycle on paper.
4. Read `python/wall_follow.py` (`decide`) and then `maze.py`.
5. Break something on purpose: flip a sign in IK, swap a tripod group in a test, change the wave order. Run the tests and read the failure.
6. Read `STATUS.md` open points. Be ready to explain each in one sentence.

## 12. Words
- **IK / FK**: inverse / forward kinematics. **DOF**: degree of freedom (here 18).
- **Stance / swing**: foot on the ground / in the air. **Duty**: fraction of the cycle in stance.
- **Stall torque**: the most a servo can push (0.216 N*m for the MG90S). **Oracle**: a trusted answer file to test against.
- **Coupled limits**: femur and tibia limits that depend on each other.

## 13. Git, in plain words
- A **commit** saves a snapshot of the files in your branch `ali/m4-demo`. A **push** uploads those snapshots to GitHub so others see them. `main` is the shared branch; we do not touch it.
- Everything we made is only in the folder `m4-demo/`.
