"""Aufzählung: Rechenweg 2 von dreien. ALLE 2^n Signalfolgen (bei verschiedenen Güten alle 4^n Folgen aus (Güte, Signal)), und jeder Betrieb bildet seinen Posterior durch Bayes aus den
Rohdaten: den beobachteten Handlungen der Vorgänger und den bereits festgelegten Strategien der Vorgänger (Gleichgewicht durch Vorwärtsinduktion, eindeutig je Gleichstandsregel).
Der Weg kennt die Abkürzung „nur die Differenz der Signale zählt“ nicht und trägt beliebige Beobachtungsstrukturen (wer wen sieht), eine Konformitätsprämie und Betriebe verschiedener Güte.

Gleichstandsregeln: eigenes Signal, ablehnen, übernehmen (die Münze ist nicht deterministisch aufzählbar; sie läuft in der Kette und in der Simulation).
Aufwand: O(2^n · n) für Signale, O(4^n · n) mit Güten; Obergrenzen in ikd_constants."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

import ikd_model as M

TOL = 1e-12


@dataclass(frozen=True)
class Equilibrium:
    actions: np.ndarray      # (Folgen × n), 1 = übernehmen
    w_h: np.ndarray          # Wahrscheinlichkeit der Folge in H
    w_l: np.ndarray          # in L
    pH: float
    n: int


def all_observed(n: int) -> list[list[int]]:
    """Jeder Betrieb sieht alle Vorgänger."""
    return [list(range(i)) for i in range(n)]


def _tie_vector(tie: str, signals: np.ndarray) -> np.ndarray:
    if tie == M.TIE_OWN:
        return signals
    if tie == M.TIE_REJECT:
        return np.zeros_like(signals)
    if tie == M.TIE_ADOPT:
        return np.ones_like(signals)
    raise ValueError("die Münze ist nicht aufzählbar (nur Kette und Simulation)")


def solve(n: int, q: float, pH: float = 0.5, c: float = 0.5, tie: str = M.TIE_OWN, kappa: float = 0.0, obs: list[list[int]] | None = None,
          q_good: float | None = None, share_good: float = 0.0) -> Equilibrium:
    """Bayes-Gleichgewicht aller Betriebe.

    obs[i] = Indizes der Vorgänger, deren Handlung Betrieb i sieht (Standard: alle). kappa: Konformitätsprämie κ·(2·Anteil der beobachteten Übernehmer − 1) auf der Übernehmen-Seite.
    share_good > 0: jeder Betrieb ist mit dieser Wahrscheinlichkeit „gut“ (Signalgüte q_good), sonst Güte q; die eigene Güte kennt nur er (Beobachter sehen Handlungen, nicht Güten)."""
    if obs is None:
        obs = all_observed(n)
    with_types = share_good > 0.0
    bits = 2 if with_types else 1
    volume = 1 << (bits * n)
    idx = np.arange(volume, dtype=np.int64)
    signals = np.zeros((volume, n), dtype=np.int8)
    types = np.zeros((volume, n), dtype=np.int8)
    w_h = np.ones(volume)
    w_l = np.ones(volume)
    for j in range(n):
        if with_types:
            types[:, j] = (idx >> (2 * j)) & 1
            signals[:, j] = (idx >> (2 * j + 1)) & 1
        else:
            signals[:, j] = (idx >> j) & 1
        qj = np.where(types[:, j] == 1, q_good, q) if with_types else q
        pt = np.where(types[:, j] == 1, share_good, 1 - share_good) if with_types else 1.0
        w_h = w_h * pt * np.where(signals[:, j] == 1, qj, 1 - qj)
        w_l = w_l * pt * np.where(signals[:, j] == 1, 1 - qj, qj)
    actions = np.zeros((volume, n), dtype=np.int8)
    for i in range(n):
        seen = obs[i]
        m = len(seen)
        code = np.zeros(volume, dtype=np.int64)
        for slot, src in enumerate(seen):
            code |= actions[:, src].astype(np.int64) << slot
        # Schlüssel = (beobachtete Handlungen, [eigene Güte], eigenes Signal)
        key = ((code * 2 + types[:, i]) * 2 + signals[:, i]) if with_types else (code * 2 + signals[:, i])
        size = (1 << m) * (4 if with_types else 2)
        mass_h = np.bincount(key, weights=w_h, minlength=size)
        mass_l = np.bincount(key, weights=w_l, minlength=size)
        num = pH * mass_h
        den = pH * mass_h + (1 - pH) * mass_l
        with np.errstate(invalid="ignore", divide="ignore"):
            posterior = np.where(den > 0, num / den, 0.5)
        per_code = 4 if with_types else 2
        share = np.zeros(1 << m)
        if m > 0 and kappa != 0.0:
            share = 2 * np.array([bin(x).count("1") for x in range(1 << m)]) / m - 1
        utility = (posterior - c) + kappa * np.repeat(share, per_code)
        sig_of_key = np.tile(np.array([0, 1, 0, 1] if with_types else [0, 1], dtype=np.int8), 1 << m)
        decision = np.where(utility > TOL, 1, np.where(utility < -TOL, 0, -1))
        decision = np.where(decision == -1, _tie_vector(tie, sig_of_key), decision).astype(np.int8)
        actions[:, i] = decision[key]
    return Equilibrium(actions, w_h, w_l, pH, n)


def accuracy(eq: Equilibrium) -> np.ndarray:
    """Richtigkeit je Betrieb (gewichtet mit dem Vorwissen): übernehmen in H, ablehnen in L."""
    a = eq.actions
    return eq.pH * (eq.w_h[:, None] * (a == 1)).sum(0) + (1 - eq.pH) * (eq.w_l[:, None] * (a == 0)).sum(0)


def accuracy_in_state(eq: Equilibrium, theta: str) -> np.ndarray:
    a = eq.actions
    if theta == "H":
        return (eq.w_h[:, None] * (a == 1)).sum(0)
    return (eq.w_l[:, None] * (a == 0)).sum(0)


def herd_shares(eq: Equilibrium, last: int = 5) -> tuple[float, float]:
    """(richtige Herde, falsche Herde): Anteil der Welten (50:50 über die Zustände gemittelt wie das Vorwissen), in denen die letzten `last` Betriebe alle richtig bzw. alle falsch handeln."""
    a = eq.actions[:, eq.n - last:]
    up, down = (a == 1).all(1), (a == 0).all(1)
    pH = eq.pH
    right = pH * eq.w_h[up].sum() + (1 - pH) * eq.w_l[down].sum()
    wrong = pH * eq.w_h[down].sum() + (1 - pH) * eq.w_l[up].sum()
    return float(right), float(wrong)


def measures(eq: Equilibrium, last: int = 5) -> dict[str, float]:
    """Kennzahlen eines Gleichgewichts: Richtigkeit des letzten Betriebs, Mittel der zweiten Hälfte, Mittel aller, Anteil richtiger / falscher Herden unter den letzten `last` Betrieben."""
    acc = accuracy(eq)
    right, wrong = herd_shares(eq, min(last, eq.n))
    return {"last": float(acc[-1]), "late": float(acc[eq.n // 2:].mean()), "mean": float(acc.mean()), "herd_right": right, "herd_wrong": wrong}
