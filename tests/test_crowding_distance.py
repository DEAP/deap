import math
import sys
import unittest

import numpy

from deap import base, tools


class MinimizeTwoObjectives(base.Fitness):
    weights = (-1.0, -1.0)


class Individual:
    def __init__(self, values):
        self.fitness = MinimizeTwoObjectives(values)


class TestCrowdingDistance(unittest.TestCase):
    def check_selection(self, first_objective):
        for nd in ("standard", "log"):
            with self.subTest(nd=nd):
                population = [
                    Individual((value, 3 - index))
                    for index, value in enumerate(first_objective)
                ]

                with numpy.errstate(over="raise", invalid="raise"):
                    selected = tools.selNSGA2(population, 3, nd=nd)

                self.assertCountEqual(
                    selected, [population[0], population[2], population[3]]
                )
                self.assertEqual(population[0].fitness.crowding_dist, math.inf)
                self.assertEqual(population[3].fitness.crowding_dist, math.inf)
                self.assertAlmostEqual(
                    population[1].fitness.crowding_dist, 1 / 8 + 1 / 3
                )
                self.assertAlmostEqual(
                    population[2].fitness.crowding_dist, 7 / 16 + 1 / 3
                )

    def test_finite_objective_span_overflows(self):
        largest = sys.float_info.max
        self.check_selection((-largest, -0.75 * largest, -0.5 * largest, largest))

    def test_finite_objective_span_overflows_with_numpy_scalars(self):
        largest = sys.float_info.max
        self.check_selection(numpy.array([-1.0, -0.75, -0.5, 1.0]) * largest)

    def test_finite_span_times_number_of_objectives_overflows(self):
        largest = sys.float_info.max
        self.check_selection((0.0, 0.125 * largest, 0.25 * largest, largest))

    def test_ordinary_objective_span(self):
        self.check_selection((-1.0, -0.75, -0.5, 1.0))
