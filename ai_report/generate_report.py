"""Generate an AI-written comparative report for Phase 1/2/3 experiments.

This script:
- reads the time-series CSV outputs under results/phase1|phase2|phase3
- computes a few basic summary statistics for each phase
- sends a structured prompt to a DeepSeek API endpoint
- saves the returned report as a Markdown file under ai_report/

Security note:
Do NOT hard-code your API key in this file. Instead, set the environment
variable `DEEPSEEK_API_KEY` before running:

  $ set DEEPSEEK_API_KEY=sk-...          # Windows (PowerShell/CMD)
  $ export DEEPSEEK_API_KEY=sk-...       # Linux/macOS

You may also need to set DEEPSEEK_BASE_URL or adjust the endpoint/model
according to the latest DeepSeek API documentation.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import urllib.request
import urllib.error


RESULTS_ROOT = Path("results")


@dataclass
class PhaseSummary:
    name: str
    label: str
    csv_paths: List[Path]
    stats: Dict[str, Any]


# Long-form theoretical / modelling context to provide to the LLM so that
# it understands the economic structure behind the three phases. This text
# is taken from the thesis-style description of the model (heterogeneous
# households, firms, banks, government and central bank; three configs A/B/C).
MODEL_THEORY_CONTEXT = r"""模型构建：异质性主体的行为规则与系统架构
本章节构建了一个基于异质性主体的动态随机宏观经济模型。该模型旨在通过刻画微观主体的异质行为及其在社会网络中的互动，从“过程涌现”的视角重新审视宏观总量的决定机制。模型包含家庭、企业、政府、商业银行和中央银行五类主体，其设计遵循模块化原则，可通过配置实现从简约形式到复杂系统的灵活拓展，从而分离并研究不同经济机制的独立与交互影响。

3.1 家庭部门：异质消费函数与社会网络交互
家庭部门由 N 个异质性家庭构成，其决策核心是一个超越凯恩斯线性假定的广义消费函数。
（1）异质性设定与状态演化
每个家庭 i 被赋予一组异质参数，其核心是边际消费倾向（MPC）：mpc_i ∼ Beta(α=2, β=5)。
家庭 i 在时期 t 的状态由财富存量 W_i(t)、税后收入 Y^d_i(t) 和当期消费 C_i(t) 描述。
（2）社会网络与信息传播
家庭被置于一个社交网络 G_h（如小世界网络）中。令 N_i 为家庭 i 的邻居集合，其规模为 |N_i|。社会学习通过观察邻居上一期的平均消费水平实现：
  C̄_{N_i}(t-1) = (1/|N_i|) * Σ_{j∈N_i} C_j(t-1)。
（3）广义消费决策规则
可支配收入：Y^d_i(t) = (1 - τ) * Y_i(t)，其中 τ 为统一税率，Y_i(t) 为税前收入。
意愿消费：C^*_i(t) = mpc_i * Y^d_i(t) + φ * W_i(t) + λ * C̄_{N_i}(t-1)，其中 φ = 0.03，λ = 0.15。
流动性约束：C_i(t) = min{ C^*_i(t), Y^d_i(t) + κ * W_i(t) }，κ = 0.5。
储蓄与财富更新：S_i(t) = Y^d_i(t) - C_i(t)，W_i(t+1) = W_i(t) + S_i(t)。

3.2 企业部门：资本积累、投资决策与同业效应
企业部门由 M 个异质性企业构成，采用柯布-道格拉斯生产技术：Q_j(t) = A_j(t) * K_j(t)^θ，A_j(t) ∼ N(1, 0.1^2)，θ = 0.3。
投资决策：受资本成本、预期利润及行业网络影响。
  预期利润：E[Π_j(t)] = Q_j(t)。
  同业网络效应：企业被置于商业网络 G_f。投资受到邻居企业上一期平均投资水平 Ī_{N_j}(t-1) 的影响。
  意愿投资：I^*_j(t) = max{ 0, ν * (E[Π_j(t)] - ρ * r(t) * K_j(t)) + γ * Ī_{N_j}(t-1) }，
    其中 ν = 0.1，ρ = 0.2，γ = 0.1。
  内部融资约束：I_j(t) = min{ I^*_j(t), ξ * max(Π_j(t-1), 0) }，ξ = 0.5。
  资本积累：K_j(t+1) = (1-δ) * K_j(t) + I_j(t)，δ = 0.05。

