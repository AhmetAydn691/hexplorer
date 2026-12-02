# Status (updated 2026-12-02, ready to push)

## Geometry v1 update (new)
M1 published geometry.yaml **v1** (measured MG90S, the design being printed) on main. I copied it unchanged into
`geometry.yaml`, and copied M1's `ik_test_vectors.csv` into `data/` (it is now the official test oracle).
Changes that matter for M4: femur axis 31.6 mm below the body origin (was 23.1), foot lateral offset 14.5 mm (was 13.5),
body 47.7 mm tall, coupled-limit rows femur +45 and +60 changed, mass 0.812 kg. Nothing was hard-coded, so the code
followed automatically; only 3 test constants were old. Result: all 762 oracle rows pass, 16 C tests and 35 Python
tests pass, plots and GIFs regenerated. Walking: tripod 101% of predicted speed, no limit violations, femur torque
peak 54% of stall. Standing height is now H = 76.6 mm (plate top). Step height must stay <= 16 mm at the standing
height (5 deg margin); default 15 mm still fits. The M1 review (GEOMETRY_REVIEW.md) is now rewritten for v1; its main
points still hold on v1 (crouch to 0.6 H = 46 mm needs a 14 mm femur axis, yaml minimum is 30 mm).

## Demo progress
| # | Demo | State |
|---|---|---|
| 1 | Leg IK/FK with tests | Done. 16 C tests pass, including all 762 M1 oracle rows. |
| 2 | Foot step-cycle plot | Done. Run `python3 python/step_cycle_plot.py`. |
| 3 | Gait animation, 5 live parameters | Done. Run `python3 python/gait_animation.py`. |
| 4 | Maze wall-following | Done. Run `python3 python/maze_demo.py`. |
| + | MuJoCo physics (bonus) | Steps 1-3 done: model from the yaml, stands, walks (tripod and wave). |

