"""Invariants, limiting cases, reproducibility and audit checks."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from qprotocol import acoustics, chsh, study


class CHSH(unittest.TestCase):
    def test_local_bound(self):
        strategies = list(chsh.local_strategies())
        self.assertEqual(len(set(strategies)), 16)
        self.assertEqual({s[-1] for s in strategies}, {-2, 2})

    def test_projectors(self):
        for model in chsh.MODELS:
            for visibility in [0., .45, 1/np.sqrt(2), 1.]:
                for angle in [0, 15, 45, 72, 90]:
                    p = chsh.joint_probabilities(model, visibility, angle)
                    self.assertGreaterEqual(p.min(), 0)
                    np.testing.assert_allclose(p.sum(axis=1), 1)
                    # Both local marginals stay unbiased, independently of settings.
                    np.testing.assert_allclose(p[:,0] + p[:,1], .5)
                    np.testing.assert_allclose(p[:,0] + p[:,2], .5)
                    s = p @ chsh.PRODUCTS @ chsh.SIGNS
                    self.assertAlmostEqual(s, chsh.analytic(model, visibility, angle))

    def test_boundary(self):
        p = chsh.joint_probabilities("bell", 1/np.sqrt(2), 45)
        self.assertAlmostEqual(p @ chsh.PRODUCTS @ chsh.SIGNS, 2)
        self.assertAlmostEqual(chsh.analytic("bell", 1, 45), 2*np.sqrt(2))
        self.assertAlmostEqual(chsh.analytic("mixture", 1, 45), np.sqrt(2))

    def test_identical_z(self):
        for v in [1, .8, 0]:
            a = chsh.joint_probabilities("bell", v, 0)
            b = chsh.joint_probabilities("mixture", v, 0)
            np.testing.assert_allclose(a[0], b[0], atol=1e-14)

    def test_draws(self):
        r = chsh.simulate("bell", 1, 45, 256, 500, np.random.default_rng(7))
        self.assertEqual(r.counts.shape, (500,4,4))
        np.testing.assert_equal(r.counts.sum(axis=2), 256)
        self.assertLessEqual(abs(r.estimates).max(), 4)
        self.assertLess(abs(r.estimates.mean()-r.s), .03)
        self.assertAlmostEqual(chsh.radius(64), 2 * chsh.radius(256))

    def test_repeatable(self):
        first = study.run_study(repeats=4,seed=17)
        second = study.run_study(repeats=4,seed=17)
        self.assertEqual(first,second)
        self.assertEqual(len(first[0]),24)
        self.assertEqual(len(first[1]),96)

    def test_exports(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            study.export(out, repeats=15)
            info = json.loads((out/"run.json").read_text())
            self.assertEqual(info["conditions"],24)
            self.assertEqual(info["total_pairs"],4*8*sum(study.SIZES)*15)
            with (out/"first_trials.csv").open() as f:
                rows = list(csv.DictReader(f))
            for i in range(0,len(rows),4):
                calc = 0.
                for j,row in enumerate(rows[i:i+4]):
                    values = [int(row[n]) for n in ("pp","pm","mp","mm")]
                    self.assertEqual(sum(values),int(row["shots_per_setting"]))
                    calc += chsh.SIGNS[j] * np.dot(values,chsh.PRODUCTS) / sum(values)
                self.assertAlmostEqual(calc,float(rows[i]["S_hat"]))
            self.assertTrue((out/"chsh-study.png").read_bytes().startswith(b"\x89PNG"))

    def test_invalid_controls(self):
        with self.assertRaises(ValueError):
            chsh.prepare("mixture",1.1)
        with self.assertRaises(ValueError):
            chsh.radius(0)
        with self.assertRaises(ValueError):
            study.run_study(repeats=1)

    def test_photo_values(self):
        for delay,angle,ratio,db in [(.67,60.3,1.005,.04),(.85,76.5,1.238,1.86)]:
            got = acoustics.interference(250,delay)
            self.assertAlmostEqual(got[0],angle)
            self.assertEqual(round(got[1],3),ratio)
            self.assertEqual(round(got[2],2),db)
        self.assertAlmostEqual(acoustics.interference(1000,2)[1],0)
        self.assertAlmostEqual(acoustics.interference(250,2)[1],2)


if __name__ == "__main__":
    unittest.main()
