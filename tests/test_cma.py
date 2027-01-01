import numpy

from deap import base
from deap import cma


class _MinFitness(base.Fitness):
    weights = (-1.0,)


class _MaxFitness(base.Fitness):
    weights = (1.0,)


class _Ind(list):
    pass


def _make_ind(coords, fit_cls, value):
    ind = _Ind(coords)
    ind.fitness = fit_cls((value,))
    ind._y = numpy.array([0.1, -0.2])
    ind._z = numpy.array([0.1, -0.2])
    return ind


def test_active_cma_ancestors_fitness_sliding_window_min():
    parent = _make_ind([0.0, 0.0], _MinFitness, 100.0)
    strategy = cma.StrategyActiveOnePlusLambda(parent, 0.5, [0, 0])

    for gen, val in enumerate([100.0, 80.0, 60.0, 40.0, 20.0, 5.0, 1.0], 1):
        ind = _make_ind([0.1 * gen, 0.1 * gen], _MinFitness, val)
        strategy._rank1update(ind, 0.2)

    assert [f.values[0] for f in strategy.ancestors_fitness] == [
        60.0, 40.0, 20.0, 5.0, 1.0
    ]


def test_active_cma_ancestors_fitness_sliding_window_max():
    parent = _make_ind([0.0, 0.0], _MaxFitness, 1.0)
    strategy = cma.StrategyActiveOnePlusLambda(parent, 0.5, [0, 0])

    for gen, val in enumerate([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0], 1):
        ind = _make_ind([0.1 * gen, 0.1 * gen], _MaxFitness, val)
        strategy._rank1update(ind, 0.2)

    assert [f.values[0] for f in strategy.ancestors_fitness] == [
        3.0, 4.0, 5.0, 6.0, 7.0
    ]


def test_active_cma_negative_update_triggers_after_window_slides():
    # After 6 improving generations (100 -> 0.01 -> 0.005 -> 0.002 -> 0.001 -> 0.0005),
    # the 5-generation ancestor window should be [0.01, 0.005, 0.002, 0.001, 0.0005].
    # A subsequent worse offspring with fitness 1.0 is worse than the current
    # parent (0.0005) and worse than the ancestor 5 generations ago (0.01),
    # so the active negative covariance update must trigger and modify strategy.A.
    # With pop() instead of pop(0), ancestors_fitness[0] stayed stuck at 100.0
    # and skipped the active negative update.
    parent = _make_ind([0.0, 0.0], _MinFitness, 100.0)
    strategy = cma.StrategyActiveOnePlusLambda(parent, 0.5, [0, 0], lambda_=20)

    for gen, val in enumerate([100.0, 0.01, 0.005, 0.002, 0.001, 0.0005], 1):
        ind = _make_ind([0.1 * gen, 0.1 * gen], _MinFitness, val)
        strategy._rank1update(ind, 0.0 if gen > 1 else 0.2)

    assert strategy.psucc < strategy.pthresh
    A_before = strategy.A.copy()
    worse_ind = _make_ind([0.0, 0.0], _MinFitness, 1.0)
    strategy._rank1update(worse_ind, 0.0)

    assert not numpy.allclose(strategy.A, A_before)
