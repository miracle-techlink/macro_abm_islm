import os

from .visualization import ABMVisualizer


def generate_all_figures_for_paper(results_df, output_dir: str = "paper_figures"):
    os.makedirs(output_dir, exist_ok=True)

    fig1 = ABMVisualizer.plot_macro_dynamics(results_df)
    fig1.savefig(os.path.join(output_dir, "Fig1_Macro_Dynamics.png"), dpi=300)
    fig1.savefig(os.path.join(output_dir, "Fig1_Macro_Dynamics.pdf"), dpi=300)

    # Placeholders for additional figures (consumption function, heterogeneity, etc.)
    # Users can extend this file following their paper design.

    print(f"Paper figures saved to {output_dir}")
