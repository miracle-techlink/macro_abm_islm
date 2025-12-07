import matplotlib.pyplot as plt
from pathlib import Path

from model import MacroModel


def phase1_demo():
    print("=" * 60)
    print("Phase 1: Macro ABM with households + government")
    print("=" * 60)

    # 1. Initialise model
    model = MacroModel(n_households=500, network_type="small_world", seed=42)

    # 2. Run baseline to (approx.) steady state
    print("\n[Phase1] Running baseline (100 steps)...")
    model.run_model(n_steps=100)

    # 3. Apply fiscal shock
    print("\n[Phase1] Apply fiscal shock ΔG = 5.0 ...")
    model.government.fiscal_shock(delta_g=5.0)

    # 4. Run after shock
    print("\n[Phase1] Run post-shock dynamics (50 steps)...")
    model.run_model(n_steps=50)

    # 5. Collect and plot results
    print("\n[Phase1] Plotting results ...")
    results = model.datacollector.get_model_vars_dataframe()

    # Ensure output directory for Phase 1 exists
    out_dir = Path("results") / "phase1"
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    axes[0, 0].plot(results.index, results["GDP"], "b-", linewidth=2)
    axes[0, 0].axvline(x=100, color="r", linestyle="--", alpha=0.5, label="Fiscal shock")
    axes[0, 0].set_xlabel("Step")
    axes[0, 0].set_ylabel("GDP")
    axes[0, 0].set_title("GDP dynamics")
    axes[0, 0].legend()
    axes[0, 0].grid(alpha=0.3)

    axes[0, 1].plot(results.index, results["Consumption"], "g-", linewidth=2)
    axes[0, 1].axvline(x=100, color="r", linestyle="--", alpha=0.5)
    axes[0, 1].set_xlabel("Step")
    axes[0, 1].set_ylabel("Consumption")
    axes[0, 1].set_title("Consumption dynamics")
    axes[0, 1].grid(alpha=0.3)

    axes[1, 0].plot(results.index, results["Gov_Spending"], "r-", label="G")
    axes[1, 0].plot(results.index, results["Tax_Revenue"], "b-", label="Tax")
    axes[1, 0].set_xlabel("Step")
    axes[1, 0].set_ylabel("Value")
    axes[1, 0].set_title("Government budget")
    axes[1, 0].legend()
    axes[1, 0].grid(alpha=0.3)

    axes[1, 1].plot(results.index, results["Gini"], color="purple", linewidth=2)
    axes[1, 1].axvline(x=100, color="r", linestyle="--", alpha=0.5)
    axes[1, 1].set_xlabel("Step")
    axes[1, 1].set_ylabel("Gini")
    axes[1, 1].set_title("Income inequality")
    axes[1, 1].grid(alpha=0.3)

    plt.tight_layout()
    fig_path = out_dir / "phase1_results.png"
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.show()

    # Fiscal multiplier
    pre_shock_gdp = results["GDP"].iloc[90:100].mean()
    post_shock_gdp = results["GDP"].iloc[140:150].mean()
    multiplier = (post_shock_gdp - pre_shock_gdp) / 5.0

    print("\n" + "=" * 60)
    print("Fiscal multiplier analysis:")
    print(f"  Pre-shock steady GDP: {pre_shock_gdp:.2f}")
    print(f"  Post-shock steady GDP: {post_shock_gdp:.2f}")
    print(f"  ΔG: 5.0")
    print(f"  Observed multiplier: {multiplier:.3f}")

    avg_mpc = model.calc_avg_mpc()
    theoretical_multiplier = 1.0 / (1.0 - avg_mpc)
    print(f"  Avg MPC: {avg_mpc:.3f}")
    print(f"  Theoretical multiplier (1/(1-MPC)): {theoretical_multiplier:.3f}")
    print("=" * 60)

    # Save full time series for later comparison
    csv_path = out_dir / "phase1_timeseries.csv"
    results.to_csv(csv_path, index=True)

    # Save a simple Markdown report that summarises Phase 1 results
    report_path = out_dir / "phase1_full_report.md"
    with report_path.open("w", encoding="utf-8") as f:
        f.write("# Phase 1 实验结果报告（家庭 + 政府）\n\n")
        f.write(
            "本报告汇总了 Phase 1 配置（异质家庭 + 政府，Y = C + G）下，"
            "财政支出冲击实验的主要结果。\n\n"
        )

        f.write("## 1. 实验设定\n\n")
        f.write("- 家庭数量：500\n")
        f.write("- 企业：未启用（I(t) ≡ 0）\n")
        f.write("- 银行与央行：未启用（无利率渠道）\n")
        f.write("- 网络结构：small_world\n")
        f.write("- 冲击：在第 100 期对政府支出施加一次 ΔG = 5.0 的正向冲击\n\n")

        f.write("## 2. 关键统计量\n\n")
        f.write(f"- 冲击前稳态 GDP（第 90–99 期均值）：{pre_shock_gdp:.2f}\n")
        f.write(f"- 冲击后稳态 GDP（第 140–149 期均值）：{post_shock_gdp:.2f}\n")
        f.write(f"- 经验财政乘数（ΔY/ΔG）：{multiplier:.3f}\n")
        f.write(f"- 平均 MPC：{avg_mpc:.3f}\n")
        f.write(f"- 理论乘数 1/(1-MPC)：{theoretical_multiplier:.3f}\n\n")

        f.write("## 3. 结果文件\n\n")
        f.write(
            "- 时间序列图（GDP、消费、财政变量、不平等）："
            "`phase1_results.png`\n"
        )
        f.write(
            "- 完整时间序列数据（包含 GDP/Consumption/Gini 等）："
            "`phase1_timeseries.csv`\n\n"
        )

        f.write(
            "你可以基于上述图表与数据，对财政冲击的动态路径、不平等演化以及"
            "经验乘数与理论乘数之间的差异进行更深入的分析。\n"
        )

    return model, results


if __name__ == "__main__":
    phase1_demo()
