# Models/Baseline.py
import gurobipy as gp
from gurobipy import GRB

class BaselineModel:
    """Class for the baseline model without ride-pooling and mobile charging vehicles."""

    def __init__(self, B, Q, S, D, params):
        self.B = B
        self.Q = Q
        self.S = S
        self.D = D
        self.params = params
        self.model = None
        self.results = {}

    def build_model(self):
        """Define and build the base MILP model."""
        m = gp.Model("E_AMoD_Baseline")

        # Decision variables
        X = m.addMVar((self.params["n_arcs"], self.params["n_nodes"]), lb=0, name="X")
        xr = m.addMVar(self.params["n_arcs"], lb=0, name="xr")
        kappa = m.addMVar(self.params["n_stations"], vtype=GRB.BINARY, name="kappa")

        # Objective
        m.setObjective(self.params["t"] @ (X.sum(axis=1) + xr), GRB.MINIMIZE)

        # Constraints
        m.addConstr(self.B @ X == self.D, name="flow_balance_passengers")
        m.addConstr(self.B @ (X.sum(axis=1) + xr) == 0, name="flow_balance_total")
        m.addConstr(self.Q @ (X.sum(axis=1) - xr) == 0, name="SoC_consistency")
        m.addConstr(
            self.params["Delta_e"] * self.S @ xr <= kappa * self.params["Pmax"],
            name="charging_capacity"
        )
        m.addConstr(kappa.sum() <= self.params["N"], name="station_budget")

        self.model = m
        self.variables = {"X": X, "xr": xr, "kappa": kappa}

    def solve(self):
        """Optimize and store results."""
        self.model.optimize()
        if self.model.status == GRB.OPTIMAL:
            self.results = {
                "objective": self.model.ObjVal,
                "X": self.variables["X"].X,
                "xr": self.variables["xr"].X,
                "kappa": self.variables["kappa"].X,
            }
        else:
            print("No optimal solution found.")

        return self.results
