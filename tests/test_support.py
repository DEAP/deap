from deap import base, creator, tools


def test_hall_of_fame_of_size_zero_stays_empty():
    creator.create("FitnessHof", base.Fitness, weights=(1.0,))
    creator.create("IndividualHof", list, fitness=creator.FitnessHof)
    individual = creator.IndividualHof([1.0])
    individual.fitness.values = (1.0,)

    hall = tools.HallOfFame(0)
    hall.update([individual])

    assert len(hall) == 0
