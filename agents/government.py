class Government:
    """Simple government agent with fixed tax rate and spending."""

    def __init__(self, unique_id, model, tax_rate: float = 0.2, spending: float = 20.0):
        self.unique_id = unique_id
        self.model = model
        self.tax_rate = tax_rate
        self.spending = spending
        self.transfers = 0.0

        self.revenue = 0.0
        self.deficit = 0.0

    def step(self):
        # Revenue is aggregated each step by the model
        self.revenue = self.model.total_tax
        self.deficit = self.spending + self.transfers - self.revenue

    def fiscal_shock(self, delta_g: float):
        self.spending += delta_g
        print(f"[Gov] Fiscal shock: ΔG={delta_g:.2f}, new G={self.spending:.2f}")
