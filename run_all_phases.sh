#!/usr/bin/env bash

# Simple helper script to run the three core experimental configurations
# described in the paper (Phase 1/2/3).
#
# Usage:
#   bash run_all_phases.sh
#
# Each phase will produce its own PNG output file under the project root:
#   - phase1_results.png
#   - phase2_results.png
#   - full_model_fiscal.png (Phase 3)

set -euo pipefail

echo "=============================="
echo "Running Phase 1: households + government (configuration A)"
echo "=============================="
python -m experiments.phase1_households_gov

echo "=============================="
echo "Running Phase 2: households + firms (configuration B)"
echo "=============================="
python -m experiments.phase2_real_economy

echo "=============================="
echo "Running Phase 3: full model (configuration C)"
echo "=============================="
python -m experiments.phase3_full_model

echo "All three phases completed."