3.3 政策部门：财政与货币规则
财政当局：政府按统一税率 τ 对家庭总收入征税，并进行外生政府购买 G。财政冲击通过外生改变 G 的水平实现。
  总税收：T(t) = τ * Σ_i Y_i(t)，预算赤字：D_g(t) = G(t) - T(t)。
货币当局：央行遵循泰勒规则设定政策利率，以稳定产出与通胀。
  通胀预期：π(t) = π* + ψ * Ŷ(t-1)，其中 π* = 0.02，ψ = 0.5，Ŷ(t) = (Y(t) - Y*)/Y*。
  泰勒规则：r_cb(t) = r* + ω_π (π(t) - π*) + ω_y Ŷ(t-1)，其中 r* = 0.03，ω_π=1.5，ω_y=0.5。
  利率走廊：r(t) = max(0.0, min(0.1, r_cb(t)))，并作为企业投资决策中的利率。

3.4 金融中介：信贷供给框架
商业银行 b 的贷款能力受存款与监管约束限制：
  L^s_b(t) = max{ 0, τ_b * D_b(t) - L_b(t) }，其中 τ_b = 0.8，D_b(t) 为存款，L_b(t) 为未偿还贷款。
抵押品评估：V^{coll}_a = χ * W_a，χ = 0.7 为抵押品折扣率。
在未来版本中，企业投资函数可扩展为 I_j(t) = min{ I^*_j(t), 内部资金 + L^s_j(t) }，其中 L^s_j(t) 为银行基于抵押品与总体信贷供给分配的贷款额度。

3.5 系统时序与动态闭环
时间：t = 0,1,2,...。
每期流程：
  1) 收入形成与分配：Y(t-1) 依据固定收入份额 ω_i 分配给家庭：Y_i(t) = ω_i * Y(t-1)。
  2) 政策规则执行：政府按 Y_i(t) 征税并设定 G(t)，央行根据上一期产出缺口 Ŷ(t-1) 设定 r(t)。
  3) 微观决策：家庭根据 Y_i(t)、W_i(t)、邻居消费 C̄_{N_i}(t-1) 决定 C_i(t)；企业根据 r(t)、K_j(t)、Ī_{N_j}(t-1)、预期利润决策 I_j(t)。
  4) 宏观加总：C(t) = Σ_i C_i(t)，I(t) = Σ_j I_j(t)，Y(t) = C(t) + I(t) + G(t)。
  5) 状态迭代：Y(t) 进入下一期的收入分配与央行规则，形成动态闭环。

