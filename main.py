import numpy as np
from Models.Baseline import BaselineModel
from Inpu.InputExample import generate_mock_data

def main():
    print("🔧 Initializing Baseline Model Example...")

    # Generate toy data
    B, Q, S, D, params = generate_mock_data()

    # Initialize and build model
    model = BaselineModel(B, Q, S, D, params)
    model.build_model()

    # Solve
    results = model.solve()

    # Print results
    print("\n✅ Optimization complete.")
    print(f"Objective value (total VHT): {results['objective']:.2f}")
    print(f"Charging station siting κ: {results['kappa']}")
    print(f"Passenger flow X:\n{results['X']}")
    print(f"Rebalancing flow xr: {results['xr']}")


if __name__ == "__main__":
    main()
