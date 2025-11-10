# Models/RidePooling.py
from Models.Baseline import BaselineModel

class RidePooling(BaselineModel):
    """Class for the baseline model with ride-pooling added and without mobile charging vehicles."""

    def __init__(self, B, Q, S, D, params, Drp):
        super().__init__(B, Q, S, D, params)
        self.Drp = Drp  # ride-pooling demand matrix

    def build_model(self):
        """Override to include Drp in flow constraints."""
        super().build_model()

        # Replace demand matrix with ride-pooling version
        self.model.remove(self.model.getConstrByName("flow_balance_passengers"))
        self.model.addConstr(self.B @ self.variables["X"] == self.Drp, name="flow_balance_passengers_rp")
