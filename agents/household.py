import numpy as np


class Household:
    """Heterogeneous household agent."""

    def __init__(self, unique_id, model, income_share, neighbors=None):
        # Manual wiring (we do not rely on Mesa's Agent base class here).
        self.unique_id = unique_id
        self.model = model

        # Attach RNG: use model.random if present, otherwise fall back to NumPy's default RNG.
        self.random = getattr(model, "random", np.random.default_rng())

        # Position attribute expected by Mesa's NetworkGrid wrapper.
        self.pos = None

        # Heterogeneous preferences
        self.mpc = self.random.betavariate(alpha=2, beta=5)
        self.wealth_propensity = 0.03
        self.social_influence = 0.15
        self.liquidity_coef = 0.5

        # State variables
        self.income_share = income_share  # share of aggregate income
        self.income = 0.0
        self.wealth = self.random.uniform(0, 10)
        self.consumption = 0.0
        self.saving = 0.0
        self.tax_paid = 0.0

        # Neighbors are indices of other agents in the schedule
        self.neighbors = [] if neighbors is None else neighbors

    def step(self):
        # 1. Disposable income
        disposable_income = self.income - self.tax_paid

        # 2. Social comparison: average neighbor consumption
        neighbor_consumption = 0.0
        if self.neighbors:
            neighbor_agents = [self.model.households[n] for n in self.neighbors]
            neighbor_consumption = np.mean([n.consumption for n in neighbor_agents])

        # 3. Desired consumption
        desired_consumption = (
            self.mpc * disposable_income
            + self.wealth_propensity * self.wealth
            + self.social_influence * neighbor_consumption
        )

        # 4. Liquidity constraint
        max_consumption = disposable_income + self.liquidity_coef * self.wealth
        self.consumption = float(max(min(desired_consumption, max_consumption), 0.0))

        # 5. Saving and wealth update
        self.saving = disposable_income - self.consumption
        self.wealth += self.saving

    def assign_income(self, total_output: float):
        self.income = float(self.income_share * total_output)

    def assign_tax(self, tax_rate: float) -> float:
        self.tax_paid = float(self.income * tax_rate)
        return self.tax_paid
