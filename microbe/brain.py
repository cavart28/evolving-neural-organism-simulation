"""Genomes and the recurrent neural network they encode.

A genome is a flat vector of weights:  sensors+bias -> hidden,
hidden(previous step) -> hidden (a short-term memory), hidden+bias -> motors.
"""
import numpy as np

SENSORS = [
    "food level", "food left-right", "food change",
    "toxin level", "toxin left-right",
    "predator level", "predator left-right",
    "light level", "light left-right",
    "sugar level", "sugar left-right",
    "water spin", "own energy",
]
MOTORS = ["thrust", "turn"]
SENSOR_GROUPS = {
    "Food scent": [0, 1, 2], "Toxin": [3, 4], "Predator scent": [5, 6],
    "Light": [7, 8], "Sugar scent": [9, 10], "Water spin": [11], "Own energy": [12],
}
N_IN, N_OUT = len(SENSORS), len(MOTORS)


def genome_length(n_hidden: int) -> int:
    return n_hidden * (N_IN + 1) + n_hidden**2 + N_OUT * (n_hidden + 1)


def random_genomes(rng: np.random.Generator, n: int, n_hidden: int) -> np.ndarray:
    return rng.normal(0, 0.7, (n, genome_length(n_hidden))).astype(np.float32)


def mutate(rng: np.random.Generator, genomes: np.ndarray, rate: float, sd: float) -> np.ndarray:
    """Return copies in which a random subset of weights is slightly changed."""
    hit = rng.random(genomes.shape) < rate
    noise = rng.normal(0, sd, genomes.shape)
    return (genomes + hit * noise).astype(np.float32)


def think(genomes: np.ndarray, sensors: np.ndarray, hidden: np.ndarray):
    """Run every brain once. Returns (new hidden state, motors), all in [-1, 1]."""
    n, h = hidden.shape
    a = h * (N_IN + 1)
    b = a + h * h
    w_in = genomes[:, :a].reshape(n, h, N_IN + 1)
    w_rec = genomes[:, a:b].reshape(n, h, h)
    w_out = genomes[:, b:].reshape(n, N_OUT, h + 1)
    drive = (w_in[:, :, :-1] @ sensors[:, :, None])[:, :, 0] + w_in[:, :, -1]
    drive += (w_rec @ hidden[:, :, None])[:, :, 0]
    new_hidden = np.tanh(drive)
    motors = np.tanh((w_out[:, :, :-1] @ new_hidden[:, :, None])[:, :, 0] + w_out[:, :, -1])
    return new_hidden, motors
