import numpy as np


class Firm:
    """Firm agent: simple investment and production behavior (Phase 2)."""

    def __init__(self, unique_id, model, neighbors=None):
        self.unique_id = unique_id
        self.model = model

        # Attach RNG: use model.random if present, otherwise fall back to NumPy's default RNG.
        self.random = getattr(model, "random", np.random.default_rng())

        # Heterogeneous parameters
        self.capital_elasticity = 0.3
        self.interest_sensitivity = 0.2
        self.investment_speed = 0.1
        self.peer_influence = 0.1

        # State variables
        self.capital = self.random.uniform(10.0, 100.0)
        # Use Gaussian noise from Python's random.Random (mu=1.0, sigma=0.1)
        self.productivity = self.random.gauss(1.0, 0.1)
        self.debt = 0.0
        self.investment = 0.0
        self.profit = 0.0

        self.neighbors = [] if neighbors is None else neighbors

    def step(self):
        # 1. Peer investment
        peer_investment = 0.0
        if self.neighbors:
            neighbor_agents = [self.model.firms[n] for n in self.neighbors]
            peer_investment = np.mean([f.investment for f in neighbor_agents])

        # 2. Expected profit (simple Cobb-Douglas in capital)
        expected_profit = self.productivity * (self.capital ** self.capital_elasticity)

        # 3. Desired investment
        r = getattr(self.model, "interest_rate", 0.05)
        desired_investment = max(
            0.0,
            self.investment_speed
            * (expected_profit - self.interest_sensitivity * r * self.capital)
            + self.peer_influence * peer_investment,
        )

        # 4. Simple internal-funds constraint (no bank yet or partial)
        internal_funds = max(self.profit, 0.0) * 0.5
        self.investment = min(desired_investment, internal_funds)

        # 5. Capital update with depreciation
        depreciation = 0.05
        self.capital = self.capital * (1.0 - depreciation) + self.investment

        # 6. Realised profit with Gaussian noise
        self.profit = expected_profit + self.random.gauss(0.0, 0.1)

    def produce(self) -> float:
        return float(self.productivity * (self.capital ** self.capital_elasticity))
