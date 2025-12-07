import numpy as np
import networkx as nx
from mesa import Model
from mesa.space import NetworkGrid
from mesa.datacollection import DataCollector

from agents import Household, Government, Firm, CommercialBank, CentralBank


class MacroModel(Model):
    """Macro ABM with households, firms, government, banks and central bank.

    The behaviour is controlled by the counts n_firms/n_banks and the
    enable_monetary flag. With only households+government it reduces to the
    Phase 1 model; adding firms introduces investment; adding banks/CB
    introduces an interest-rate channel.
    """

    def __init__(
        self,
        n_households: int = 1000,
        n_firms: int = 0,
        n_banks: int = 0,
        network_type: str = "small_world",
        enable_monetary: bool = False,
        seed: int | None = 42,
    ) -> None:
        super().__init__(seed=seed)

        # Keep a public copy of the RNG seed for use in network generation, etc.
        self.seed = seed

        self.n_households = n_households
        self.n_firms = n_firms
        self.n_banks = n_banks
        self.enable_monetary = enable_monetary

        self.current_step = 0

        # Simple internal scheduler: we maintain a flat list of agents
        # and shuffle-call their step() each tick. This avoids relying on
        # the deprecated mesa.time module and works with Mesa 3.x.
        self._scheduled_agents: list = []

        # Social network for households
        self.network = self._create_network(network_type)
        self.grid = NetworkGrid(self.network)

        # Agent containers
        self.households: list[Household] = []
        self.firms: list[Firm] = []
        self.banks: list[CommercialBank] = []
        self.central_bank: CentralBank | None = None
        self.government: Government | None = None

        # Macro variables
        self.total_output = 0.0
        self.total_consumption = 0.0
        self.total_investment = 0.0
        self.total_tax = 0.0
        self.interest_rate = 0.05  # initial external rate, later set by CB

        self.gdp_history: list[float] = []
        self.consumption_history: list[float] = []
        self.investment_history: list[float] = []

        # Create agents
        self._create_agents()

        # Data collector
        self.datacollector = DataCollector(
            model_reporters={
                "GDP": "total_output",
                "Consumption": "total_consumption",
                "Investment": "total_investment",
                "Gov_Spending": lambda m: m.government.spending,
                "Tax_Revenue": lambda m: m.government.revenue,
                "Policy_Rate": lambda m: getattr(m, "interest_rate", 0.0),
                "Avg_MPC": self.calc_avg_mpc,
                "Gini": self.calc_gini,
            },
            agent_reporters={
                "Income": "income",
                "Wealth": "wealth",
                "Consumption": "consumption",
                "MPC": "mpc",
            },
        )

    # ------------------------------------------------------------------
    # Initialisation helpers
    # ------------------------------------------------------------------
    def _create_network(self, network_type: str):
        if network_type == "small_world":
            return nx.watts_strogatz_graph(
                n=self.n_households, k=4, p=0.1, seed=self.seed
            )
        if network_type == "random":
            return nx.erdos_renyi_graph(
                n=self.n_households, p=0.01, seed=self.seed
            )
        raise ValueError(f"Unknown network_type: {network_type}")

    def _create_agents(self) -> None:
        # 1. Households on social network
        income_shares = np.random.dirichlet(np.ones(self.n_households))

        for i, node in enumerate(self.network.nodes()):
            neighbors = list(self.network.neighbors(node))
            hh = Household(
                unique_id=i,
                model=self,
                income_share=income_shares[i],
                neighbors=neighbors,
            )
            # Attach model RNG for convenience (emulating Mesa Agent.random)
            hh.random = self.random
            self._scheduled_agents.append(hh)
            self.grid.place_agent(hh, node)
            self.households.append(hh)

        # 2. Firms (simple Watts-Strogatz firm network if enabled)
        if self.n_firms > 0:
            firm_network = nx.watts_strogatz_graph(
                n=self.n_firms, k=3, p=0.2, seed=self.seed
            )
            for i, node in enumerate(firm_network.nodes()):
                neighbors = list(firm_network.neighbors(node))
                firm = Firm(
                    unique_id=self.n_households + i,
                    model=self,
                    neighbors=neighbors,
                )
                firm.random = self.random
                self._scheduled_agents.append(firm)
                self.firms.append(firm)

        # 3. Government
        self.government = Government(unique_id=self.n_households + self.n_firms, model=self)
        self.government.random = self.random
        self._scheduled_agents.append(self.government)

        # 4. Banks and central bank (optional)
        if self.n_banks > 0:
            for i in range(self.n_banks):
                bank = CommercialBank(
                    unique_id=self.n_households + self.n_firms + 1 + i,
                    model=self,
                )
                bank.random = self.random
                self._scheduled_agents.append(bank)
                self.banks.append(bank)

        if self.enable_monetary:
            self.central_bank = CentralBank(
                unique_id=self.n_households + self.n_firms + 1 + self.n_banks,
                model=self,
            )
            self.central_bank.random = self.random
            self._scheduled_agents.append(self.central_bank)

        print(
            f"[MacroModel] Init: {len(self.households)} HH, {len(self.firms)} firms, "
            f"{len(self.banks)} banks, CB={'on' if self.central_bank else 'off'}"
        )

    # ------------------------------------------------------------------
    # Simulation step
    # ------------------------------------------------------------------
    def step(self) -> None:
        self.current_step += 1

        # Phase 1: distribute income based on previous total output
        if self.current_step > 1:
            for hh in self.households:
                hh.assign_income(self.total_output)

        # Phase 2: taxes
        self.total_tax = 0.0
        for hh in self.households:
            self.total_tax += hh.assign_tax(self.government.tax_rate)

        # Phase 3: production by firms (before decisions for next period)
        if self.firms:
            total_production = 0.0
            for firm in self.firms:
                total_production += firm.produce()
            self.total_production = total_production
        else:
            self.total_production = 0.0

        # Phase 4: all agents update (HH, firms, gov, banks, CB)
        # Shuffle agents each tick to mimic random activation.
        if self._scheduled_agents:
            shuffled_idx = np.random.permutation(len(self._scheduled_agents))
            for idx in shuffled_idx:
                agent = self._scheduled_agents[int(idx)]
                agent.step()

        # Phase 5: aggregate macro outcomes
        self._aggregate_market()

        # Phase 6: collect data
        self.datacollector.collect(self)

    def _aggregate_market(self) -> None:
        total_c = sum(hh.consumption for hh in self.households)
        total_i = sum(f.investment for f in self.firms) if self.firms else 0.0

        self.total_consumption = total_c
        self.total_investment = total_i
        self.total_output = total_c + total_i + self.government.spending

        self.gdp_history.append(self.total_output)
        self.consumption_history.append(self.total_consumption)
        self.investment_history.append(self.total_investment)

    # ------------------------------------------------------------------
    # Statistics helpers
    # ------------------------------------------------------------------
    def calc_avg_mpc(self) -> float:
        if not self.households:
            return 0.0
        return float(np.mean([hh.mpc for hh in self.households]))

    def calc_gini(self) -> float:
        incomes = np.array([hh.income for hh in self.households])
        if incomes.size == 0 or np.allclose(incomes.sum(), 0.0):
            return 0.0
        incomes.sort()
        n = incomes.size
        index = np.arange(1, n + 1)
        gini = (np.sum((2 * index - n - 1) * incomes)) / (n * incomes.sum())
        return float(gini)

    def run_model(self, n_steps: int = 100) -> None:
        for i in range(n_steps):
            self.step()
            if (i + 1) % 20 == 0:
                print(
                    f"[MacroModel] Step {i+1}: GDP={self.total_output:.2f}, C={self.total_consumption:.2f}, "
                    f"I={self.total_investment:.2f}, r={self.interest_rate:.3f}"
                )
