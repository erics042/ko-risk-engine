import scipy.stats as ss
import numpy as np

def barrierenformel(abstand_anteil, vola, time, direction, drift):
    if direction == "short":
        drift = -1*drift
        x = -np.log(1+abstand_anteil)
        bs = 1/(1+abstand_anteil)
    if direction == "long":
        x = np.log(1-abstand_anteil)
        bs = 1-abstand_anteil
    return np.clip(ss.norm.cdf(((x-(drift*time)) / (vola*np.sqrt(time)))) + ((bs)**((2*drift)/(vola**2)))*ss.norm.cdf((x+(drift*time)) / (vola*np.sqrt(time))), 0, 1)

def main():
    print(barrierenformel(0.05, 0.02, 21, "long", 0))
    print(barrierenformel(0.05, 0.02, 21, "short", 0))

if __name__ == "__main__":
    main()
