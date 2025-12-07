class CentralBank:
    """Central bank implementing a simple Taylor rule (Phase 3)."""

    def __init__(self, unique_id, model):
        self.unique_id = unique_id
        self.model = model

        self.target_inflation = 0.02
        self.target_interest_rate = 0.03
        self.potential_output = 100.0

        self.inflation_weight = 1.5
        self.output_weight = 0.5

        self.policy_rate = 0.03
        self.inflation = 0.02

    def step(self):
        if self.model.current_step == 0:
            return

        # Simple output gap based inflation proxy
        output_gap = (self.model.total_output - self.potential_output) / max(
            self.potential_output, 1e-8
        )
        self.inflation = self.target_inflation + 0.5 * output_gap

        # Taylor rule
        r = (
            self.target_interest_rate
            + self.inflation_weight * (self.inflation - self.target_inflation)
            + self.output_weight * output_gap
        )
        self.policy_rate = max(0.0, min(0.1, r))
        self.model.interest_rate = self.policy_rate
