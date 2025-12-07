class CommercialBank:
    """Commercial bank providing aggregate credit supply (Phase 3, simplified)."""

    def __init__(self, unique_id, model):
        self.unique_id = unique_id
        self.model = model
        self.reserves = 1000.0
        self.deposits = 5000.0
        self.loan_portfolio = 3000.0
        self.max_loan_deposit_ratio = 0.8
        self.collateral_discount = 0.7

    def step(self):
        # For now, just maintain a simple loan-capacity metric
        max_loans = self.deposits * self.max_loan_deposit_ratio
        available_capacity = max_loans - self.loan_portfolio
        self.available_loans = max(0.0, available_capacity)

    def assess_risk(self, borrower_wealth: float) -> float:
        return borrower_wealth * self.collateral_discount
