from deap import tools


class _Ind(list):
    pass


def _mate(history, parent1, parent2):
    p1 = tools.initRepeat(_Ind, lambda: None, 0)
    p2 = tools.initRepeat(_Ind, lambda: None, 0)
    p1.history_index = parent1.history_index
    p2.history_index = parent2.history_index

    @history.decorator
    def _op(a, b):
        return a, b

    child1, _ = _op(p1, p2)
    return child1


def _new_root(history):
    ind = _Ind()
    history.update([ind])
    return ind


def test_history_get_genealogy_diamond_dag_preserves_shallow_ancestors():
    history = tools.History()
    n1 = _new_root(history)          # idx 1, parents ()
    n2 = _mate(history, n1, n1)      # idx 2, parents (1, 1)
    n3 = _mate(history, n2, n1)      # idx 4, parents (2, 1)
    # n4 has parents (4, 2): n2 is reached at depth 2 via n3,
    # while n5 also has n2 as a direct parent at depth 1.
    n4 = _mate(history, n3, n2)      # idx 6, parents (4, 2)
    n5 = _mate(history, n4, n2)      # idx 8, parents (6, 2)

    gtree_d2 = history.getGenealogy(n5, max_depth=2)
    assert n5.history_index in gtree_d2
    assert n4.history_index in gtree_d2
    assert n2.history_index in gtree_d2
    assert n3.history_index not in gtree_d2
    assert n1.history_index not in gtree_d2
    assert gtree_d2[n5.history_index] == (n4.history_index, n2.history_index)
    assert gtree_d2[n2.history_index] == (n1.history_index, n1.history_index)

    gtree_d3 = history.getGenealogy(n5, max_depth=3)
    assert set(gtree_d3.keys()) == {
        n5.history_index,
        n4.history_index,
        n2.history_index,
        n3.history_index,
        n1.history_index,
    }


def test_history_get_genealogy_deep_shared_branch_does_not_hide_shallow_parent():
    history = tools.History()
    root = _new_root(history)

    a1 = _mate(history, root, root)
    a2 = _mate(history, a1, root)
    a3 = _mate(history, a2, root)
    a4 = _mate(history, a3, root)

    # child has parents (a4, a1): a1 is at depth 3 via a4 (beyond max_depth=2)
    # and also a direct parent at depth 1.
    child = _mate(history, a4, a1)

    gtree = history.getGenealogy(child, max_depth=2)
    assert set(gtree.keys()) == {
        child.history_index,
        a4.history_index,
        a1.history_index,
    }
    assert a2.history_index not in gtree
    assert a3.history_index not in gtree


def test_history_get_genealogy_unlimited_and_zero_depth():
    history = tools.History()
    n1 = _new_root(history)
    n2 = _mate(history, n1, n1)
    n3 = _mate(history, n2, n1)

    assert history.getGenealogy(n3, max_depth=0) == {}
    full = history.getGenealogy(n3)
    assert set(full.keys()) == {
        n1.history_index,
        n2.history_index,
        n3.history_index,
    }
    assert full[n1.history_index] == ()
