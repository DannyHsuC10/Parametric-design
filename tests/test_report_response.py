import math
import unittest

from vehicle_initial_sizing import solve
from vehicle_initial_sizing_report import _response_metrics, render_markdown_report


class ReportResponseTests(unittest.TestCase):
    def test_response_at_known_angular_frequency(self):
        # omega_n = 10 rad/s, zeta = 0.6, omega_d = 8 rad/s
        actual = _response_metrics(5 / math.pi, 0.6)
        rise = (math.pi - math.atan(4 / 3)) / 8
        expected = (10, 8, 1 / 6, math.pi / 8, 4 / 6, rise, 6, 100 * math.exp(-0.75 * math.pi))
        for value, reference in zip(actual, expected, strict=True):
            self.assertAlmostEqual(value, reference)

    def test_sign_check_is_retained_only_in_data(self):
        snapshot = solve()
        for language, header, excluded in (("zh", "響應指標", "方向驗證"), ("en", "Response metric", "sign check")):
            report = render_markdown_report(snapshot, language)
            self.assertNotIn(excluded, report)
            self.assertIn(r"\Delta\gamma_{\mathrm{raw}}", report)
            self.assertEqual(report.count(f"| {header} | Ks | Kw | Kr |"), 8)
        self.assertEqual(len(snapshot["steering_checks"]), 2)

    def test_damping_limits(self):
        for zeta in (0, 1, 1.2):
            report = render_markdown_report(solve(zeta=zeta, use_tender=False), "en")
            if zeta == 0:
                self.assertAlmostEqual(_response_metrics(1, 0)[5], 0.25)
                self.assertIn("| Time constant τ (s) | ∞ | ∞ | ∞ |", report)
            else:
                self.assertIn("| Rise time Tr (s) | ∞ | ∞ | ∞ |", report)
                self.assertIn("| Peak time Tp (s) | —", report)
                self.assertIn("| Overshoot OS (%) | 0 | 0 | 0 |", report)
