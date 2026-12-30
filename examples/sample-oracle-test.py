#!/usr/bin/env python3
"""Example P3 Oracle-First Contract Test (conservation law + idempotency).

Demonstrates testing a non-trivial money-splitting function using independent
mathematical invariants instead of mirroring the implementation logic.
"""

from __future__ import annotations

import random
import unittest


def split_minor_units(total_cents: int, weights: list[int]) -> list[int]:
    """Split integer minor units proportionally with largest-remainder rounding."""
    if total_cents < 0:
        raise ValueError("total_cents must be non-negative")
    if not weights or any(w <= 0 for w in weights):
        raise ValueError("weights must be non-empty positive integers")

    weight_sum = sum(weights)
    raw = [total_cents * w for w in weights]
    floors = [r // weight_sum for r in raw]
    remainder = total_cents - sum(floors)

    order = sorted(range(len(weights)), key=lambda i: (-(raw[i] % weight_sum), i))
    for i in order[:remainder]:
        floors[i] += 1
    return floors


class TestSplitOracle(unittest.TestCase):
    def test_conservation_and_non_negativity(self) -> None:
        rng = random.Random(42)
        for _ in range(200):
            total = rng.randint(0, 100_000)
            weights = [rng.randint(1, 50) for _ in range(rng.randint(1, 8))]
            shares = split_minor_units(total, weights)

            # Conservation law: sum(out) == sum(in)
            self.assertEqual(sum(shares), total)
            # Non-negative minor units
            self.assertTrue(all(s >= 0 for s in shares))
            # Exact-bound property: each share is within 1 cent of true ratio
            weight_sum = sum(weights)
            for s, w in zip(shares, weights):
                exact = (total * w) / weight_sum
                self.assertLessEqual(abs(s - exact), 1.0 + 1e-9)

    def test_equal_weights_spread_at_most_one_cent(self) -> None:
        for total in (1, 2, 100, 101, 999):
            shares = split_minor_units(total, [1, 1, 1])
            self.assertEqual(sum(shares), total)
            self.assertLessEqual(max(shares) - min(shares), 1)

    def test_scaling_invariance_for_weights(self) -> None:
        self.assertEqual(
            split_minor_units(10_000, [1, 2, 3]),
            split_minor_units(10_000, [10, 20, 30]),
        )


if __name__ == "__main__":
    unittest.main()
