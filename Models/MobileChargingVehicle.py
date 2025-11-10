from Models.Baseline import BaselineModel
import gurobipy as gp
from gurobipy import GRB


class MobileChargingVehicle(BaselineModel):
    """
    Class for the baseline model extended with Mobile Charging Vehicles (MCVs).
    MCVs provide dynamic charging along arcs, subject to limited energy capacity and availability.
    """

    def __init__(self, B, Q, S, D, params, arcs_mcv):
        """
        Initialize the MCV model.

        Args:
            B (np.ndarray): Incidence matrix
            Q (np.ndarray): SoC consistency matrix
            S (np.ndarray): Station selection matrix
            D (np.ndarray): Demand matrix
            params (dict): Model parameters
            arcs_mcv (list[int]): Indices of arcs where MCVs can operate
        """
        super().__init__(B, Q, S, D, params)
        self.arcs_mcv = arcs_mcv  # subset of arcs with MCV charging availability

    def build_model(self):
        """Build MILP model with MCV integration."""
        super().build_model()  # start with baseline structure

        m = self.model
        X, xr, kappa = (
            self.variables["X"],
            self.variables["xr"],
            self.variables["kappa"],
        )

        # --- NEW VARIABLES ---
        # mcv_flow[a]: energy (kWh/h) delivered by MCVs on arc a
        mcv_flow = m.addMVar(self.params["n_arcs"], lb=0, name="mcv_flow")

        # --- MCV CONSTRAINTS ---

        # 1. MCVs can only operate on allowed arcs
        for a in range(self.params["n_arcs"]):
            if a not in self.arcs_mcv:
                m.addConstr(mcv_flow[a] == 0, name=f"mcv_disabled_arc_{a}")

        # 2. Limit total charging power delivered by MCVs
        m.addConstr(
            mcv_flow.sum() <= self.params["MCV_total_power"],
            name="total_mcv_power_limit",
        )

        # 3. Modify SoC consistency to include energy provided by MCVs
        m.addConstr(
            self.Q @ (X.sum(axis=1) - xr - mcv_flow) == 0,
            name="SoC_consistency_mcv",
        )

        # 4. MCVs have limited energy storage (optional)
        m.addConstr(
            mcv_flow <= self.params["MCV_capacity"],
            name="mcv_capacity_limit",
        )

        # Store variable for later access
        self.variables["mcv_flow"] = mcv_flow

    def solve(self):
        """Solve model and store results."""
        super().solve()

        if self.model.status == GRB.OPTIMAL:
            self.results["mcv_flow"] = self.variables["mcv_flow"].X
        return self.results
