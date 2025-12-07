## macro_abm_islm：IS-LM 风格多主体宏观 ABM 与三阶段财政实验

一个基于 [Mesa](https://mesa.readthedocs.io/) 搭建的 IS-LM 风格**多主体宏观模型**，
包含异质家庭、企业、商业银行、政府和央行，用于财政–货币政策实验与分布效应分析。

模型按“Phase 1/2/3”递进构建，对应论文中的配置 A/B/C：

- **Phase 1（配置 A）**：异质家庭 + 政府，\(Y = C + G\)，无企业 / 银行 / 央行。
- **Phase 2（配置 B）**：在 Phase 1 基础上加入企业与投资，\(Y = C + I + G\)，利率外生.
- **Phase 3（配置 C）**：再加入商业银行和央行，引入泰勒规则与信贷供给约束，形成完整 IS–LM / 泰勒规则框架.

本仓库现在提供：

- 三个清晰的**阶段性实验脚本**（Phase 1/2/3）；
- 每个 Phase 对应的**本地 Markdown 结果汇总**（`phase*_full_report.md`）；
- 一个基于 DeepSeek API 的**自动 AI 比较报告生成器**，输出专业中文报告；
- Windows PowerShell / bash 的一键运行脚本.

你可以直接把本项目视为论文数值实验的“代码 + 结果 + AI 文字报告”一体化仓库.

---

## 1. 环境配置

### 1.1 建议环境（Windows + PowerShell）

在项目根目录 `H:\Project\macro_abm_islm` 下执行：

```powershell
# 1) 创建虚拟环境
python -m venv .venv

# 2) 激活虚拟环境
. .venv\Scripts\Activate.ps1

# 3) 升级 pip（可选但推荐）
python -m pip install --upgrade pip

# 4) 遇到构建错误时先安装工具
pip install setuptools wheel

# 5) 安装项目依赖
pip install -r requirements.txt
```

如安装 `numpy` 等包时提示 `Cannot import 'setuptools.build_meta'`，
只需先安装 `setuptools` 和 `wheel`，再重新执行 `pip install -r requirements.txt` 即可.

### 1.2 Linux / macOS（bash）

```bash
cd /path/to/macro_abm_islm

python -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install setuptools wheel
pip install -r requirements.txt
```

---

## 2. 三个 Phase：配置 A/B/C 的实验入口

三种 Phase 都以 **`python -m` 方式从项目根目录运行**，保证包导入正确.

### 2.1 Phase 1：家庭 + 政府（配置 A）

- **入口脚本**：`experiments/phase1_households_gov.py`
- **模型配置**：
  - `n_households > 0`
  - `n_firms = 0`
  - `n_banks = 0`
  - `enable_monetary = False`
- **宏观恒等式**：\(Y(t) = C(t) + G(t)\)，\(I(t) \equiv 0\)。

在项目根目录运行：

```powershell
python -m experiments.phase1_households_gov
```

脚本将：

- **构建**异质家庭 + 政府模型；
- **先跑基准期**（无冲击）；
- 在某期对政府支出 \(G\) 施加一次正向财政冲击 \(\Delta G = 5.0\)；
- **绘制时间序列图**：GDP、消费、政府支出、税收、不平等（基尼系数）等；
- 计算经验财政乘数 \(\Delta Y/\Delta G\) 与理论乘数 \(1/(1-\text{MPC})\)。

输出结果位于：

- `results/phase1/phase1_results.png` —— Phase 1 主图；
- `results/phase1/phase1_timeseries.csv` —— 全部时间序列数据；
- `results/phase1/phase1_full_report.md` —— **本地 Markdown 汇总报告**：
  - 实验设定（家庭数量、网络结构、冲击时点与幅度等）；
  - 冲击前/后的稳态 GDP 均值；
  - 经验财政乘数与理论乘数；
  - 结果文件列表和简单解读文字.

> `main.py` 中的 `phase1_demo()` 是 Phase 1 的底层实现，
> 现在通过 `experiments/phase1_households_gov.py` 作为推荐入口对外暴露，
> 且在 `phase1_demo()` 内部自动写出 `phase1_full_report.md`.

---

### 2.2 Phase 2：家庭 + 企业（配置 B，真实经济）

- **入口脚本**：`experiments/phase2_real_economy.py`
- **模型配置**：
  - `n_households > 0`
  - `n_firms > 0`
  - `n_banks = 0`
  - `enable_monetary = False`
- **关键特征**：
  - 企业有投资决策和资本积累（柯布–道格拉斯生产函数）；
  - 投资受预期利润、利率和同业网络影响；
  - 利率 `r(t)` 外生（固定值）。

在项目根目录运行：

```powershell
python -m experiments.phase2_real_economy
```

脚本流程与 Phase 1 对称：

- 先运行一段基准期（无冲击）；
- 在给定期对政府支出施加一次 \(\Delta G\) 冲击；
- 绘制 GDP、消费 \(C\)、投资 \(I\)、财政变量、不平等等时间序列；
- 保存 Phase 2 的时间序列和统计结果.

输出结果位于：

  - 实验设定（家庭数、企业数、网络结构、冲击时点与幅度等）；
  - 冲击前/后稳态 GDP 均值；
  - 经验财政乘数 \(\Delta Y/\Delta G\)；
  - 冲击前/后的平均投资水平；
  - 结果文件列表和对“投资渠道”作用的简要说明.

---

### 2.3 Phase 3：完整模型（配置 C：家庭 + 企业 + 银行 + 央行）

- **入口脚本**：`experiments/phase3_full_model.py`
- **底层实现**：调用 `experiments/full_model_run.py` 中的 `FullMacroModel` 和 `demo_full_model()`.
- **默认配置**：
  - `n_households = 1000`
  - `n_firms = 100`
  - `n_banks = 3`
  - `enable_monetary = True`（开启央行与泰勒规则）

在项目根目录运行：

```powershell
python -m experiments.phase3_full_model
```

脚本将：

- 在完整三部门模型下运行基准期与财政冲击期；
- 央行依据泰勒规则对通胀 / 产出缺口作出利率反应，利率上升会影响企业投资；
- 使用 `ABMVisualizer.plot_macro_dynamics` 绘制关键宏观变量路径（GDP、C、I、G、税收、利率、Gini 等）。

输出结果位于：

- `results/phase3/full_model_fiscal.png` —— 完整模型的宏观时间序列图；
- `results/phase3/phase3_baseline_timeseries.csv` —— 冲击前（baseline）时间序列；
- `results/phase3/phase3_shocked_timeseries.csv` —— 冲击后（shocked）时间序列；
- `results/phase3/phase3_full_report.md` —— Phase 3 Markdown 汇总报告：
  - 实验设定（部门数量、网络结构、泰勒规则等）；
  - 冲击前 / 后稳态 GDP 近似（末 20 期均值）；
  - 经验财政乘数；
  - 平均政策利率与平均 Gini 的前后对比；
  - 结果文件列表与“挤出效应、利率渠道、不平等渠道”等简要分析提示.

> `experiments/full_model_run.py` 仍保留为 Phase 3 的底层实现和扩展入口，
> 方便自定义配置、不同冲击场景或更复杂的金融摩擦设定.

---

## 3. 一键运行全部 Phase

### 3.1 Windows（PowerShell）：`run_all_phases.ps1`

在项目根目录、且虚拟环境已激活的前提下：

```powershell
. .venv\Scripts\Activate.ps1
./run_all_phases.ps1
```

脚本等价于依次执行：

```powershell
python -m experiments.phase1_households_gov
python -m experiments.phase2_real_economy
python -m experiments.phase3_full_model
```

运行完成后，你将在 `results/phase1/2/3` 看到：

- 每个 Phase 的主图 PNG；
- 每个 Phase 的时间序列 CSV；
- 每个 Phase 的 Markdown 汇总报告 `phase*_full_report.md`.

### 3.2 Linux / macOS（bash）：`run_all_phases.sh`

```bash
source .venv/bin/activate
bash run_all_phases.sh
```

行为与 PowerShell 版本完全一致.

---

## 4. AI 自动报告：多 Phase 比较与动态指标

除了每个 Phase 自带的本地汇总报告外，项目还提供一个 **AI 报告生成器**，
自动汇总 `results/phase1/2/3` 的 CSV 数据并调用 DeepSeek API 生成**中文专业报告**.

### 4.1 DeepSeek API Key 配置

在启动 AI 报告脚本前，需要设置环境变量 `DEEPSEEK_API_KEY`：

```powershell
# PowerShell 示例（不要把 key 写进代码仓库）
$env:DEEPSEEK_API_KEY = "sk-xxxx..."
```

在 bash 中：

```bash
export DEEPSEEK_API_KEY="sk-xxxx..."
```

> 安全建议：
> 不要把 Key 写入仓库文件，可放在本地 profile 或 `.env`（不提交）中，然后用脚本读取.

### 4.2 生成 AI 报告

确保已经运行过三阶段实验（推荐先运行 `run_all_phases.ps1` / `.sh`),
然后在项目根目录执行：

