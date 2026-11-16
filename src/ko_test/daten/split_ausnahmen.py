import pandas as pd
from ko_test.pfade import CONFIGS

if __name__ == "__main__":
    data = {"Date": ["2014-09-22"], "id": ["4"], "ticker": ["SIAL"]}
    data = pd.DataFrame(data, columns=['Date', 'id', 'ticker'])
    data.to_csv(CONFIGS / "split_ausnahmen.csv", index=False)