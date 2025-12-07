"""Phase 3 configuration: full three-sector macro model (households, firms,
commercial banks, and central bank).

This is a thin wrapper around the existing FullMacroModel demo, so that the
entry point name matches the "Phase 3 / configuration C" terminology used in
the paper.
"""

from __future__ import annotations

from experiments.full_model_run import FullMacroModel, demo_full_model


def run_phase3() -> None:
    """Run Phase 3 (configuration C) fiscal experiment demo.

    The underlying logic is implemented in `experiments.full_model_run`.
    """

    demo_full_model()


if __name__ == "__main__":  # pragma: no cover
    run_phase3()
