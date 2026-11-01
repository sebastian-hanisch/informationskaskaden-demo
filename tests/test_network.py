"""Beobachtungsstrukturen: eigene Erzeuger gegen networkx (Struktur der Graphen) und gegen Handwerte; Fenster, Zufallsauswahl, Reihenfolge."""

import pytest

import ikd_network as NW
from ikd_rng import SplitMix64


def _is_valid(obs):
    return all(all(0 <= j < i for j in seen) and seen == sorted(set(seen)) for i, seen in enumerate(obs))


def test_window_hand_instance():
    """Fenster 2 bei n = 5: Betrieb 0 sieht nichts, 1 den Betrieb 0, 2 die Betriebe 0 und 1, 3 die Betriebe 1 und 2, 4 die Betriebe 2 und 3."""
    assert NW.window_obs(5, 2) == [[], [0], [0, 1], [1, 2], [2, 3]]
    assert NW.window_obs(4, 1) == [[], [0], [1], [2]]
    assert NW.all_obs(3) == [[], [0], [0, 1]] and NW.none_obs(3) == [[], [], []]


def test_graph_obs_hand_instance():
    """Ring der Knoten 0-1-2-3-0 in der Reihenfolge 2, 0, 3, 1: Position 0 (Knoten 2) sieht nichts; Position 1 (Knoten 0): Nachbarn 1 und 3, beide noch nicht dran: nichts;
    Position 2 (Knoten 3): Nachbarn 2 (Position 0) und 0 (Position 1): [0, 1]; Position 3 (Knoten 1): Nachbarn 0 (Position 1) und 2 (Position 0): [0, 1]."""
    assert NW.graph_obs(4, NW.ring_edges(4), [2, 0, 3, 1]) == [[], [], [0, 1], [0, 1]]


def test_ring_grid_star_equal_networkx():
    nx = pytest.importorskip("networkx")
    for n in (3, 5, 9, 16):
        assert nx.is_isomorphic(nx.Graph(NW.ring_edges(n)), nx.cycle_graph(n))
        assert nx.is_isomorphic(nx.Graph(NW.star_edges(n)), nx.star_graph(n - 1))
    g16 = nx.Graph(NW.grid_edges(16))
    assert nx.is_isomorphic(g16, nx.grid_2d_graph(4, 4))
    assert NW.grid_shape(16) == (4, 4) and NW.grid_shape(10) == (3, 4)
    g10 = nx.Graph(NW.grid_edges(10))
    assert g10.number_of_nodes() == 10 and nx.is_connected(g10)


def test_barabasi_albert_has_the_networkx_edge_count_and_is_connected():
    nx = pytest.importorskip("networkx")
    for seed in range(5):
        edges = NW.barabasi_albert_edges(16, 2, SplitMix64(seed))
        reference = nx.barabasi_albert_graph(16, 2, seed=seed)
        assert len(edges) == reference.number_of_edges() == 2 * (16 - 2)
        g = nx.Graph(edges)
        assert nx.is_connected(g) and g.number_of_nodes() == 16 and len(set(map(frozenset, edges))) == len(edges)


def test_every_kind_gives_valid_structures():
    for kind in NW.OBSERVATIONS:
        for n in (1, 2, 5, 16):
            obs = NW.build(kind, n, 2, 123)
            assert len(obs) == n and _is_valid(obs), (kind, n)


def test_random_kinds_depend_on_the_seed_and_fixed_kinds_do_not():
    for kind in NW.RANDOM_KINDS:
        assert any(NW.build(kind, 12, 2, s) != NW.build(kind, 12, 2, 0) for s in range(1, 8)), kind
    for kind in (NW.OBS_ALL, NW.OBS_WINDOW, NW.OBS_NONE):
        assert NW.build(kind, 12, 2, 1) == NW.build(kind, 12, 2, 2)


def test_same_seed_same_structure():
    for kind in NW.OBSERVATIONS:
        assert NW.build(kind, 14, 3, 99) == NW.build(kind, 14, 3, 99)


def test_random_subset_has_k_distinct_predecessors():
    obs = NW.random_obs(10, 3, SplitMix64(4))
    assert [len(o) for o in obs] == [0, 1, 2, 3, 3, 3, 3, 3, 3, 3] and all(len(set(o)) == len(o) for o in obs)


def test_shuffle_is_a_permutation_and_star_center_is_not_always_last():
    order = NW.shuffled(16, SplitMix64(3))
    assert sorted(order) == list(range(16))
    positions = {NW.build(NW.OBS_STAR, 16, 1, s).index(max(NW.build(NW.OBS_STAR, 16, 1, s), key=len)) for s in range(30)}
    assert len(positions) > 5       # die Mitte, die alle früheren Betriebe sieht, steht an wechselnder Position
