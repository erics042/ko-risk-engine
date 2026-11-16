import pandas as pd
from ko_test.pfade import DATA, CONFIGS

def main():
    cik_auto = pd.read_csv(f"{DATA}/cik_auto.csv", dtype=str)
    cik_hand = pd.read_csv(f"{CONFIGS}/cik_manuell.csv", dtype=str)
    cik_auto = pd.merge(left=cik_auto, right=cik_hand, how="left", left_on="ticker", right_on="ticker", suffixes=("_auto", "_hand"))
    cik_auto["cik"] = cik_auto["cik_hand"].combine_first(cik_auto["cik_auto"])
    cik_auto.drop(columns=["cik_auto", "cik_hand"], inplace=True)
    cik_auto.to_csv(f"{DATA}/stammdaten.csv", index=False)

if __name__ == "__main__":  
    main()
