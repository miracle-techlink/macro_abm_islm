"""Phase 2 configuration: heterogeneous households + firms (real economy).

This configuration corresponds to Section 3.6 configuration B in the paper:

- Heterogeneous households with social-network-based consumption
- A positive number of firms with investment and capital accumulation
- No commercial banks, no central bank (interest rate is exogenous)
- Government with fixed tax rate and government spending, used for fiscal
  experiments (e.g. a ΔG shock around a quasi-steady state).
"""

from __future__ import annotations

import matplotlib.pyplot as plt
from pathlib import Path

from model import MacroModel


def phase2_demo(
    n_households: int = 500,
    n_firms: int = 50,
    steps_baseline: int = 100,
    steps_post_shock: int = 50,
    delta_g: float = 5.0,
    seed: int = 42,
) -> tuple[MacroModel, "object"]:
    """Run a simple Phase 2 demo with a fiscal shock.

    The sequence mirrors Phase 1:
    1. Initialise a MacroModel with households + firms only
    2. Run to an approximate steady state
    3. Apply a government spending shock ΔG
    4. Run the post-shock dynamics
    5. Plot GDP, Consumption, Investment and government variables
    """

    print("=" * 60)
    print("Phase 2: Macro ABM with households + firms (real economy, no banks/CB)")
    print("=" * 60)

    # 1. Initialise model
    model = MacroModel(
        n_households=n_households,
        n_firms=n_firms,
        n_banks=0,
        network_type="small_world",
        enable_monetary=False,
        seed=seed,
    )

    # 2. Baseline run
    print("\n[Phase2] Running baseline ({} steps)...".format(steps_baseline))
    model.run_model(n_steps=steps_baseline)

    # 3. Fiscal shock
    print("\n[Phase2] Apply fiscal shock ΔG = {:.2f} ...".format(delta_g))
    model.government.fiscal_shock(delta_g=delta_g)

    # 4. Post-shock run
    print("\n[Phase2] Run post-shock dynamics ({} steps)...".format(steps_post_shock))
    model.run_model(n_steps=steps_post_shock)

    # 5. Collect and plot
    print("\n[Phase2] Plotting results ...")
    results = model.datacollector.get_model_vars_dataframe()

    # Ensure output directory for Phase 2 exists
    out_dir = Path("results") / "phase2"
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    shock_step = steps_baseline

    axes[0, 0].plot(results.index, results["GDP"], "b-", linewidth=2)
    axes[0, 0].axvline(x=shock_step, color="r", linestyle="--", alpha=0.5, label="Fiscal shock")
    axes[0, 0].set_xlabel("Step")
    axes[0, 0].set_ylabel("GDP")
    axes[0, 0].set_title("GDP dynamics")
    axes[0, 0].legend()
    axes[0, 0].grid(alpha=0.3)

    axes[0, 1].plot(results.index, results["Consumption"], "g-", linewidth=2, label="C")
    axes[0, 1].plot(results.index, results["Investment"], "orange", linewidth=2, label="I")
    axes[0, 1].axvline(x=shock_step, color="r", linestyle="--", alpha=0.5)
    axes[0, 1].set_xlabel("Step")
    axes[0, 1].set_ylabel("Flow")
    axes[0, 1].set_title("Consumption and Investment")
    axes[0, 1].legend()
    axes[0, 1].grid(alpha=0.3)

    axes[1, 0].plot(results.index, results["Gov_Spending"], "r-", label="G")
    axes[1, 0].plot(results.index, results["Tax_Revenue"], "b-", label="Tax")
    axes[1, 0].set_xlabel("Step")
    axes[1, 0].set_ylabel("Value")
    axes[1, 0].set_title("Government budget")
    axes[1, 0].legend()
    axes[1, 0].grid(alpha=0.3)

    axes[1, 1].plot(results.index, results["Gini"], color="purple", linewidth=2)
    axes[1, 1].axvline(x=shock_step, color="r", linestyle="--", alpha=0.5)
    axes[1, 1].set_xlabel("Step")
    axes[1, 1].set_ylabel("Gini")
    axes[1, 1].set_title("Income inequality")
    axes[1, 1].grid(alpha=0.3)

    plt.tight_layout()
    fig_path = out_dir / "phase2_results.png"
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.show()

    # Save full time series for later comparison
    csv_path = out_dir / "phase2_timeseries.csv"
    results.to_csv(csv_path, index=True)

    # ------------------------------------------------------------------
    # Simple Markdown report summarising Phase 2 results
    # ------------------------------------------------------------------
    # Pre/post windows aligned with the Phase 1 convention
    pre = results.iloc[steps_baseline - 10 : steps_baseline]
    post = results.iloc[steps_baseline + 40 : steps_baseline + 50]

    mean_gdp_pre = float(pre["GDP"].mean())
    mean_gdp_post = float(post["GDP"].mean())
    delta_gdp = float(mean_gdp_post - mean_gdp_pre)
    delta_g = float(delta_g)
    approx_multiplier = delta_gdp / delta_g if delta_g != 0 else float("nan")

    mean_i_pre = float(pre["Investment"].mean())
    mean_i_post = float(post["Investment"].mean())

    report_path = out_dir / "phase2_full_report.md"
    with report_path.open("w", encoding="utf-8") as f:
        f.write("# Phase 2 实验结果报告（家庭 + 企业）\n\n")
        f.write(
            "本报告汇总了 Phase 2 配置（异质家庭 + 企业，Y = C + I + G，利率外生）下，"
            "财政支出冲击实验的主要结果。\n\n"
        )

        f.write("## 1. 实验设定\n\n")
        f.write(f"- 家庭数量：{n_households}\n")
        f.write(f"- 企业数量：{n_firms}\n")
        f.write("- 商业银行与央行：未启用（无利率内生反应）\n")
        f.write("- 网络结构：small_world（家庭） + Watts-Strogatz（企业）\n")
        f.write(
            f"- 冲击：在第 {steps_baseline} 期对政府支出施加一次 ΔG = {delta_g:.2f} 的正向冲击\n\n"
        )

        f.write("## 2. 关键统计量\n\n")
        f.write(
            f"- 冲击前稳态 GDP（第 {steps_baseline-10}–{steps_baseline-1} 期均值）："
            f"{mean_gdp_pre:.2f}\n"
        )
        f.write(
            f"- 冲击后稳态 GDP（第 {steps_baseline+40}–{steps_baseline+49} 期均值）："
            f"{mean_gdp_post:.2f}\n"
        )
        f.write(f"- 经验财政乘数（ΔY/ΔG）：{approx_multiplier:.3f}\n")
        f.write(
            f"- 冲击前平均投资水平（I）：{mean_i_pre:.2f}，冲击后：{mean_i_post:.2f}\n\n"
        )

        f.write("## 3. 结果文件\n\n")
        f.write(
            "- 时间序列图（GDP、消费、投资、财政变量、不平等）："
            "`phase2_results.png`\n"
        )
        f.write(
            "- 完整时间序列数据（包含 GDP/Consumption/Investment/Gini 等）："
            "`phase2_timeseries.csv`\n\n"
        )

        f.write(
            "你可以基于上述图表与数据，对财政冲击在存在企业投资渠道时的动态路径、"
            "投资对总需求的放大作用，以及与 Phase 1 纯消费乘数机制的差异进行对比分析。\n"
        )

    return model, results


if __name__ == "__main__":  # pragma: no cover
    phase2_demo()
