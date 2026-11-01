"""Simulation: Rechenweg 3 von dreien (Gleitkomma, Logarithmen der Chance), Zufall aus SplitMix64 (ikd_rng), dazu eine einzelne Welt in Brüchen für die Anzeige.

Der Strom eines Laufs: Zustand, Signale, Münzen, Hinweis. Große Läufe werden in Blöcken von Läufen gezogen; Block b nimmt das Stück des Stroms ab Position b · Blockgröße · Ziehungen je Lauf,
das Ergebnis hängt also nicht von der Blockgröße ab (tests/test_sim.py)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

import ikd_model as M
from ikd_rng import SplitMix64, uniform_block

GAMMA = 0x9E3779B97F4A7C15
MASK = (1 << 64) - 1
CHUNK = 4_000
LOG_TOL = 1e-9


def stream(seed: int, offset: int, count: int) -> np.ndarray:
    """Die Ziehungen offset+1 bis offset+count des Stroms SplitMix64(seed)."""
    return uniform_block((seed + offset * GAMMA) & MASK, count)


def draws_per_run(n: int) -> int:
    """Zustand, n Signale, n Münzen, ein Hinweis."""
    return 2 * n + 2


@dataclass(frozen=True)
class SimResult:
    runs: int
    acc: np.ndarray               # Richtigkeit je Betrieb, gemittelt über Läufe
    informative: np.ndarray       # Anteil der Läufe, in denen der Betrieb sein Signal noch nutzt
    n_informative: float          # Mittel der Zahl informativer Betriebe
    false_H: float                # nach n Betrieben: Anteil der H-Läufe mit ablehnender Kaskade (der nächste lehnt unabhängig vom Signal ab)
    false_L: float
    up_H: float
    down_L: float
    first_cascade: np.ndarray     # Zahl der Läufe, in denen der erste Betrieb ohne Signalnutzung Nummer i+1 ist (letzter Eintrag: kein Betrieb)


def _adopt_prob(post: np.ndarray, threshold: np.ndarray, signal: int, tie: str) -> np.ndarray:
    tie_value = {M.TIE_OWN: float(signal), M.TIE_COIN: 0.5, M.TIE_REJECT: 0.0, M.TIE_ADOPT: 1.0}[tie]
    return np.where(post > threshold + LOG_TOL, 1.0, np.where(post < threshold - LOG_TOL, 0.0, tie_value))


def _chunk(n: int, q: float, runs: int, u: np.ndarray, pH: float, c: float, tie: str, price_follows: bool, hint: tuple[int, float] | None):
    """Ein Block von Läufen; u hat die Form (runs, 2n + 2)."""
    theta = u[:, 0] < pH                              # True = H
    sig_u, coin_u, hint_u = u[:, 1:n + 1], u[:, n + 1:2 * n + 1], u[:, 2 * n + 1]
    lam = math.log(q / (1 - q))
    ln_k = math.log(c / (1 - c))
    log_odds = np.full(runs, math.log(pH / (1 - pH)))
    p_sig = np.where(theta, q, 1 - q)
    correct = np.zeros((runs, n), dtype=bool)
    informative = np.zeros((runs, n), dtype=bool)
    for i in range(n):
        if hint is not None and i + 1 == hint[0]:
            qp = hint[1]
            plus = hint_u < np.where(theta, qp, 1 - qp)
            log_odds = log_odds + np.where(plus, 1.0, -1.0) * math.log(qp / (1 - qp))
        s = (sig_u[:, i] < p_sig)
        threshold = log_odds if price_follows else np.full(runs, ln_k)
        pa_h = _adopt_prob(log_odds + lam, threshold, 1, tie)
        pa_l = _adopt_prob(log_odds - lam, threshold, 0, tie)
        informative[:, i] = ~(((pa_h == 1) & (pa_l == 1)) | ((pa_h == 0) & (pa_l == 0)))
        adopt = coin_u[:, i] < np.where(s, pa_h, pa_l)
        correct[:, i] = np.where(theta, adopt, ~adopt)
        a_h = q * pa_h + (1 - q) * pa_l
        a_l = (1 - q) * pa_h + q * pa_l
        with np.errstate(divide="ignore", invalid="ignore"):
            delta = np.log(np.where(adopt, a_h / a_l, (1 - a_h) / (1 - a_l)))
        log_odds = log_odds + np.where(np.isfinite(delta), delta, 0.0)
    threshold = log_odds if price_follows else np.full(runs, ln_k)
    end_h, end_l = _adopt_prob(log_odds + lam, threshold, 1, tie), _adopt_prob(log_odds - lam, threshold, 0, tie)
    up = (end_h == 1) & (end_l == 1)
    down = (end_h == 0) & (end_l == 0)
    return theta, correct, informative, up, down


def simulate(n: int, q: float, runs: int, seed: int, pH: float = 0.5, c: float = 0.5, tie: str = M.TIE_OWN, price_follows: bool = False,
             hint: tuple[int, float] | None = None) -> SimResult:
    """`runs` unabhängige Läufe der Kette mit dem Strom SplitMix64(seed)."""
    per = draws_per_run(n)
    thetas, corrects, infos, ups, downs = [], [], [], [], []
    done = 0
    while done < runs:
        size = min(CHUNK, runs - done)
        u = stream(seed, done * per, size * per).reshape(size, per)
        th, co, inf, up, down = _chunk(n, q, size, u, pH, c, tie, price_follows, hint)
        thetas.append(th), corrects.append(co), infos.append(inf), ups.append(up), downs.append(down)
        done += size
    theta, correct, informative = np.concatenate(thetas), np.concatenate(corrects), np.concatenate(infos)
    up, down = np.concatenate(ups), np.concatenate(downs)
    n_h, n_l = max(int(theta.sum()), 1), max(int((~theta).sum()), 1)
    # erster Betrieb ohne Signalnutzung (bei Gleichstand „münzen“ zählt eine Münze als Signalnutzung nicht: informativ heißt, die Handlung hängt vom Signal ab)
    first = np.where((~informative).any(1), (~informative).argmax(1), n)
    return SimResult(
        runs=runs, acc=correct.mean(0), informative=informative.mean(0), n_informative=float(informative.sum(1).mean()),
        false_H=float((down & theta).sum() / n_h), false_L=float((up & ~theta).sum() / n_l), up_H=float((up & theta).sum() / n_h), down_L=float((down & ~theta).sum() / n_l),
        first_cascade=np.bincount(first, minlength=n + 1),
    )


# --- eine einzelne Welt in Brüchen, für die Anzeige ---------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class World:
    theta: str                         # "H" oder "L"
    signals: tuple[int, ...]           # 1 = Signal h
    actions: tuple[int, ...]           # 1 = übernommen
    chance_before: tuple[float, ...]   # öffentliche Wahrscheinlichkeit für H vor dem Betrieb (nach einem etwaigen Hinweis)
    informative: tuple[bool, ...]
    cascade_start: int | None          # Nummer (ab 1) des ersten Betriebs ohne Signalnutzung
    hint: tuple[int, int] | None       # (Position, Richtung +1/−1)


def one_world(n: int, q: Fraction, pH: Fraction, c: Fraction, tie: str, price_follows: bool, hint: tuple[int, Fraction] | None, seed: int) -> World:
    """Eine Welt aus dem Strom SplitMix64(seed): Zustand, Signale, Münzen und Hinweis in dieser Reihenfolge; die Rechnung in Brüchen wie die Kette."""
    rng = SplitMix64(seed)
    theta = "H" if rng.uniform() < float(pH) else "L"
    sig_u = [rng.uniform() for _ in range(n)]
    coin_u = [rng.uniform() for _ in range(n)]
    hint_u = rng.uniform()
    k = M.cost_odds(c)
    o = pH / (1 - pH)
    signals, actions, before, infos = [], [], [], []
    hint_done = None
    for i in range(n):
        if hint is not None and i + 1 == hint[0]:
            rp = M.signal_odds(hint[1])
            p_plus = float(hint[1] if theta == "H" else 1 - hint[1])
            plus = hint_u < p_plus
            o = o * rp if plus else o / rp
            hint_done = (i + 1, 1 if plus else -1)
        p_s = float(q if theta == "H" else 1 - q)
        s = 1 if sig_u[i] < p_s else 0
        p_h, p_l = M.policy(o, q, k, tie, price_follows)
        a_h, a_l = M.action_probabilities(q, p_h, p_l)
        adopt = coin_u[i] < float(p_h if s else p_l)
        before.append(float(o / (1 + o)))
        infos.append(M.is_informative(p_h, p_l))
        signals.append(s)
        actions.append(1 if adopt else 0)
        o = M.odds_after_action(o, a_h, a_l, adopt)
    start = next((i + 1 for i, inf in enumerate(infos) if not inf), None)
    return World(theta, tuple(signals), tuple(actions), tuple(before), tuple(infos), start, hint_done)
