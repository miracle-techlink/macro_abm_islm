# PowerShell helper script to run the three core experimental configurations
# (Phase 1/2/3) in sequence.
#
# Usage (from project root, after activating the virtual environment):
#   . .venv/Scripts/Activate.ps1   # 如已激活可略过
#   .\run_all_phases.ps1

Write-Host "=============================="
Write-Host "Running Phase 1: households + government (configuration A)" -ForegroundColor Cyan
Write-Host "=============================="
python -m experiments.phase1_households_gov

Write-Host "=============================="
Write-Host "Running Phase 2: households + firms (configuration B)" -ForegroundColor Cyan
Write-Host "=============================="
python -m experiments.phase2_real_economy

Write-Host "=============================="
Write-Host "Running Phase 3: full model (configuration C)" -ForegroundColor Cyan
Write-Host "=============================="
python -m experiments.phase3_full_model

Write-Host "All three phases completed." -ForegroundColor Green
