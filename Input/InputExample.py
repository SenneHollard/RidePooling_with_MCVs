def generate_mock_data():
    """Generate a minimal example network (tiny version of your E-AMoD model)."""
    # 3 nodes, 3 arcs, 2 candidate charging stations
    B = np.array([
        [1, -1, 0],
        [0, 1, -1],
        [-1, 0, 1]
    ])  # simplified incidence matrix (for example only)

    Q = np.eye(3)  # SoC consistency placeholder
    S = np.array([
        [1, 0],
        [0, 1],
        [1, 1]
    ])  # select which arcs connect to candidate stations

    D = np.array([
        [10],   # demand from node 1
        [-10],  # sink at node 2
        [0]     # neutral
    ])

    # Model parameters
    params = {
        "n_arcs": 3,
        "n_nodes": 3,
        "n_stations": 2,
        "t": np.array([1.0, 2.0, 1.5]),  # travel times
        "Delta_e": 1.0,
        "Pmax": 10.0,
        "N": 1,  # max 1 charging station
    }

    return B, Q, S, D, params