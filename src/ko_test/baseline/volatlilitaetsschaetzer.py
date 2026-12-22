import pandas as pd
from ko_test.pfade import DATA
import numpy as np

def close(df:pd.DataFrame):
    df["r"] = np.log(df["Close"] / df.groupby("id")["Close"].shift(1))
    df["r2"] = np.square(df["r"])
    n = 21
    df["vola_cc"] = df.groupby("id")["r2"].transform(lambda s: s.rolling(n).mean())
    df["vola_cc"] = np.sqrt(df["vola_cc"])
    return df

def parkinson(df:pd.DataFrame):
    df["vola_park"] = ((np.log(df["High"] / df["Low"])) ** 2) / (4 * np.log(2))
    n = 21
    df["vola_park"] = df.groupby("id")["vola_park"].transform(lambda s: s.rolling(n).mean())
    df["vola_park"] = np.sqrt(df["vola_park"])
    return df

def ewma(df:pd.DataFrame):
    lambd = 0.94
    df["vola_ewma"] = df.groupby("id")["r2"].transform(lambda s: s.ewm(alpha=1-lambd, adjust=False).mean())
    df["vola_ewma"] = np.sqrt(df["vola_ewma"])
    return df

'''
def main():
    datensatz = pd.read_parquet(DATA / "processed" / "datensatz.parquet")
    datensatz = datensatz.sort_values(by=["id", "datum"], ascending=[True, True])
    datensatz = close(datensatz)
    datensatz = parkinson(datensatz)
    datensatz = ewma(datensatz)
    datensatz.to_parquet(DATA / "processed" / "datensatz_vola.parquet")


if __name__ == "__main__":
    main()

'''