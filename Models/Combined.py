from Models.Baseline import BaselineModel
import gurobipy as gp
from gurobipy import GRB


class CombinedModel(BaselineModel):
    """
    Combined model for the E-AMoD system with both ride-pooling and
    mobile charging vehicles (MCVs) added to the baseline MILP.
    """

    def __init__(self, B, Q, S, D, params, Drp, arcs_mcv):
        """
        Initialize the combined model.

        Args:
            B (np.ndarray): Incidence matrix
            Q (np.ndarray): SoC consistency matrix
            S (np.ndarray): Station selection matrix
            D (np.ndarray): Base (non-pooled) demand matrix
            params (dict): Model parameters
            Drp (np.ndarray): Ride-pooling demand matrix
            arcs_mcv (list[int]): Indices of arcs where MCVs can operate
        """
        super().__init__(B, Q, S, D, params)
        self.Drp = Drp
        self.arcs_mcv = arcs_mcv

    def build_model(self):
        """Build MILP including both pooling and MCV components."""
        super().build_model()

        m = self.model
        X, xr, kappa = (
            self.variables["X"],
            self.variables["xr"],
            self.variables["kappa"],
        )

        # --- UPDATE FOR RIDE-POOLING ---
        # Replace demand constraint to use ride-pooling demand matrix Drp
        for c in m.getConstrs():
            if "flow_balance_passengers" in c.ConstrName:
                m.remove(c)
        m.update()

        m.addConstr(
            self.B @ X == self.Drp,
            name="flow_balance_passengers_rp",
        )

        # --- ADD MOBILE CHARGING VEHICLE (MCV) COMPONENT ---
        mcv_flow = m.addMVar(self.params["n_arcs"], lb=0, name="mcv_flow")

        # MCVs only allowed on certain arcs
        for a in range(self.params["n_arcs"]):
            if a not in self.arcs_mcv:
                m.addConstr(mcv_flow[a] == 0, name=f"mcv_disabled_arc_{a}")

        # Total MCV power capacity
        m.addConstr(
            mcv_flow.sum() <= self.params["MCV_total_power"],
            name="total_mcv_power_limit",
        )

        # Per-arc MCV charging limit
        m.addConstr(
            mcv_flow <= self.params["MCV_capacity"],
            name="mcv_capacity_limit",
        )

        # Replace SoC consistency to include MCV energy input
        for c in m.getConstrs():
            if "SoC_consistency" in c.ConstrName:
                m.remove(c)
        m.update()

        m.addConstr(
            self.Q @ (X.sum(axis=1) - xr - mcv_flow) == 0,
            name="SoC_consistency_combined",
        )

        self.variables["mcv_flow"] = mcv_flow

    def solve(self):
        """Solve the combined MILP and collect results."""
        super().solve()
        if self.model.status == GRB.OPTIMAL:
            self.results["mcv_flow"] = self.variables["mcv_flow"].X
        return self.results
