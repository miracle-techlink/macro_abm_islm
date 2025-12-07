import matplotlib.pyplot as plt
import seaborn as sns


class ABMVisualizer:
    """Basic visualisation utilities for macro ABM results (skeleton)."""

    @staticmethod
    def plot_macro_dynamics(results_df, shock_point: int | None = None):
        fig, axes = plt.subplots(2, 3, figsize=(15, 8))

        ax = axes[0, 0]
        ax.plot(results_df.index, results_df["GDP"], "b-", linewidth=1.5)
        if shock_point is not None:
            ax.axvline(x=shock_point, color="r", linestyle="--", alpha=0.7)
        ax.set_title("Output (Y)")
        ax.grid(alpha=0.3)

        ax = axes[0, 1]
        ax.plot(results_df.index, results_df["Consumption"], "g-", label="C")
        if "Investment" in results_df.columns:
            ax.plot(results_df.index, results_df["Investment"], "r-", label="I")
        ax.legend()
        ax.set_title("C and I")
        ax.grid(alpha=0.3)

        ax = axes[0, 2]
        ax.plot(results_df.index, results_df["Gini"], color="purple")
        ax.set_title("Gini")
        ax.grid(alpha=0.3)

        ax = axes[1, 0]
        ax.plot(results_df.index, results_df["Gov_Spending"], "r-", label="G")
        ax.plot(results_df.index, results_df["Tax_Revenue"], "b-", label="Tax")
        ax.legend()
        ax.set_title("Government budget")
        ax.grid(alpha=0.3)

        if "Policy_Rate" in results_df.columns:
            ax = axes[1, 1]
            ax.plot(results_df.index, results_df["Policy_Rate"], "orange")
            ax.set_title("Policy rate")
            ax.grid(alpha=0.3)

        axes[1, 2].axis("off")

        plt.tight_layout()
        return fig
