# 0001 — Repository layout

**Date:** 2026-11-30 · **Status:** accepted

**Decision.** One repository with one folder per deliverable, following Design Manual chapter 11.
`interfaces/` is the shared contract and is agreed before module code depends on it.

**Why.** Each module can be developed and tested alone against stand-ins (manual 12.2) while the
interfaces stay in one reviewed place. Generated files (URDF, MuJoCo model, firmware tables) are
never committed by hand; they come from the YAML files in `interfaces/`.

**Initial state.** `protocol.h` is draft v0, `geometry.yaml` holds estimates, and
`calibration.yaml` is a placeholder until the zero-pose jig is used.
