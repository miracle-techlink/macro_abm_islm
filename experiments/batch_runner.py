import itertools
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from model import MacroModel


class BatchExperimentRunner:
    """Simple batch runner for parameter sweeps (skeleton)."""

    def __init__(self, output_dir: str = "results") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def run_parameter_sweep(self, param_grid: dict, n_runs: int = 5, steps_per_run: int = 200) -> pd.DataFrame:
        all_results = []

        param_names = list(param_grid.keys())
        param_values = list(param_grid.values())
        param_combinations = list(itertools.product(*param_values))

        print(f"Running {len(param_combinations)} combinations, {n_runs} runs each")

        for combo in tqdm(param_combinations, desc="Param combos"):
            params = dict(zip(param_names, combo))
            for run in range(n_runs):
                model = MacroModel(**params, seed=run)
                model.run_model(steps_per_run)
                df = model.datacollector.get_model_vars_dataframe()
                steady = df.iloc[-50:].mean().to_dict()
                steady.update(params)
                steady["run"] = run
                all_results.append(steady)

        results_df = pd.DataFrame(all_results)
        results_path = self.output_dir / "parameter_sweep.csv"
        results_df.to_csv(results_path, index=False)
        return results_df
