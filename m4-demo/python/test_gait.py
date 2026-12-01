"""Tests for the gaits. Run:  python3 -m unittest discover -s python -v   (needs build/ first)"""
import math
import unittest

import gait
import hexlib

PH = [i / 200 for i in range(200)]


class TestGaits(unittest.TestCase):
    def swinging(self, g, ph):
        return {s.name for s in gait.leg_states(ph, g, 0.04, 0.015) if s.swing}

    def test_tripod_groups_swing_together_and_alternate(self):
        groups = hexlib.GEOMETRY["tripod_groups"]
        A, B = set(groups["A"]), set(groups["B"])
        for ph in PH:
            sw = self.swinging("tripod", ph)
            self.assertIn(sw, (A, B), "phase %.3f: %s" % (ph, sw))
        self.assertEqual(self.swinging("tripod", 0.75), A)  # swing is the second half of a leg's cycle
        self.assertEqual(self.swinging("tripod", 0.25), B)

    def test_wave_one_leg_at_a_time(self):
        seen = set()
        for ph in PH:
            sw = self.swinging("wave", ph)
            self.assertLessEqual(len(sw), 1, "phase %.3f: %s" % (ph, sw))
            seen |= sw
        self.assertEqual(seen, set(hexlib.LEG_ORDER))  # every leg swings sometime

    def test_wave_swing_order_rear_to_front(self):
        order = []
        for ph in PH:
            sw = self.swinging("wave", ph)
            for n in sw:
                if n not in order:
                    order.append(n)
        # the order must be a rotation of WAVE_ORDER
        k = gait.WAVE_ORDER.index(order[0])
        self.assertEqual(order, gait.WAVE_ORDER[k:] + gait.WAVE_ORDER[:k])

    def test_all_poses_inside_limits_at_default_settings(self):
        for g in gait.GAIT_NAMES:
            for ph in PH:
                for s in gait.leg_states(ph, g, 0.04, 0.015):
                    self.assertEqual(s.status, 0, "%s %s phase %.3f status %d" % (g, s.name, ph, s.status))

    def test_stance_feet_do_not_slip(self):
        # In stance the foot must move backward at exactly the body speed (so it stays fixed on the ground).
        freq, L = 0.5, 0.04
        for g in gait.GAIT_NAMES:
            v = gait.body_speed(g, L, freq)
            d = 1e-4
            for ph in PH[::7]:
                a = gait.leg_states(ph, g, L, 0.015)
                b = gait.leg_states(ph + d, g, L, 0.015)
                for sa, sb in zip(a, b):
                    if sa.swing or sb.swing:
                        continue
                    dx = (sb.foot_body[0] - sa.foot_body[0]) / (d / freq)
                    dy = (sb.foot_body[1] - sa.foot_body[1]) / (d / freq)
                    self.assertAlmostEqual(dx, -v, places=6, msg="%s %s" % (g, sa.name))
                    self.assertAlmostEqual(dy, 0.0, places=6, msg="%s %s" % (g, sa.name))

    def test_swing_feet_lift_by_step_height(self):
        top = max(max(s.foot_leg[2] for s in gait.leg_states(ph, "tripod", 0.04, 0.012)) for ph in PH)
        _, _, z0 = hexlib.nominal_foot("FL")
        self.assertAlmostEqual(top - z0, 0.012, places=4)

    def test_body_height_changes_foot_height(self):
        lo = gait.leg_states(0.25, "tripod", 0.04, 0.01, femur_height=0.035)[0].foot_leg[2]
        hi = gait.leg_states(0.25, "tripod", 0.04, 0.01, femur_height=0.050)[0].foot_leg[2]
        self.assertAlmostEqual(lo - hi, 0.015, places=9)

    def test_body_speed(self):
        self.assertAlmostEqual(gait.body_speed("tripod", 0.04, 0.5), 0.04)
        self.assertAlmostEqual(gait.body_speed("wave", 0.04, 0.5), 0.04 * 0.5 * 6 / 5)

    def test_unknown_gait(self):
        with self.assertRaises(ValueError):
            gait.gait_timing("gallop")


if __name__ == "__main__":
    unittest.main()
