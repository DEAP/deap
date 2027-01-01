import math
import operator

from deap import base
from deap import creator
from deap import gp


def _logistic(x):
    return 1.0 / (1.0 + math.exp(-x))


def _make_pset():
    pset = gp.PrimitiveSet("MAIN", 1)
    pset.addPrimitive(operator.add, 2)
    pset.addPrimitive(operator.sub, 2)
    pset.addPrimitive(operator.mul, 2)
    pset.addPrimitive(_logistic, 1, name="lf")
    pset.addTerminal(1.0)
    pset.addTerminal(2.0)
    return pset


def test_cx_semantic_offspring_structure_and_values():
    pset = _make_pset()

    if not hasattr(creator, "FitSemanticTest"):
        creator.create("FitSemanticTest", base.Fitness, weights=(-1.0,))
    if not hasattr(creator, "IndSemanticTest"):
        creator.create("IndSemanticTest", gp.PrimitiveTree,
                       fitness=creator.FitSemanticTest)

    ind1 = creator.IndSemanticTest([
        pset.mapping["add"],
        pset.mapping["ARG0"],
        gp.Terminal(1.0, False, object),
    ])
    ind2 = creator.IndSemanticTest([
        pset.mapping["mul"],
        pset.mapping["ARG0"],
        gp.Terminal(2.0, False, object),
    ])
    ind1.fitness.values = (1.0,)
    ind2.fitness.values = (2.0,)

    def fixed_expr(pset, min_, max_):
        return [pset.mapping["ARG0"]]

    new_ind1, new_ind2 = gp.cxSemantic(
        ind1, ind2, gen_func=fixed_expr, pset=pset
    )

    # Original parent lengths before mutation were 3 and 3;
    # each offspring has 7 fixed nodes (add, mul, lf, mul, sub, 1.0, lf)
    # plus 2 * len(tr) -> total 15.
    expected_len = 3 + 3 + 2 * 1 + 7
    assert len(new_ind1) == expected_len
    assert len(new_ind2) == expected_len

    # Both offspring must be complete, valid PrimitiveTrees.
    assert new_ind1.searchSubtree(0) == slice(0, len(new_ind1))
    assert new_ind2.searchSubtree(0) == slice(0, len(new_ind2))

    # Exact semantic values: o1 = w * ind1 + (1 - w) * ind2,
    # o2 = w * ind2 + (1 - w) * ind1, where w = lf(x).
    func1 = gp.compile(new_ind1, pset)
    func2 = gp.compile(new_ind2, pset)
    for x in (-2.0, -0.5, 0.0, 0.7, 3.0):
        w = _logistic(x)
        v1 = x + 1.0
        v2 = x * 2.0
        expected1 = w * v1 + (1.0 - w) * v2
        expected2 = w * v2 + (1.0 - w) * v1
        assert math.isclose(func1(x), expected1, rel_tol=1e-12)
        assert math.isclose(func2(x), expected2, rel_tol=1e-12)

    # In-place mutation preserves fitness objects for varAnd invalidation.
    assert new_ind1 is ind1
    assert new_ind2 is ind2


def test_cx_semantic_asymmetric_parents():
    pset = _make_pset()

    ind1 = gp.PrimitiveTree([
        pset.mapping["add"],
        pset.mapping["add"],
        pset.mapping["ARG0"],
        gp.Terminal(1.0, False, object),
        gp.Terminal(2.0, False, object),
    ])
    ind2 = gp.PrimitiveTree([pset.mapping["ARG0"]])

    def fixed_expr(pset, min_, max_):
        return [gp.Terminal(2.0, False, object)]

    new_ind1, new_ind2 = gp.cxSemantic(
        ind1, ind2, gen_func=fixed_expr, pset=pset
    )

    expected_len = 5 + 1 + 2 * 1 + 7
    assert len(new_ind1) == expected_len
    assert len(new_ind2) == expected_len

    func1 = gp.compile(new_ind1, pset)
    func2 = gp.compile(new_ind2, pset)
    for x in (-1.5, 0.25, 2.5):
        w = _logistic(2.0)
        v1 = x + 3.0
        v2 = x
        assert math.isclose(func1(x), w * v1 + (1.0 - w) * v2, rel_tol=1e-12)
        assert math.isclose(func2(x), w * v2 + (1.0 - w) * v1, rel_tol=1e-12)
