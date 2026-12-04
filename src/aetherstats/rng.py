import numpy as np

from .errors import require

STAGES = {"sample": 1, "monte_carlo": 2, "bootstrap": 3, "permutation": 4, "sweep": 5}


def generator(seed, stage="sample", replicate=0):
    require(type(seed) is int and 0 <= seed < 2**64, "Seed must be uint64", field="seed")
    require(stage in STAGES, "Unknown random stream")
    require(type(replicate) is int and 0 <= replicate < 2**32, "Replicate must be uint32")
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(
        seed, spawn_key=(STAGES[stage], replicate))))
