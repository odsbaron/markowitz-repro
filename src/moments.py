"""Normalized exponentially weighted second moment in Boyd et al., §5.1."""

import numpy as np


def second_moments(returns, half_life=125):
    """Yield (date, M_t) through t, starting with the first observed return."""
    if not np.isfinite(half_life) or half_life <= 0:
        raise ValueError("half_life must be finite and positive")
    if not returns.index.is_monotonic_increasing or not returns.index.is_unique:
        raise ValueError("Expected strictly increasing dates")
    decay = 2 ** (-1 / half_life)
    total = np.zeros((returns.shape[1], returns.shape[1]))
    mass = 0.0
    for date, row in zip(returns.index, returns.to_numpy(), strict=True):
        if not np.isfinite(row).all():
            raise ValueError(f"Missing or nonfinite return on {date}")
        total *= decay
        total += np.outer(row, row)
        mass = decay * mass + 1
        yield date, total / mass
