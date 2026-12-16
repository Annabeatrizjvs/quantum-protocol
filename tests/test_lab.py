"""Testes numéricos e de interface. Execute: python -m unittest discover -s tests -v"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import matplotlib
matplotlib.use("Agg")
from matplotlib.backend_bases import MouseEvent
import numpy as np
from qprotocol import core as q
from qprotocol import lab


class Physics(unittest.TestCase):
    def test_01_phase(self):
        for a in np.arange(361):
            expected = np.sin(np.deg2rad(a)/2)**2
            self.assertAlmostEqual(q.probabilities(q.one_qubit(a))[1], expected)
            self.assertAlmostEqual(q.probabilities(q.one_qubit(a,False))[1], .5)

    def test_02_rotation(self):
        plus = q.H @ q.ZERO
        left = q.rotate(plus, "Z")
        np.testing.assert_allclose(q.bloch(q.density(left)), [0,1,0], atol=1e-12)
        self.assertAlmostEqual(q.fidelity(q.rotate(left,"X"),q.ZERO),1)
        for axis in "XYZ":
            state = q.ket(55,127)
            state2 = q.rotate(state,axis)
            self.assertAlmostEqual(q.fidelity(state2,q.ket(*q.angles(state2))),1)
            self.assertAlmostEqual(q.fidelity(state,q.rotate(state,axis,360)),1)

    def test_03_pair(self):
        for a in range(181):
            c,p = q.entanglement(q.pair(a))
            self.assertAlmostEqual(c,np.sin(np.deg2rad(a)))
            self.assertAlmostEqual(p,1-c*c/2)
            np.testing.assert_allclose(q.entanglement(q.pair(a,False)), [0,1],atol=1e-12)

    def test_04_bell(self):
        table = {"Φ+": (1,0,1), "Φ−": (0,1,1), "Ψ+": (1,1,0), "Ψ−": (0,0,0)}
        for name in table:
            for basis, same in zip("XYZ", table[name]):
                p = q.bell_probs(name,basis)
                self.assertAlmostEqual(p[0]+p[3],same)
                self.assertAlmostEqual(p[0]+p[1],.5)

    def test_05_teleport(self):
        rng = np.random.default_rng(851)
        for state in [q.ZERO, q.X @ q.ZERO] + [q.ket(*rng.uniform(0,[180,360])) for _ in range(100)]:
            average = np.zeros((2,2),complex)
            for bits in ("00","01","10","11"):
                chance,before,after = q.teleport(state,bits)
                self.assertAlmostEqual(chance,.25)
                self.assertAlmostEqual(q.fidelity(after,state),1.)
                average += chance*q.density(before)
            np.testing.assert_allclose(average, q.I/2,atol=1e-12)

    def test_06_qft(self):
        rng=np.random.default_rng(63)
        for size in [2,4,8,16,32,64,128,256]:
            v = rng.normal(size=size) + 1j*rng.normal(size=size)
            v /= np.linalg.norm(v)
            np.testing.assert_allclose(q.qft(v),np.fft.ifft(v,norm="ortho"),atol=1e-12)
        for k in range(8):
            self.assertAlmostEqual(q.probabilities(q.qft(q.phase_ramp(k)))[k],1.)
        p=q.probabilities(q.qft(q.phase_ramp(3.5)))
        self.assertAlmostEqual(p[3],p[4])

    def test_07_dephasing(self):
        for t in [0,.5,1,5,20]:
            rho=q.dephase(q.ket(90,0),t)
            self.assertAlmostEqual(q.purity(rho),(1+np.exp(-2*t))/2)
            np.testing.assert_allclose(q.bloch(rho),[np.exp(-t),0,0],atol=1e-12)
            self.assertAlmostEqual(q.purity(q.dephase(q.ZERO,t)),1)

    def test_08_errors(self):
        for i in range(4):
            for v in (q.ZERO, q.H@q.ZERO, q.ket(61,130)):
                name,c,_,f=q.repetition(v, [i] if i else [])
                self.assertEqual(c,i)
                self.assertEqual(name,["00","10","11","01"][i])
                self.assertAlmostEqual(f,1)
        self.assertEqual(q.repetition(q.ZERO,[1,2]),("01",3,0.,0.))
        self.assertAlmostEqual(q.repetition(q.H@q.ZERO,phase_error=True)[-1],0)


class Controls(unittest.TestCase):
    def setUp(self):
        self.app = lab.Lab(seed=42)
        self.fig = self.app.fig

    def tearDown(self):
        lab.plt.close(self.fig)

    def click(self, widget, at=.5):
        x,y=widget.ax.transAxes.transform((at,.5))
        for action in ("button_press_event","button_release_event"):
            event=MouseEvent(action,self.fig.canvas,x,y,button=1)
            self.fig.canvas.callbacks.process(action,event)

    def test_menu(self):
        for i in range(1,10):
            self.click(self.app.widgets[i-1])
            self.assertEqual(self.app.page,i)
            self.click(self.app.reveal)
            self.assertTrue(self.app.answer)
            self.click(self.app.reveal)
            self.assertFalse(self.app.answer)
            for w in self.app.widgets[12:]:
                self.click(w,.35)
            self.click(self.app.widgets[9])
            self.assertEqual(self.app.page,i)

    def test_bloch(self):
        for label in ("|+⟩","Z +90°","X +90°"):
            self.click(next(w for w in self.app.widgets if w.label.get_text()==label))
        self.assertEqual(self.app.info[1].get_text(),"100,0%")

    def test_png(self):
        with TemporaryDirectory() as d, patch.object(Path,"cwd",return_value=Path(d)):
            self.click(self.app.export)
            f=next((Path(d)/"resultados").glob("*.png"))
            self.assertGreater(f.stat().st_size,10000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
