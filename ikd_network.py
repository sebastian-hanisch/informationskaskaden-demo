"""Beobachtungsstrukturen: wer sieht die Handlung welches Vorgängers. Eine Struktur ist eine Liste obs[i] = Indizes früherer Betriebe, deren Handlung Betrieb i sieht (Index = Reihenfolge der Entscheidung).

Graph-Strukturen (Ring, Gitter, Stern, Zufallsgraph, Barabási–Albert) sind eigene Erzeuger ohne Bibliothek: ein Graph über n Knoten, die Betriebe entscheiden in zufälliger Reihenfolge, und jeder sieht die Nachbarn,
die vor ihm dran waren. Der Zufall kommt aus SplitMix64 (ikd_rng) mit einem Seed je Struktur."""

from __future__ import annotations

import math

from ikd_rng import SplitMix64

OBS_ALL = "alle Vorgänger"
OBS_WINDOW = "die letzten k"
OBS_RANDOM = "k zufällige Vorgänger"
OBS_RING = "Ring"
OBS_GRID = "Gitter"
OBS_STAR = "Stern"
OBS_GNP = "Zufallsgraph"
OBS_BA = "Barabási–Albert"
OBS_NONE = "keine Beobachtung"
OBSERVATIONS = (OBS_ALL, OBS_WINDOW, OBS_RANDOM, OBS_RING, OBS_GRID, OBS_STAR, OBS_GNP, OBS_BA, OBS_NONE)
RANDOM_KINDS = (OBS_RANDOM, OBS_RING, OBS_GRID, OBS_STAR, OBS_GNP, OBS_BA)   # Strukturen, die vom Zufall abhängen (mehrere Ziehungen werden gemittelt)
GNP_P = 0.25
BA_M = 2

Edges = list[tuple[int, int]]


def all_obs(n: int) -> list[list[int]]:
    return [list(range(i)) for i in range(n)]


def none_obs(n: int) -> list[list[int]]:
    return [[] for _ in range(n)]


def window_obs(n: int, k: int) -> list[list[int]]:
    """Jeder sieht die k Vorgänger unmittelbar vor sich."""
    return [list(range(max(0, i - k), i)) for i in range(n)]


def sample_without_replacement(rng: SplitMix64, items: list[int], k: int) -> list[int]:
    """k verschiedene Elemente (Teilmischung nach Fisher-Yates), aufsteigend sortiert."""
    pool = list(items)
    k = min(k, len(pool))
    for j in range(k):
        pick = j + int(rng.uniform() * (len(pool) - j))
        pool[j], pool[pick] = pool[pick], pool[j]
    return sorted(pool[:k])


def random_obs(n: int, k: int, rng: SplitMix64) -> list[list[int]]:
    """Jeder sieht k zufällig gewählte Vorgänger (alle, wenn es weniger gibt)."""
    return [sample_without_replacement(rng, list(range(i)), k) for i in range(n)]


def shuffled(n: int, rng: SplitMix64) -> list[int]:
    """Zufällige Reihenfolge der Knoten 0..n−1 (Fisher-Yates)."""
    order = list(range(n))
    for j in range(n - 1, 0, -1):
        pick = int(rng.uniform() * (j + 1))
        order[j], order[pick] = order[pick], order[j]
    return order


def ring_edges(n: int) -> Edges:
    if n < 2:
        return []
    if n == 2:
        return [(0, 1)]
    return [(i, (i + 1) % n) for i in range(n)]


def grid_shape(n: int) -> tuple[int, int]:
    """(Zeilen, Spalten) eines möglichst quadratischen Gitters mit mindestens n Plätzen; die ersten n Plätze sind besetzt."""
    cols = math.ceil(math.sqrt(n))
    return math.ceil(n / cols), cols


def grid_edges(n: int) -> Edges:
    _, cols = grid_shape(n)
    edges: Edges = []
    for v in range(n):
        if (v + 1) % cols != 0 and v + 1 < n:
            edges.append((v, v + 1))
        if v + cols < n:
            edges.append((v, v + cols))
    return edges


def star_edges(n: int) -> Edges:
    return [(0, v) for v in range(1, n)]


def gnp_edges(n: int, p: float, rng: SplitMix64) -> Edges:
    return [(u, v) for u in range(n) for v in range(u + 1, n) if rng.uniform() < p]


def barabasi_albert_edges(n: int, m: int, rng: SplitMix64) -> Edges:
    """Wachstum mit bevorzugter Anbindung: Start ist ein Stern aus m + 1 Knoten, jeder neue Knoten verbindet sich mit m verschiedenen bisherigen Knoten, gezogen im Verhältnis ihres Grades."""
    if n <= m + 1:
        return [(0, v) for v in range(1, n)]
    edges: Edges = [(0, v) for v in range(1, m + 1)]
    repeated = [0] * m + list(range(1, m + 1))
    for v in range(m + 1, n):
        targets: list[int] = []
        while len(targets) < m:
            t = repeated[int(rng.uniform() * len(repeated))]
            if t not in targets:
                targets.append(t)
        for t in targets:
            edges.append((t, v))
        repeated.extend(targets)
        repeated.extend([v] * m)
    return edges


def graph_obs(n: int, edges: Edges, order: list[int]) -> list[list[int]]:
    """Betrieb an Position p (Knoten order[p]) sieht die Nachbarn, die früher dran waren; Index = Position."""
    pos = {node: p for p, node in enumerate(order)}
    neighbours: dict[int, list[int]] = {v: [] for v in range(n)}
    for u, v in edges:
        neighbours[u].append(v)
        neighbours[v].append(u)
    return [sorted(pos[m] for m in neighbours[node] if pos[m] < p) for p, node in enumerate(order)]


def build(kind: str, n: int, k: int, seed: int) -> list[list[int]]:
    """Struktur der gewählten Art; `seed` bestimmt Zufallsauswahl, Reihenfolge und Zufallsgraph."""
    rng = SplitMix64(seed)
    if kind == OBS_ALL:
        return all_obs(n)
    if kind == OBS_NONE:
        return none_obs(n)
    if kind == OBS_WINDOW:
        return window_obs(n, k)
    if kind == OBS_RANDOM:
        return random_obs(n, k, rng)
    order = shuffled(n, rng)
    if kind == OBS_RING:
        return graph_obs(n, ring_edges(n), order)
    if kind == OBS_GRID:
        return graph_obs(n, grid_edges(n), order)
    if kind == OBS_STAR:
        return graph_obs(n, star_edges(n), order)
    if kind == OBS_GNP:
        return graph_obs(n, gnp_edges(n, GNP_P, rng), order)
    if kind == OBS_BA:
        return graph_obs(n, barabasi_albert_edges(n, BA_M, rng), order)
    raise ValueError(f"unbekannte Struktur: {kind}")
