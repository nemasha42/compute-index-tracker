import numpy as np

from cit_replica.rules import (
    best_weights,
    correlation,
    index,
    planted_weights,
    step_changes,
)


def test_oracle_recovers_a_rule_with_providers_joining() -> None:
    rng = np.random.default_rng(2)
    values = np.exp(np.cumsum(rng.normal(0, 0.02, (120, 8)), axis=0))
    present = np.ones_like(values)
    present[:60, 6:] = 0
    values *= present
    steps = (np.arange(119), np.arange(1, 120))
    y = step_changes(index(planted_weights(8, rng), values, present), steps)
    found = best_weights(values, present, steps, y, rng)
    assert correlation(found, values, present, steps, y) > 0.99
    assert found.max() <= 0.21
