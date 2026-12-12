import control as ct
import numpy as np
import pytest

from control_labs.pid import PID_PRESETS, pid_characteristic_roots, pid_scene, pid_system
from control_labs.teaching import stability_label


def parameters(kind):
    kp, ki, kd = PID_PRESETS[kind]
    return dict(kind=kind, mass=1., damping=10., stiffness=20., kp=kp, ki=ki,
                kd=kd, horizon=5., comparison=True)


@pytest.mark.parametrize("kind,num,den,final", [
    ("P", [300], [1, 10, 320], 300/320),
    ("PD", [10, 300], [1, 20, 320], 300/320),
    ("PI", [30, 70], [1, 10, 50, 70], 1.),
    ("PID", [50, 350, 300], [1, 60, 370, 300], 1.),
    ("Open loop", [1], [1, 10, 20], .05),
])
def test_mass_spring_damper_lecture_values(kind, num, den, final):
    system = pid_system(parameters(kind))
    np.testing.assert_allclose(system.num[0][0], num)
    np.testing.assert_allclose(system.den[0][0], den)
    assert ct.dcgain(system) == pytest.approx(final)
    assert stability_label(ct.poles(system)) == "Asymptotically stable"


def test_integral_gain_can_destabilise_loop():
    params = parameters("PI")
    params.update(kp=0., ki=600.)
    # m*s^3+b*s^2+(k+Kp)*s+Ki: b*(k+Kp) < m*Ki.
    assert stability_label(ct.poles(pid_system(params))) == "Unstable"
    figures = pid_scene(params)
    assert len(figures) == 2
    assert np.isfinite(figures[0].data[0].y).all()


def test_zero_integral_gain_does_not_invent_an_internal_integrator():
    params = parameters("PID")
    params["ki"] = 0.
    assert len(ct.poles(pid_system(params))) == 2


def test_zero_controller_keeps_undamped_internal_plant_modes():
    params = parameters("P")
    params.update(kp=0., damping=0.)
    assert ct.dcgain(pid_system(params)) == 0
    roots = pid_characteristic_roots(params)
    np.testing.assert_allclose(np.sort_complex(roots), np.sort_complex([1j*np.sqrt(20), -1j*np.sqrt(20)]))
    assert stability_label(roots) == "On stability boundary"
    assert len(pid_scene(params)[1].data[0].x) == 2


def test_pid_scene_updates_parameter_labels_and_response():
    start = parameters("PID")
    end = dict(start, kp=100.)
    first, last = pid_scene(start)[0], pid_scene(end)[0]
    assert "Kp=350" in first.layout.title.text
    assert "Kp=100" in last.layout.title.text
    assert not np.allclose(first.data[0].y, last.data[0].y)
