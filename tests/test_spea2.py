import random

from deap import base
from deap import tools
from deap.tools.emo import _randomizedSelect


class _Min2Fitness(base.Fitness):
    weights = (-1.0, -1.0)


class _Ind2(list):
    pass


def _make_pop(points):
    pop = []
    for pt in points:
        ind = _Ind2([pt[0]])
        ind.fitness = _Min2Fitness(pt)
        pop.append(ind)
    return pop


def test_spea2_density_order_invariant_and_prefers_isolated():
    # Raw fitness R(i) is the sum of strengths S(j) of all dominators j of i
    # (where S(j) is the number of individuals dominated by j).
    # P0=(0, 10) dominates both D0=(0.1, 10.1) and D1=(50.0, 10.05) (S(P0)=2),
    # while P1=(100, 0) dominates neither.
    # D0 and D1 are mutually non-dominated and share identical raw fitness R=2,
    # but D0 is right next to P0 (dist ~ 0.14) while D1 is isolated (dist ~ 50).
    p0 = (0.0, 10.0)
    p1 = (100.0, 0.0)
    d0_crowded = (0.1, 10.1)
    d1_isolated = (50.0, 10.05)

    orderings = [
        [p0, p1, d0_crowded, d1_isolated],
        [p0, p1, d1_isolated, d0_crowded],
        [d1_isolated, p0, p1, d0_crowded],
        [d0_crowded, d1_isolated, p1, p0],
    ]

    expected_set = {p0, p1, d1_isolated}
    for pts in orderings:
        selected = tools.selSPEA2(_make_pop(pts), 3)
        selected_pts = {ind.fitness.values for ind in selected}
        assert len(selected) == 3
        assert selected_pts == expected_set


def test_spea2_density_last_element_not_penalized():
    # 9 points with N=9 (K=3): two non-dominated points, five dominated fillers,
    # and two candidates dominated only by P0 (S(P0)=7), giving both raw fitness R=7.
    # Putting D_crowded at the final index previously gave it all-zero distances,
    # causing selSPEA2 to drop D_isolated.
    pts_9 = [
        (0.0, 10.0),      # P0 (non-dominated, S=7, R=0)
        (100.0, 0.0),     # P1 (non-dominated, S=0, R=0)
        (50.0, 10.05),    # D_isolated: dominated by P0 (R=7)
        (10.0, 20.0),     # filler: dominated by P0, D_crowded (R=12)
        (20.0, 20.0),     # filler: dominated by P0, D_crowded, (10,20) (R=16)
        (30.0, 20.0),     # filler: dominated by P0, D_crowded, (10..20,20) (R=19)
        (40.0, 20.0),     # filler: dominated by P0, D_crowded, (10..30,20) (R=21)
        (60.0, 20.0),     # filler: dominated by P0, D_crowded, D_isolated, (10..40,20) (R=23)
        (0.1, 10.1),      # D_crowded at LAST index: dominated by P0 (R=7)
    ]
    sel_fwd = {ind.fitness.values for ind in tools.selSPEA2(_make_pop(pts_9), 3)}
    sel_rev = {ind.fitness.values for ind in tools.selSPEA2(_make_pop(list(reversed(pts_9))), 3)}
    expected = {(0.0, 10.0), (100.0, 0.0), (50.0, 10.05)}
    assert sel_fwd == expected
    assert sel_rev == expected


def test_spea2_edge_cases():
    pts = [(0.0, 10.0), (1.0, 9.0), (2.0, 8.0), (3.0, 7.0)]
    pop = _make_pop(pts)
    assert tools.selSPEA2([], 3) == []
    assert tools.selSPEA2(pop, 0) == []
    assert len(tools.selSPEA2(pop, 2)) == 2
    assert len(tools.selSPEA2(pop[:1], 2)) == 1


def test_randomized_select_exact_kth_smallest():
    cases = [
        [10.0, 20.0, 30.0],
        [0.0, 1.0, 2.0],
        [5.0, 5.0, 5.0],
        [3.0, 1.0, 4.0, 1.0, 5.0, 9.0, 2.0, 6.0],
        [0.0, 0.0, 4.0, 9.0, 16.0],
    ]
    for base_arr in cases:
        sorted_arr = sorted(base_arr)
        for rank in range(1, len(base_arr) + 1):
            for _ in range(25):
                arr = list(base_arr)
                got = _randomizedSelect(arr, 0, len(arr) - 1, rank)
                assert got == sorted_arr[rank - 1]

    # Direct deterministic regression where i == k previously returned array[end]
    for seed in range(20):
        random.seed(seed)
        got = _randomizedSelect([10.0, 20.0, 30.0], 0, 2, 2)
        assert got == 20.0
