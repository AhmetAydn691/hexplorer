"""One foot's path over one gait cycle (phase 0..1).

Stance (foot on the ground, body moves forward over it): the foot slides backward in a straight
line relative to the body. Swing (foot in the air): the foot comes forward on a half ellipse.
"""
import math

import hexlib


def foot_target(leg_name, phase, step_length, step_height, duty=0.5, femur_height=None):
    """Foot position in the leg frame at gait phase [0,1). duty = fraction of the cycle on the ground.

    Returns (x, y, z, is_swing).
    """
    x0, y0, z0 = hexlib.nominal_foot(leg_name, femur_height)
    dx, dy = hexlib.forward_dir_in_leg_frame(leg_name)  # forward, in the leg frame
    phase = phase % 1.0
    if phase < duty:  # stance: front -> back
        t = phase / duty
        s = step_length * (0.5 - t)  # +half step ... -half step along forward
        lift = 0.0
        swing = False
    else:  # swing: back -> front, over a half ellipse
        t = (phase - duty) / (1.0 - duty)
        s = step_length * (t - 0.5)
        lift = step_height * math.sin(math.pi * t)
        swing = True
    return x0 + dx * s, y0 + dy * s, z0 + lift, swing
