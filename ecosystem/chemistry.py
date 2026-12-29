"""Molecules and the enzymes that rebuild them.

A molecule is a ring with three sites. Each site is empty (0) or carries a group (1),
which gives eight structures, numbered by their bits:  7 = 111 is what the vents release.
An enzyme attaches or removes ONE specific group on ONE specific structure. Turning the
vent toxin into food therefore takes a chain of enzymes, each a separate invention:

    111 (toxic) -> 101 (harmless, rich) -> 001 -> 000 (spent)

Removing the wrong group first gives 110, which is more poisonous than the original.
Reactions that release energy feed the cell. The reverse ones cost the same energy, so
no cycle can create energy. Whatever is left leaks back into the water, for anyone to use.
"""
import numpy as np

N_MOL, N_SITES = 8, 3
VENT = 7
NAMES = [format(m, "03b") for m in range(N_MOL)]
#                   000  001  010  011  100  101  110  111
ENERGY = np.array([0.0, 4.0, 3.0, 8.0, 5.0, 8.0, 10., 12.], np.float32)
TOXICITY = np.array([0.0, 0.0, 0.0, 0.3, 0.2, 0.0, 1.6, 1.0], np.float32)
PARTNER = np.array([[m ^ (1 << b) for b in range(N_SITES)] for m in range(N_MOL)])
RELEASED = ENERGY[:, None] - ENERGY[PARTNER]        # energy gained by reaction [m, site]


def metabolise(inside: np.ndarray, enzymes: np.ndarray, rounds: int = 3):
    """Pass molecules [n, 8] through enzymes [n, 8, 3]. Returns (molecules left, energy)."""
    total = enzymes.sum(2, keepdims=True)
    share = enzymes / np.maximum(total, 1)          # a molecule can only be used once a round
    energy = np.zeros(len(inside), np.float32)
    for _ in range(rounds):
        used = inside[:, :, None] * share
        energy += (used * RELEASED).sum((1, 2))
        inside = inside - used.sum(2)
        for site in range(N_SITES):
            inside = inside + used[:, PARTNER[:, site], site]
    return inside, energy
