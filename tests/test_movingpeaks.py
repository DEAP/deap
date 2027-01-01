import random

from deap.benchmarks import movingpeaks


def test_movingpeaks_init_with_pfunc_sequence():
    pfuncs = [movingpeaks.cone, movingpeaks.function1]
    mp1 = movingpeaks.MovingPeaks(
        dim=2, random=random.Random(42), pfunc=pfuncs, npeaks=5
    )
    mp2 = movingpeaks.MovingPeaks(
        dim=2, random=random.Random(42), pfunc=pfuncs, npeaks=5
    )

    assert len(mp1.peaks_function) == 5
    assert all(fn in pfuncs for fn in mp1.peaks_function)
    assert mp1.peaks_function == mp2.peaks_function
    assert mp1.peaks_position == mp2.peaks_position

    # Also test len(pfunc) > npeaks (sampling without replacement).
    many_pfuncs = [
        movingpeaks.cone,
        movingpeaks.function1,
        movingpeaks.sphere,
        lambda ind, pos, h, w: h,
    ]
    mp3 = movingpeaks.MovingPeaks(
        dim=2, random=random.Random(42), pfunc=many_pfuncs, npeaks=2
    )
    assert len(mp3.peaks_function) == 2
    assert len(set(mp3.peaks_function)) == 2


def test_movingpeaks_init_copies_pfunc_sequence_for_fluctuating_peaks():
    pfuncs = (movingpeaks.cone, movingpeaks.function1)
    mp = movingpeaks.MovingPeaks(
        dim=2,
        random=random.Random(7),
        pfunc=pfuncs,
        npeaks=[1, 2, 3],
        number_severity=1.0,
    )

    assert isinstance(mp.peaks_function, list)
    assert mp.peaks_function is not pfuncs
    for _ in range(20):
        mp.changePeaks()
        assert 1 <= len(mp.peaks_function) <= 3


def test_movingpeaks_non_positive_uniform_height_and_width():
    rnd = random.Random(99)
    mp_neg = movingpeaks.MovingPeaks(
        dim=2,
        random=rnd,
        npeaks=5,
        min_height=30.0,
        max_height=70.0,
        uniform_height=-1.0,
        min_width=1.0,
        max_width=12.0,
        uniform_width=-2.0,
    )

    assert len(set(mp_neg.peaks_height)) > 1
    assert all(30.0 <= h <= 70.0 for h in mp_neg.peaks_height)
    assert len(set(mp_neg.peaks_width)) > 1
    assert all(1.0 <= w <= 12.0 for w in mp_neg.peaks_width)

    mp_pos = movingpeaks.MovingPeaks(
        dim=2,
        random=random.Random(99),
        npeaks=5,
        uniform_height=50.0,
        uniform_width=0.1,
    )
    assert mp_pos.peaks_height == [50.0] * 5
    assert mp_pos.peaks_width == [0.1] * 5