## Done
- MuJoCo step 3: `python/mujoco_walk.py`. The demo-3 gait drives the physics model at 50 Hz. Tripod 0.5 cycles/s: 40.2 mm/s (0.20 L/s), the gait maths predicts 40.0; wave 0.7 cycles/s: 35 mm/s (0.17 L/s). No drift, tilt < 1 deg, femur peak 53-61% of stall. 3 new tests (35 Python tests in total).
- geometry.yaml review: `tools/audit_geometry.py` and `GEOMETRY_REVIEW.md` (for M1). Main finding: crouch <= 0.6 H and the 0.8 H gap cannot be met with these numbers (lowest pose = 78% of H, sensors 93 mm high); legs are short; climbing 0.3 H only with a raised body.
- MuJoCo step 2: `python/mujoco_stand.py`. The robot stands: six legs hold 44.5 mm (target 45), tilt 0.05 deg, worst servo 13% of stall. Three legs (tripod stance): worst femur servo 34% of stall at 22.5 mm reach, 46% at 30 mm, 62% at 40 mm; no servo reaches the cap. 4 new tests (32 Python tests in total): stands on 6 and 3 legs, floor force equals weight within 2%, femur torque matches weight/6 x reach within 15%.
- MuJoCo step 1: `tools/gen_mujoco.py` builds the model from geometry.yaml (18 joints, 18 servos with the yaml's kp, damping, armature and 0.216 N*m cap, total mass 0.80778 kg = yaml). 6 new tests (28 Python tests in total): for 1,200 random poses on all 6 legs the MuJoCo foot position equals the C forward kinematics to 9 decimals; zero pose, mass, joint ranges, torque cap, and "robot collides only with the floor". Rendered the standing pose to check it looks right.
- Demo 4: random loop-free mazes, simulated front/left/right distance sensors, left-wall-following behavior, animation with buttons. 13 new tests (22 Python tests in total, all pass): mazes are trees and fully connected, sensor readings correct, decisions correct, goal reached in 125 mazes, never walks through a wall, gives up instead of looping forever.
- Demo 3: tripod and wave gaits on all 6 legs, animation with 5 controls, gait diagram, limit warning. 9 Python tests pass (tripod groups swing together; wave has one leg up at a time, rear to front; no foot slip in stance; all poses in limits at defaults).
- Bug found by a test and fixed: the wave gait first ran front to rear (phase offset sign).
- Demo 2: Python calls the real C code, draws the foot path and the joint angles. Checked: 0 unreachable points and 0 limit violations at 15 mm step height (leg ML and others).
- Shared library target added to CMake so Python can use the C code.
- Generator: geometry.yaml -> C header (no hard-coded numbers).
- FK, IK and limit check in C17.
- Tests: your hand checks (11.6/-25.4 and 40.9/-46.0), zero pose, signs, all 6 legs, about 19,000 round trips, unreachable points, limit table.

## Not done
- All four demos exist. Turning/backward walking of the 6-leg gait is not implemented (not needed for the demos).
- The maze robot is not connected to the leg gait: it moves one cell per step, it does not run the leg motion. Connecting them is possible later (cell size / body speed gives the walking time already shown).
- MuJoCo: no turning, climbing or self-righting tested; the swing path has sharp starts/stops (wave gait peaks near the torque cap at 0.85-1.0 cycles/s).
- The live MuJoCo window works for Ali (hexplorer looks right with `--m1-model`). The matplotlib sliders were only checked from saved pictures/GIFs by me.
- Body-to-leg frame conversion (needed for gaits) is not written.

## Open points
- **geometry.yaml (v0 numbers; v1 note above) vs the project promises** (details in GEOMETRY_REVIEW.md): crouch <= 0.6 H and the 0.8 H gap not reachable; step height 20-30 mm only with a raised body; legs 36 + 53.8 mm are short (old draft 80 + 120); all 18 servos are MG90S (0.216 N*m) while the docs wanted stronger ones on load-bearing joints. These are M1 decisions; the review note has 4 questions for them.
- **Torque margin vs the yaml warning.** The yaml says the femur servo nears its limit beyond 25-30 mm reach at 0.8 kg. In MuJoCo with the datasheet torque (0.216 N*m) it is only 46% at 30 mm in a static 3-leg stance. The warning would hold if the real servos give about half the datasheet torque (the yaml itself says real units are often lower, to be measured) or if walking adds dynamic load. So the demo shows margin on paper, not proof. The torque test needs the single-leg stand (M1/M2) to settle it.
- MuJoCo: two models. Mine (generated from the yaml, simple shapes, default) and M1's official CAD-mesh model (`--m1-model`). The walk gives the same numbers on both, which cross-checks my physics assumptions (inertia about the COM, servo kp/damping).
- MuJoCo venv has no PyYAML. `mj.sh` is the workaround (system python + venv packages). Cleaner alternative: `pip install pyyaml` in the venv.
- At zero pose (femur horizontal, tibia straight down) the feet are 53.8 mm below the femur axis, so the nominal 45 mm standing height needs bent legs (IK gives femur 11.6, tibia -25.4 deg).
- Wall following in the demo takes about 10 minutes of simulated walking at 40 mm/s for an 8x6 maze (66 moves, 23 m). That is the tripod default speed, so it is slow by design; a faster setting is possible.
- The maze goal is the cell farthest from the start by path length, which is often physically close to the start (that is why the run looks long).
- **Crouching does not work yet.** At body height below 45 mm the legs leave their limits (35 mm: 190 of 600 tripod poses bad; 30 mm: even 5 mm step height fails with 40 mm steps). Shorter steps may fit; not studied. The yaml says crouch range is 30-55 mm, so M1 or you should know the crouch gait needs smaller steps.
- Step length above about 50 mm breaks limits (60 mm: 56 bad poses). The config allows 80 mm.
- Wave gait at default settings reaches 0.12 body lengths/s, below the 0.15 pass criterion; tripod reaches 0.20. Raising speed to 0.7 cycles/s gives 0.165 for wave.
- **Step height:** config/gait_params.yaml says default 30 mm, but from the standing pose the leg reaches its limits at about 20 mm (femur hits 60 deg). Safe value found: 15 mm. Options: lower the config default, raise the body, or ask M1 whether the table can be extended. Needs a decision before demo 3, because step height is one of the 5 live parameters.
- The foot jumps from ground to lifting at the stance/swing change (no smoothing), so the joint curves have a corner at phase 0.5. Fine for now.
- The corner legs (FL etc.) move partly in and out along the leg, so they use more reach than the middle legs. Check at demo 3.
- IK cannot solve feet behind the hip axis (see README).
- gait/README says C++17, CLAUDE.md says C17. Ask the team later.
- data/ik_test_vectors.csv now exists (M1 v1) and is the oracle: 762 of 762 rows pass.

## Git
Nothing committed yet. New files: CMakeLists.txt, README.md, STATUS.md, include/, src/, test/, tools/, python/.
Waiting for your OK before any commit.

## To do next
- [ ] Send GEOMETRY_REVIEW.md to M1 (crouch 0.6 H, 0.8 H gap, step height, short legs, servo torque).
- [ ] Decide the step-height default: config says 30 mm, the legs only allow about 16 mm at the standing height.
- [ ] Make `--m1-model` the default once the team agrees.
- [ ] Smooth the swing path (sharp starts and stops) and re-test the wave gait torque peaks.
- [ ] Turning, backward walking, climbing, self-righting in MuJoCo.
- [ ] Connect the maze behavior to the leg gait.
- [ ] Teammates: C17 (CLAUDE.md) or C++17 (gait README)?
- [ ] Use a different geometry later: replace `geometry.yaml` with M1's new file, `cmake --build build && ctest`: everything follows.
