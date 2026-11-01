"""Szenario: die Einstellungen der App und die daraus abgeleiteten Größen. Der Zufall kommt aus SplitMix64 (ikd_rng)."""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction

import ikd_constants as C
import ikd_model as M
import ikd_network as NW


@dataclass(frozen=True, kw_only=True)
class Settings:
    """Alle Regler der Seitenleiste. Nur mit Schlüsselwörtern anlegen: ein eingefügtes Feld darf nie still Werte verschieben (Lehre aus früheren Demos)."""
    part: str = C.PART_CHAIN
    q: float = C.DEFAULT_Q                 # Güte des privaten Signals
    n: int = C.DEFAULT_N                   # Betriebe in der Kette
    c: float = C.DEFAULT_C                 # Umstellungsaufwand
    pH: float = C.DEFAULT_PH               # Vorwissen
    tie: str = M.TIE_OWN
    price: str = C.PRICE_FIXED
    qp: float = C.DEFAULT_QP               # Güte des öffentlichen Hinweises (0,50 = keiner)
    hint: int = C.DEFAULT_HINT             # der Hinweis kommt vor diesem Betrieb
    obs: str = NW.OBS_ALL
    k_obs: int = C.DEFAULT_K_OBS
    n_net: int = C.DEFAULT_N_NET
    n_struct: int = C.DEFAULT_STRUCT
    share: float = C.DEFAULT_SHARE         # Anteil guter Betriebe
    qg: float = C.DEFAULT_QG               # Güte der guten Betriebe
    kappa: float = C.DEFAULT_KAPPA
    runs: int = C.DEFAULT_RUNS
    seed: int = C.DEFAULT_SEED


def settings_of_preset(name: str) -> Settings:
    return Settings(**C.PRESETS[name])


def with_(s: Settings, **changes) -> Settings:
    """Kopie mit geänderten Feldern (nur Schlüsselwörter)."""
    return replace(s, **changes)


def price_follows(s: Settings) -> bool:
    return s.price == C.PRICE_FOLLOWS


def hint_of(s: Settings) -> tuple[int, Fraction] | None:
    """(Position, Güte) des Hinweises, oder None: ohne Wirkung ist er bei Güte 0,50 und bei einer Position hinter dem letzten Betrieb."""
    if s.qp <= 0.5 or s.hint > s.n:
        return None
    return s.hint, M.dec(s.qp)


def hint_float(s: Settings) -> tuple[int, float] | None:
    h = hint_of(s)
    return None if h is None else (h[0], s.qp)


def is_net(s: Settings) -> bool:
    return s.part == C.PART_NET


def net_n(s: Settings) -> int:
    """Zahl der Betriebe in der Aufzählung: mit zwei Güten je Betrieb höchstens TYPES_MAX_N."""
    return min(s.n_net, C.TYPES_MAX_N) if s.share > 0 else s.n_net


def net_tie(s: Settings) -> str:
    """Die Münze ist nicht aufzählbar: die Aufzählung rechnet dann mit dem eigenen Signal (die App sagt das)."""
    return M.TIE_OWN if s.tie == M.TIE_COIN else s.tie


def n_structures(s: Settings) -> int:
    """Zahl der gemittelten Zufallsstrukturen: eine bei festen Strukturen; mit verschieden guten Betrieben höchstens drei (4^n Folgen je Struktur)."""
    if s.obs not in NW.RANDOM_KINDS:
        return 1
    return min(s.n_struct, 3) if s.share > 0 else s.n_struct