```powershell
python -m ai_report.generate_report
```

脚本 `ai_report/generate_report.py` 会：

- 读取 `results/phase1/2/3` 中的 CSV；
- 为每个 Phase 计算：
  - 财政乘数、C/Y、I/Y、GDP 波动、峰值偏离、近似“半衰期”等动态指标；
- 构造包含**模型结构与三阶段差异**的详细提示词（Prompt）；
- 通过 Python 标准库 `urllib` 调用 DeepSeek API（**不依赖 `requests`**）；
- 生成一份**中文 Markdown 报告**到 `ai_report/phase_comparison_report_YYYYMMDD_HHMMSS.md`：
  - 系统比较 Phase 1（纯消费乘数）、Phase 2（投资放大）、Phase 3（利率挤出与不平等）的结果；
  - 使用专业宏观经济术语解释负乘数、货币主导、分配效应等现象.

你可以将这份 AI 报告直接作为论文“实验讨论”章节的草稿或基础素材.

---

## 5. 分析与可视化工具

分析与画图工具主要位于 `analysis/` 目录：

- **`analysis/visualization.py`**
  - `ABMVisualizer.plot_macro_dynamics(results_df, shock_point=None)`
  - 输入：包含时间序列宏观变量的 `pandas.DataFrame`；
  - 输出：GDP、C、I、财政变量、Gini、政策利率等多子图 Figure，用于 Phase 2/3 与自定义实验.

