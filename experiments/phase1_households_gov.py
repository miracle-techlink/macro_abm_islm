"""Phase 1 configuration: heterogeneous households + government only.

This script is a thin wrapper around the existing `phase1_demo` defined in
`main.py`, so that the three Phases used in the paper (A/B/C) correspond to
three explicit experiment entry points under `experiments/`.
"""

from __future__ import annotations

from main import phase1_demo


def run_phase1() -> None:
    """Run Phase 1 (configuration A) demo: households + government.

    - N > 0 households on a social network
    - No firms (I(t) ≡ 0)
    - No banks or central bank
    - Fiscal shock on G and multiplier analysis
    """

    phase1_demo()


if __name__ == "__main__":  # pragma: no cover
    run_phase1()
