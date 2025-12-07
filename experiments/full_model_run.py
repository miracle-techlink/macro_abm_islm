import matplotlib.pyplot as plt
from pathlib import Path

from model import MacroModel
from analysis.visualization import ABMVisualizer


class FullMacroModel:
    """Wrapper for running full three-sector macro model experiments (skeleton)."""

    def __init__(self, config: dict):
        self.config = config
        self.model = None
        self.setup_model()

    def setup_model(self) -> None:
        self.model = MacroModel(
            n_households=self.config.get("n_households", 1000),
            n_firms=self.config.get("n_firms", 0),
            n_banks=self.config.get("n_banks", 0),
            network_type=self.config.get("network_type", "small_world"),
            enable_monetary=self.config.get("enable_monetary", False),
            seed=self.config.get("seed", 42),
        )

    def run_simulation(self, steps: int) -> None:
        self.model.run_model(steps)

    def get_results(self):
        return self.model.datacollector.get_model_vars_dataframe()

    # Example fiscal policy experiment
    def run_fiscal_experiment(self, delta_g: float = 5.0, burn_in: int = 100, post_shock: int = 100):
        # Baseline
        self.setup_model()
        self.run_simulation(burn_in)
        baseline_results = self.get_results().copy()

        # Shock
        self.model.government.fiscal_shock(delta_g)
        self.run_simulation(post_shock)
        shocked_results = self.get_results().copy()

        return baseline_results, shocked_results


def demo_full_model():
    config = {
        "n_households": 1000,
        "n_firms": 100,
        "n_banks": 3,
        "network_type": "small_world",
        "enable_monetary": True,
        "seed": 42,
    }

    wrapper = FullMacroModel(config)
    baseline, shocked = wrapper.run_fiscal_experiment(
        delta_g=5.0, burn_in=100, post_shock=100
    )

    # Ensure output directory for Phase 3 exists
    out_dir = Path("results") / "phase3"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Save time series data: baseline and shocked paths
    baseline_path = out_dir / "phase3_baseline_timeseries.csv"
    shocked_path = out_dir / "phase3_shocked_timeseries.csv"
    baseline.to_csv(baseline_path, index=True)
    shocked.to_csv(shocked_path, index=True)

    fig = ABMVisualizer.plot_macro_dynamics(shocked, shock_point=100)
    fig_path = out_dir / "full_model_fiscal.png"
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.show()

    # ------------------------------------------------------------------
    # Simple Markdown report summarising Phase 3 results
    # ------------------------------------------------------------------
    # Use last 20 observations of each series as proxy for (old/new) steady states
    base_gdp_last20 = float(baseline["GDP"].iloc[-20:].mean())
    shock_gdp_last20 = float(shocked["GDP"].iloc[-20:].mean())
    delta_gdp = shock_gdp_last20 - base_gdp_last20
    delta_g = 5.0
    approx_multiplier = delta_gdp / delta_g if delta_g != 0 else float("nan")

    # Use column means for policy rate and Gini if available
    base_pr = (
        float(baseline["Policy_Rate"].mean())
        if "Policy_Rate" in baseline.columns
        else float("nan")
    )
    shock_pr = (
        float(shocked["Policy_Rate"].mean())
        if "Policy_Rate" in shocked.columns
        else float("nan")
    )

    base_gini = (
        float(baseline["Gini"].mean()) if "Gini" in baseline.columns else float("nan")
    )
    shock_gini = (
        float(shocked["Gini"].mean()) if "Gini" in shocked.columns else float("nan")
    )

    report_path = out_dir / "phase3_full_report.md"
    with report_path.open("w", encoding="utf-8") as f:
        f.write("# Phase 3 实验结果报告（完整三部门模型）\n\n")
        f.write(
            "本报告汇总了 Phase 3 配置（家庭 + 企业 + 银行 + 央行，利率由泰勒规则内生）下，"
            "财政支出冲击实验的主要结果。\n\n"
        )

        f.write("## 1. 实验设定\n\n")
        f.write("- 家庭数量：1000\n")
        f.write("- 企业数量：100\n")
        f.write("- 商业银行数量：3\n")
        f.write("- 央行：启用泰勒规则设定政策利率 r(t)\n")
        f.write("- 网络结构：small_world（家庭 + 企业）\n")
        f.write("- 冲击：在达到稳态附近后，对政府支出施加一次 ΔG = 5.0 的正向冲击\n\n")

        f.write("## 2. 关键统计量（稳态近似）\n\n")
        f.write(f"- 冲击前稳态 GDP（baseline，末 20 期均值）：{base_gdp_last20:.2f}\n")
        f.write(f"- 冲击后稳态 GDP（shocked，末 20 期均值）：{shock_gdp_last20:.2f}\n")
        f.write(f"- 经验财政乘数（ΔY/ΔG）：{approx_multiplier:.3f}\n")
        f.write(f"- 冲击前平均政策利率：{base_pr:.3f}，冲击后：{shock_pr:.3f}\n")
        f.write(f"- 冲击前平均基尼系数：{base_gini:.3f}，冲击后：{shock_gini:.3f}\n\n")

        f.write("## 3. 结果文件\n\n")
        f.write("- 完整时间序列图（GDP、C、I、财政变量、不平等、政策利率 等）："
                "`full_model_fiscal.png`\n")
        f.write(
            "- 冲击前（baseline）时间序列数据：`phase3_baseline_timeseries.csv`\n"
        )
        f.write(
            "- 冲击后（shocked）时间序列数据：`phase3_shocked_timeseries.csv`\n\n"
        )

        f.write(
            "你可以基于上述图表与数据，分析在存在利率与银行部门的完整 IS-LM/泰勒规则框架下，"
            "财政扩张如何通过利率渠道、投资渠道和不平等渠道产生放大或挤出效应，"
            "并将其与 Phase 1/2 的结果进行系统比较。\n"
        )


if __name__ == "__main__":
    demo_full_model()