- **`analysis/paper_figures.py`**
  - `generate_all_figures_for_paper(results_df, output_dir="paper_figures")`
  - 用作“论文级图表”的统一生成入口，可扩展更多专用图（如消费函数、分布切片等）。

---

## 6. 项目结构（更新版）

```text
macro_abm_islm/
├── agents/
│   ├── __init__.py
│   ├── household.py        # 异质家庭，带社交网络效应
│   ├── government.py       # 政府主体（税收、支出、财政冲击）
│   ├── firm.py             # 企业主体（投资、资本、产出）
│   ├── bank.py             # 商业银行（贷款容量、抵押折扣等）
│   └── central_bank.py     # 央行（泰勒规则设定利率）
│
├── model/
│   ├── __init__.py         # 导出 MacroModel
│   └── macro_model.py      # 核心宏观 ABM 模型，负责主体创建、调度与宏观聚合
│
├── analysis/
│   ├── __init__.py
│   ├── visualization.py    # 时间序列与诊断图
│   └── paper_figures.py    # 论文级图表生成入口
│
├── experiments/
│   ├── __init__.py
│   ├── phase1_households_gov.py  # Phase 1（配置 A）入口脚本
│   ├── phase2_real_economy.py    # Phase 2（配置 B）入口脚本
│   ├── phase3_full_model.py      # Phase 3（配置 C）入口脚本
│   ├── full_model_run.py         # Phase 3 的底层实现 / 扩展入口
│   └── batch_runner.py           # 参数扫描与批量实验工具
│
├── ai_report/
│   ├── __init__.py
│   └── generate_report.py  # 读取 results 并调用 DeepSeek 生成多 Phase AI 报告
│
├── results/
│   ├── phase1/
│   │   ├── phase1_results.png
│   │   ├── phase1_timeseries.csv
│   │   └── phase1_full_report.md
│   ├── phase2/
│   │   ├── phase2_results.png
│   │   ├── phase2_timeseries.csv
│   │   └── phase2_full_report.md
│   └── phase3/
│       ├── full_model_fiscal.png
│       ├── phase3_baseline_timeseries.csv
│       ├── phase3_shocked_timeseries.csv
│       └── phase3_full_report.md
│
├── main.py                 # Phase 1 原始 demo（内部仍可直接运行）
├── run_all_phases.ps1      # Windows PowerShell：一次性运行 Phase 1/2/3
├── run_all_phases.sh       # bash：一次性运行 Phase 1/2/3
├── requirements.txt        # Python 依赖
└── README.md               # 本说明文档
```

---

## 7. 进一步扩展与论文应用

在当前结构基础上，可以自然地向以下方向扩展：

- **更丰富的金融部门**：
  - 让企业投资显式依赖银行信用额度、抵押品价值和利率；
  - 加入违约风险、银行资本约束、资产负债表衰减 / 扩张等机制.

- **劳动市场与工资决定**：
  - 建模劳动需求、工资刚性和失业；
  - 将家庭收入与就业状态挂钩，丰富分配效应分析.

- **异质性与分布**：
  - 跟踪完整的财富 / 收入分布，而不仅仅是均值或 Gini；
  - 比较不同初始不平等结构（高不平等 vs 低不平等）下的财政乘数与动态路径.

- **政策实验设计**：
  - 系统比较不同财政规则、货币规则及其组合（如财政主导 vs 货币主导）；
  - 设计一次性冲击、持久冲击、制度变更等情景，并统一生成论文级图表.

通过三阶段结构 + 本地 Phase 报告 + AI 中文比较报告，
本仓库已经形成了从**模型–数据–图表–文字解释**的一条龙流程，
可以直接支撑论文中的绝大部分数值实验与政策讨论.