3.6 模型配置：三种核心配置（Phase 1/2/3）
配置 A（Phase 1）：仅包含异质性家庭与政府 (N>0, M=0)，I(t) ≡ 0，Y(t) = C(t) + G(t)。
配置 B（Phase 2）：在 A 的基础上激活企业部门 (M>0)，投资 I(t) 内生，但利率 r(t) 外生给定。
配置 C（Phase 3）：激活所有主体模块 (N>0, M>0，启用货币与银行部门)，利率 r(t) 由泰勒规则内生，商业银行模块为金融摩擦预留接口。
"""


def load_phase1() -> PhaseSummary:
    """Load Phase 1 (households + government) results and compute simple stats."""

    csv_path = RESULTS_ROOT / "phase1" / "phase1_timeseries.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Phase 1 CSV not found: {csv_path}")

    df = pd.read_csv(csv_path, index_col=0)

    # Pre/post windows (aligned with main.py logic: baseline 0-99, shock 100-149)
    pre = df.iloc[90:100]
    post = df.iloc[140:150]

    mean_gdp_pre = float(pre["GDP"].mean())
    mean_gdp_post = float(post["GDP"].mean())
    delta_gdp = float(mean_gdp_post - mean_gdp_pre)

    # Assume the fiscal shock size ΔG = 5.0 as in the experiments.
    delta_g = 5.0
    approx_multiplier = float(delta_gdp / delta_g) if delta_g != 0 else float("nan")

    # Consumption share C/Y over pre/post windows
    cy_pre = float((pre["Consumption"] / pre["GDP"]).mean()) if not pre["GDP"].eq(0).all() else float("nan")
    cy_post = float((post["Consumption"] / post["GDP"]).mean()) if not post["GDP"].eq(0).all() else float("nan")

    # Dynamic deviation around the shock (use whole series)
    # Use mean of pre-window GDP as a proxy for old steady state.
    base_mean_full = float(pre["GDP"].mean())
    gdp_dev = df["GDP"] - base_mean_full
    max_dev = float(gdp_dev.iloc[100:].abs().max())  # only consider post-shock part
    # Approximate half-life: first post-shock index where |dev| <= 0.5 * max_dev
    half_life_steps = float("nan")
    if max_dev > 0:
        post_dev = gdp_dev.iloc[100:]
        below_half = (post_dev.abs() <= 0.5 * max_dev)
        if below_half.any():
            first_idx = int(below_half.idxmax())
            half_life_steps = float(first_idx - 100)

    stats = {
        "mean_gdp_pre": mean_gdp_pre,
        "mean_gdp_post": mean_gdp_post,
        "delta_gdp": delta_gdp,
        "fiscal_multiplier_approx": approx_multiplier,
        "avg_mpc": float(df["Avg_MPC"].mean()),
        "consumption_share_pre": cy_pre,
        "consumption_share_post": cy_post,
        "gdp_std_pre": float(pre["GDP"].std()),
        "gdp_std_post": float(post["GDP"].std()),
        "mean_gini_pre": float(pre["Gini"].mean()),
        "mean_gini_post": float(post["Gini"].mean()),
        "max_gdp_deviation_post": max_dev,
        "gdp_half_life_steps": half_life_steps,
    }

    return PhaseSummary(
        name="phase1",
        label="Phase 1: households + government (configuration A)",
        csv_paths=[csv_path],
        stats=stats,
    )


def load_phase2() -> PhaseSummary:
    """Load Phase 2 (households + firms) results and compute simple stats."""

    csv_path = RESULTS_ROOT / "phase2" / "phase2_timeseries.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Phase 2 CSV not found: {csv_path}")

    df = pd.read_csv(csv_path, index_col=0)

    pre = df.iloc[90:100]
    post = df.iloc[140:150]

    mean_gdp_pre = float(pre["GDP"].mean())
    mean_gdp_post = float(post["GDP"].mean())
    delta_gdp = float(mean_gdp_post - mean_gdp_pre)

    delta_g = 5.0
    approx_multiplier = float(delta_gdp / delta_g) if delta_g != 0 else float("nan")

    mean_i_pre = float(pre["Investment"].mean())
    mean_i_post = float(post["Investment"].mean())

    cy_pre = float((pre["Consumption"] / pre["GDP"]).mean()) if not pre["GDP"].eq(0).all() else float("nan")
    cy_post = float((post["Consumption"] / post["GDP"]).mean()) if not post["GDP"].eq(0).all() else float("nan")
    iy_pre = float((pre["Investment"] / pre["GDP"]).mean()) if not pre["GDP"].eq(0).all() else float("nan")
    iy_post = float((post["Investment"] / post["GDP"]).mean()) if not post["GDP"].eq(0).all() else float("nan")

    # Dynamic deviation around the shock (use whole series)
    base_mean_full = float(pre["GDP"].mean())
    gdp_dev = df["GDP"] - base_mean_full
    max_dev = float(gdp_dev.iloc[100:].abs().max())  # only consider post-shock part
    half_life_steps = float("nan")
    if max_dev > 0:
        post_dev = gdp_dev.iloc[100:]
        below_half = (post_dev.abs() <= 0.5 * max_dev)
        if below_half.any():
            first_idx = int(below_half.idxmax())
            half_life_steps = float(first_idx - 100)

    stats = {
        "mean_gdp_pre": mean_gdp_pre,
        "mean_gdp_post": mean_gdp_post,
        "delta_gdp": delta_gdp,
        "fiscal_multiplier_approx": approx_multiplier,
        "mean_investment_pre": mean_i_pre,
        "mean_investment_post": mean_i_post,
        "consumption_share_pre": cy_pre,
        "consumption_share_post": cy_post,
        "investment_share_pre": iy_pre,
        "investment_share_post": iy_post,
        "gdp_std_pre": float(pre["GDP"].std()),
        "gdp_std_post": float(post["GDP"].std()),
        "mean_gini_pre": float(pre["Gini"].mean()),
        "mean_gini_post": float(post["Gini"].mean()),
        "max_gdp_deviation_post": max_dev,
        "gdp_half_life_steps": half_life_steps,
    }

    return PhaseSummary(
        name="phase2",
        label="Phase 2: households + firms (configuration B)",
        csv_paths=[csv_path],
        stats=stats,
    )


def load_phase3() -> PhaseSummary:
    """Load Phase 3 (full model) results and compute simple stats.

    For Phase 3 we have two CSVs: baseline and shocked. We summarise both.
    """

    base_path = RESULTS_ROOT / "phase3" / "phase3_baseline_timeseries.csv"
    shocked_path = RESULTS_ROOT / "phase3" / "phase3_shocked_timeseries.csv"

    if not base_path.exists() or not shocked_path.exists():
        raise FileNotFoundError(
            f"Phase 3 CSVs not found: {base_path} or {shocked_path}"
        )

    df_base = pd.read_csv(base_path, index_col=0)
    df_shock = pd.read_csv(shocked_path, index_col=0)

    # Use last 20 periods of each series as proxy for (old/new) steady states.
    baseline_gdp_mean_last_20 = float(df_base["GDP"].iloc[-20:].mean())
    shocked_gdp_mean_last_20 = float(df_shock["GDP"].iloc[-20:].mean())
    delta_gdp = float(shocked_gdp_mean_last_20 - baseline_gdp_mean_last_20)

    delta_g = 5.0
    approx_multiplier = float(delta_gdp / delta_g) if delta_g != 0 else float("nan")

    baseline_pr = float(df_base["Policy_Rate"].mean()) if "Policy_Rate" in df_base.columns else float("nan")
    shocked_pr = float(df_shock["Policy_Rate"].mean()) if "Policy_Rate" in df_shock.columns else float("nan")

    baseline_gini_mean = float(df_base["Gini"].mean())
    shocked_gini_mean = float(df_shock["Gini"].mean())

    # Simple dynamic deviation measure: maximum GDP deviation from baseline mean
    # over the shocked path, and an approximate half-life.
    base_mean_full = float(df_base["GDP"].mean())
    gdp_deviation_series = df_shock["GDP"] - base_mean_full
    max_gdp_deviation = float(gdp_deviation_series.abs().max())
    half_life_steps = float("nan")
    if max_gdp_deviation > 0:
        below_half = (gdp_deviation_series.abs() <= 0.5 * max_gdp_deviation)
        if below_half.any():
            first_idx = int(below_half.idxmax())
            # Interpret index difference as steps from the beginning of shocked path
            half_life_steps = float(first_idx - df_shock.index[0])

    stats = {
        "baseline_gdp_mean_last_20": baseline_gdp_mean_last_20,
        "shocked_gdp_mean_last_20": shocked_gdp_mean_last_20,
        "delta_gdp": delta_gdp,
        "fiscal_multiplier_approx": approx_multiplier,
        "baseline_policy_rate_mean": baseline_pr,
        "shocked_policy_rate_mean": shocked_pr,
        "baseline_gini_mean": baseline_gini_mean,
        "shocked_gini_mean": shocked_gini_mean,
        "max_gdp_deviation_from_baseline_mean": max_gdp_deviation,
        "gdp_half_life_steps": half_life_steps,
    }

    return PhaseSummary(
        name="phase3",
        label="Phase 3: full model with banks and central bank (configuration C)",
        csv_paths=[base_path, shocked_path],
        stats=stats,
    )


def build_prompt(summaries: List[PhaseSummary]) -> str:
    """Construct a prompt describing the three phases and their stats.

    The prompt is written so that the LLM can produce a concise
    comparative report suitable for a thesis/report section.
    """

    lines: List[str] = []
    lines.append(
        "You are an expert macroeconomic research assistant (PhD level). We ran "
        "three phases of a macro ABM (IS-LM style) experiment, corresponding to "
        "configurations A/B/C in a paper."
    )
    lines.append(
        "Below is a detailed description of the underlying model (in Chinese), "
        "including heterogeneous households, firms, banks, government, central "
        "bank, and the three configurations A/B/C. Please treat this as the "
        "modelling context and assumptions under which the numerical results "
        "were generated."
    )
    lines.append("\n### Model description and assumptions (原始模型说明)\n")
    lines.append("```text")
    lines.append(MODEL_THEORY_CONTEXT)
    lines.append("```")
    lines.append("")

    lines.append("We also provide you with basic summary statistics for each phase.")
    lines.append(
        "Please write the report in **Chinese** (简体中文), using Markdown with "
        "clear section headings, as if for a graduate-level macroeconomics thesis. "
        "The report should:\n"
        "- explain what each phase represents in economic terms;\n"
        "- compare the fiscal shock effects across phases (levels and dynamics);\n"
        "- comment on investment and interest-rate channels when present;\n"
        "- highlight how inequality (Gini) responds across phases; and\n"
        "- discuss the mechanisms using standard macro terminology (e.g. fiscal "
        "multipliers, crowding-out, output gap, Taylor rule, financial frictions).\n\n"
        "Structure the report with sections such as: 1. 引言, 2. 模型与设定简述, "
        "3. 实验结果比较, 4. 机制解析与理论对话, 5. 结论与政策含义. "
        "Do not fabricate precise numerical values beyond those provided in the "
        "statistics; focus on qualitative comparisons and orders of magnitude."
    )
    lines.append("")

    for s in summaries:
        lines.append(f"## {s.label} ({s.name})")
        lines.append("Summary statistics (JSON):")
        lines.append("```json")
        lines.append(json.dumps(s.stats, indent=2))
        lines.append("```")
        lines.append("")

    lines.append(
        "Use clear section headings and short paragraphs. Do not invent precise "
        "numerical values beyond those given; focus on qualitative comparison and "
        "order-of-magnitude differences."
    )

    return "\n".join(lines)


def call_deepseek_api(prompt: str) -> str:
    """Call DeepSeek's API using an OpenAI-compatible chat/completions endpoint.

    Implemented with Python's standard library (urllib) to avoid extra
    dependencies.
    """

    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError(
            "DEEPSEEK_API_KEY environment variable is not set. "
            "Please export your DeepSeek API key before running."
        )

    # Configure base URL and model according to DeepSeek's documentation.
    base_url = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    model = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")

    url = f"{base_url.rstrip('/')}/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful economic research assistant."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.3,
    }

    data_bytes = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data_bytes, headers=headers, method="POST")

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            resp_bytes = resp.read()
    except urllib.error.HTTPError as exc:  # pragma: no cover
        body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"DeepSeek API HTTPError: {exc.code} {exc.reason}: {body}") from exc
    except urllib.error.URLError as exc:  # pragma: no cover
        raise RuntimeError(f"DeepSeek API URLError: {exc}") from exc

    try:
        data = json.loads(resp_bytes.decode("utf-8"))
    except json.JSONDecodeError as exc:  # pragma: no cover
        raise RuntimeError(f"Failed to decode DeepSeek API response: {resp_bytes!r}") from exc

    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:  # pragma: no cover
        raise RuntimeError(f"Unexpected DeepSeek API response: {data!r}") from exc

    return content


def main() -> None:
    phase1 = load_phase1()
    phase2 = load_phase2()
    phase3 = load_phase3()

    summaries = [phase1, phase2, phase3]
    prompt = build_prompt(summaries)

    print("[AI Report] Calling DeepSeek API to generate comparative report...")
    report_md = call_deepseek_api(prompt)

    out_dir = Path("ai_report")
    out_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = out_dir / f"phase_comparison_report_{ts}.md"
    out_path.write_text(report_md, encoding="utf-8")

    print(f"[AI Report] Report saved to: {out_path}")


if __name__ == "__main__":  # pragma: no cover
    main()
