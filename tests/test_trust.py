"""The gene for how loudly learning speaks."""
from dataclasses import replace
from pathlib import Path

import numpy as np

from ecosystem.config import EcoConfig
from ecosystem.experiment import CONDITIONS, QUICK, _keep
from ecosystem.genome import Genomes, mutate, random_genomes
from ecosystem.world import SPECIES, World

CFG = replace(EcoConfig(), **CONDITIONS[QUICK + ", plastic, smelling poisons"])


def test_trust_is_inherited_and_changes_only_when_asked():
    rng, every = np.random.default_rng(0), np.arange(400)
    parents = random_genomes(rng, 400, CFG, hunter=True)
    parents.trust[:] = 3
    assert np.all(mutate(rng, parents[every], CFG).trust == 3)
    change = np.log(mutate(rng, parents[every], replace(CFG, trust_sd=0.15)).trust / 3)
    assert abs(change.mean()) < 0.03 and 0.12 < change.std() < 0.18


def test_trust_makes_learning_louder_only_where_it_works():
    pulls = {}
    for works in (True, False):
        world = World(replace(CFG, trust_sd=0.15, trust_works=works), 1)
        i = np.flatnonzero(world.alive)
        world.genes.trust[i] = 2
        pulls[works] = world._loud(i) * np.ones(len(i))
    assert np.allclose(pulls[True], 2 * CFG.plastic) and np.allclose(pulls[False], CFG.plastic)


def test_files_from_before_the_gene_can_be_read(tmp_path: Path):
    g = random_genomes(np.random.default_rng(0), 5, CFG, hunter=True)
    _keep(tmp_path / "new.npz", [g, g])
    with np.load(tmp_path / "new.npz") as f:
        np.savez(tmp_path / "old.npz", **{k: f[k] for k in f if not k.endswith("trust")})
    with np.load(tmp_path / "old.npz") as f:
        for s in SPECIES:
            old = Genomes.of(f, s)
            assert np.all(old.trust == 1) and np.array_equal(old.w_in, g.w_in)
