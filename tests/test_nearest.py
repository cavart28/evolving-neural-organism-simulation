"""The fast search for the nearest rival finds the same as looking at every pair."""
import numpy as np

from ecosystem.world import nearest


def test_nearest_on_a_wrapped_square():
    rng = np.random.default_rng(3)
    for n, m in ((1, 1), (700, 90), (40, 300), (257, 1)):
        a, b = (rng.uniform(0, 50, (k, 2)).astype(np.float32) for k in (n, m))
        gap = (b[None] - a[:, None] + 25) % 50 - 25
        far = np.hypot(gap[..., 0], gap[..., 1])
        for_a, for_b = nearest(a, b, 50.0)
        assert np.allclose(far[np.arange(n), for_a], far.min(1), atol=1e-4)
        assert np.allclose(far[for_b, np.arange(m)], far.min(0), atol=1e-4)
