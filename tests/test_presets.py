"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, jedes Preset hat den Wert seines Namens."""

import ikd_constants as C
import ikd_model as M
import ikd_network as NW
import ikd_presets as P
import ikd_scenario as S


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_slider_bounds_and_choices():
    for name, preset in C.PRESETS.items():
        for key, state_key in P.PRESET_KEYS.items():
            spec = P.SETTING_SPECS[state_key]
            if spec.choices is not None:
                assert preset[key] in spec.choices, (name, key)
            else:
                assert spec.lo <= preset[key] <= spec.hi, (name, key)


def test_default_preset_equals_the_default_settings():
    assert S.Settings(**C.PRESETS[next(iter(C.PRESETS))]) == S.Settings()


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_url_parameters_are_unique():
    params = [spec.url_param for spec in P.SETTING_SPECS.values()]
    assert len(set(params)) == len(params)


def test_the_named_presets_have_the_values_of_their_names():
    p = {name: S.settings_of_preset(name) for name in C.PRESETS}
    assert p["Zwei Gleiche entscheiden"].n == 6 and p["Zwei Gleiche entscheiden"].part == C.PART_CHAIN
    assert p["Teures Format"].c == 0.6 > 0.5
    hint = p["Hinweis von außen"]
    assert hint.qp > 0.5 and S.hint_of(hint) is not None and hint.hint <= hint.n
    assert S.price_follows(p["Preis folgt der Meinung"]) and not S.price_follows(p["Standard (q = 0,7, 40 Betriebe)"])
    near = p["Nur Nachbarn sehen"]
    assert S.is_net(near) and near.obs == NW.OBS_RING and near.n_net == 16
    good = p["Gute Berater"]
    assert S.is_net(good) and good.share > 0 and S.net_n(good) <= C.TYPES_MAX_N
    conf = p["Konformität"]
    assert S.is_net(conf) and conf.kappa > 0 and conf.c == 0.5


def test_net_limits_and_helpers():
    s = S.Settings(part=C.PART_NET, n_net=16, share=0.2, tie=M.TIE_COIN, obs=NW.OBS_RING, n_struct=8)
    assert S.net_n(s) == C.TYPES_MAX_N and S.net_tie(s) == M.TIE_OWN and S.n_structures(s) == 3
    s2 = S.with_(s, share=0.0, obs=NW.OBS_ALL)
    assert S.net_n(s2) == 16 and S.n_structures(s2) == 1 and S.net_tie(S.with_(s2, tie=M.TIE_REJECT)) == M.TIE_REJECT


def test_hint_helper_ignores_hints_without_effect():
    assert S.hint_of(S.Settings(qp=0.5)) is None
    assert S.hint_of(S.Settings(qp=0.9, hint=41, n=40)) is None
    assert S.hint_of(S.Settings(qp=0.9, hint=40, n=40)) == (40, M.dec(0.9))
    assert S.hint_float(S.Settings(qp=0.9, hint=5)) == (5, 0.9)
