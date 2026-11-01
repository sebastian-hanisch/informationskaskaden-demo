"""End-to-end Rauchtests via Streamlits AppTest: Standard, jeder Knopf einzeln (auch die ▶️-Knöpfe der Reiter), jedes Preset, jeder Regler an beiden Rändern in beiden Ansichten, jede Auswahl, die Kombination aller Minima und aller Maxima,
Entartungen (n = 1, Hinweis hinter dem letzten Betrieb), Permalink, PDF."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import ikd_constants as C
import ikd_model as M
import ikd_network as NW

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
SLIDERS = ("q_slider", "n_slider", "c_slider", "ph_slider", "qp_slider", "hint_slider", "kobs_slider", "nnet_slider", "nstruct_slider", "share_slider", "qg_slider", "kappa_slider", "runs_slider")
SELECTS = {"tie_select": M.TIES, "price_select": C.PRICES, "obs_select": NW.OBSERVATIONS}


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _net_app() -> AppTest:
    at = _fresh_app()
    at.session_state["part_select"] = C.PART_NET
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_app_loads_without_exception():
    at = _fresh_app()
    assert at.title[0].value and len(at.tabs) == 8


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert labels, "keine Buttons gefunden"
    for index, label in enumerate(labels):
        at = _fresh_app()
        at.button[index].click().run()
        assert not at.exception, (label, [str(e) for e in at.exception])


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_every_preset_then_every_experiment_button_does_not_raise(name):
    at = _fresh_app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    for key in ("e6_button", "e7_button", "pdf_button"):
        at.button(key=key).click().run()
        assert not at.exception, (name, key, [str(e) for e in at.exception])
    assert at.session_state["pdf_bytes"][:4] == b"%PDF"


def _edge(part_net: bool):
    at = _net_app() if part_net else _fresh_app()
    return at


@pytest.mark.parametrize("net", [False, True])
@pytest.mark.parametrize("edge", ["min", "max"])
def test_every_slider_at_its_edge_does_not_raise(net, edge):
    for key in SLIDERS:
        at = _edge(net)
        slider = at.slider(key=key)
        value = slider.min if edge == "min" else slider.max
        if isinstance(slider.value, int):
            value = int(value)
        at.session_state[key] = value
        at.run()
        assert not at.exception, (net, key, edge, [str(e) for e in at.exception])


@pytest.mark.parametrize("net", [False, True])
def test_every_choice_does_not_raise(net):
    for key, options in SELECTS.items():
        for option in options:
            at = _edge(net)
            at.session_state[key] = option
            at.run()
            assert not at.exception, (net, key, option, [str(e) for e in at.exception])


@pytest.mark.parametrize("net", [False, True])
@pytest.mark.parametrize("edge", ["min", "max"])
def test_all_minima_and_all_maxima_together(net, edge):
    at = _edge(net)
    for key in SLIDERS:
        slider = at.slider(key=key)
        value = slider.min if edge == "min" else slider.max
        at.session_state[key] = int(value) if isinstance(slider.value, int) else value
    at.run()
    assert not at.exception, [str(e) for e in at.exception]


def test_net_view_with_good_agents_and_random_structures_and_coin():
    at = _net_app()
    at.session_state["share_slider"] = 0.3
    at.session_state["obs_select"] = NW.OBS_BA
    at.session_state["tie_select"] = M.TIE_COIN
    at.session_state["nnet_slider"] = 16
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    texts = " ".join(i.value for i in at.info)
    assert "Münze" in texts and "10 statt 16" in texts and "höchstens 3" in texts


def test_degenerate_cases():
    at = _fresh_app()
    at.session_state["n_slider"] = 1
    at.session_state["qp_slider"] = 0.9
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    at = _fresh_app()
    at.session_state["n_slider"] = 10
    at.session_state["qp_slider"] = 0.9
    at.session_state["hint_slider"] = 50                    # hinter dem letzten Betrieb: der Hinweis hat keine Wirkung
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    at = _fresh_app()
    at.session_state["c_slider"] = 0.9
    at.session_state["q_slider"] = 0.55
    at.session_state["ph_slider"] = 0.1
    at.run()
    assert not at.exception, [str(e) for e in at.exception]


def test_permalink_loads_and_clamps_values():
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.query_params["q"] = "0.8"
    at.query_params["n"] = "9999"
    at.query_params["gleichstand"] = "ablehnen"
    at.query_params["beobachtung"] = "gibt es nicht"
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    assert at.session_state["q_slider"] == 0.8 and at.session_state["n_slider"] == C.N_MAX
    assert at.session_state["tie_select"] == M.TIE_REJECT and at.session_state["obs_select"] == NW.OBS_ALL


def test_new_seed_button_changes_the_world():
    at = _fresh_app()
    before = at.session_state["seed_input"]
    at.sidebar.button[-1].click().run()
    assert at.session_state["seed_input"] != before          # Ziehung aus 1 000 000 Werten: gleicher Wert wäre ein Zufall von 1 zu 1 000 000 (Seed 35 ist fest)


def _widget(at, key):
    return at.sidebar.selectbox(key=key) if key.endswith("select") else at.sidebar.slider(key=key)


def test_sidebar_controls_are_disabled_when_they_cannot_act():
    chain = _fresh_app()
    for key in ("obs_select", "nnet_slider", "share_slider", "kappa_slider", "kobs_slider", "nstruct_slider", "qg_slider"):
        assert _widget(chain, key).disabled, key
    net = _net_app()
    for key in ("n_slider", "price_select", "qp_slider", "hint_slider"):
        assert _widget(net, key).disabled, key
    for key in ("obs_select", "nnet_slider", "share_slider", "kappa_slider"):
        assert not _widget(net, key).disabled, key
