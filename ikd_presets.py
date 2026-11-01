"""Permalink (Begrenzen), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio)."""

import random
from collections.abc import Callable
from dataclasses import dataclass

import streamlit as st

import ikd_constants as C
import ikd_model as M
import ikd_network as NW


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: Callable
    default: object
    lo: float | None = None
    hi: float | None = None
    choices: tuple | None = None      # bei Auswahlreglern: die erlaubten Werte


B = C.BASE
SETTING_SPECS = {
    "part_select": SettingSpec("ansicht", str, B["part"], choices=C.PARTS),
    "q_slider": SettingSpec("q", float, B["q"], C.Q_MIN, C.Q_MAX),
    "n_slider": SettingSpec("n", int, B["n"], C.N_MIN, C.N_MAX),
    "c_slider": SettingSpec("c", float, B["c"], C.C_MIN, C.C_MAX),
    "ph_slider": SettingSpec("ph", float, B["pH"], C.PH_MIN, C.PH_MAX),
    "tie_select": SettingSpec("gleichstand", str, B["tie"], choices=M.TIES),
    "price_select": SettingSpec("preis", str, B["price"], choices=C.PRICES),
    "qp_slider": SettingSpec("qp", float, B["qp"], C.QP_MIN, C.QP_MAX),
    "hint_slider": SettingSpec("hinweis", int, B["hint"], C.HINT_MIN, C.HINT_MAX),
    "obs_select": SettingSpec("beobachtung", str, B["obs"], choices=NW.OBSERVATIONS),
    "kobs_slider": SettingSpec("kobs", int, B["k_obs"], C.K_OBS_MIN, C.K_OBS_MAX),
    "nnet_slider": SettingSpec("nnetz", int, B["n_net"], C.N_NET_MIN, C.N_NET_MAX),
    "nstruct_slider": SettingSpec("strukturen", int, B["n_struct"], C.STRUCT_MIN, C.STRUCT_MAX),
    "share_slider": SettingSpec("anteil", float, B["share"], C.SHARE_MIN, C.SHARE_MAX),
    "qg_slider": SettingSpec("qg", float, B["qg"], C.QG_MIN, C.QG_MAX),
    "kappa_slider": SettingSpec("kappa", float, B["kappa"], C.KAPPA_MIN, C.KAPPA_MAX),
    "runs_slider": SettingSpec("laeufe", int, B["runs"], C.RUNS_MIN, C.RUNS_MAX),
    "seed_input": SettingSpec("seed", int, B["seed"], 0, C.SEED_MAX),
}
PRESET_KEYS = {"part": "part_select", "q": "q_slider", "n": "n_slider", "c": "c_slider", "pH": "ph_slider", "tie": "tie_select", "price": "price_select", "qp": "qp_slider",
               "hint": "hint_slider", "obs": "obs_select", "k_obs": "kobs_slider", "n_net": "nnet_slider", "n_struct": "nstruct_slider", "share": "share_slider", "qg": "qg_slider",
               "kappa": "kappa_slider", "runs": "runs_slider", "seed": "seed_input"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt bzw. auf erlaubte Werte geprüft."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
            if spec.choices is not None:
                if value not in spec.choices:
                    continue
            else:
                if value != value:      # NaN
                    continue
                if spec.lo is not None:
                    value = max(spec.lo, value)
                if spec.hi is not None:
                    value = min(spec.hi, value)
            st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    for key, state_key in PRESET_KEYS.items():
        if key in C.PRESETS[name]:
            st.session_state[state_key] = C.PRESETS[name][key]


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None.

    Zustandslos: verglichen wird jeder Regler aus SETTING_SPECS (ein Preset ohne Eintrag für einen Regler meint dessen
    Standardwert) mit dem Session State. Ein später ergänzter Regler braucht nur seinen Eintrag in SETTING_SPECS,
    dann hebt auch seine Änderung die Markierung auf (tests/test_layout.py prüft das für jeden Regler)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed_input"] = random.randint(0, C.SEED_MAX)
