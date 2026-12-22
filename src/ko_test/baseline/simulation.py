import numpy as np


def simulation(abstand_anteil, vola, time, direction, drift,
               pfade=20000, schritte_pro_tag=1000, seed=42):
    rng = np.random.default_rng(seed)
    dt = 1 / schritte_pro_tag

    x = np.zeros(pfade)
    minimum = np.zeros(pfade)
    maximum = np.zeros(pfade)

    for _ in range(int(time * schritte_pro_tag)):
        z = rng.standard_normal(pfade)
        x = x + drift * dt + vola * np.sqrt(dt) * z
        minimum = np.minimum(minimum, x)
        maximum = np.maximum(maximum, x)

    if direction == "long":
        return np.mean(minimum <= np.log(1 - abstand_anteil))
    else:
        return np.mean(maximum >= np.log(1 + abstand_anteil))