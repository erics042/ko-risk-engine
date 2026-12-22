import pandas as pd

def labels(df: pd.DataFrame):
    df["1t"] = df.groupby("id")["Low"].transform(lambda s: s.rolling(1).min().shift(-1))
    df["1h"] = df.groupby("id")["High"].transform(lambda s: s.rolling(1).max().shift(-1))

    df["5t"] = df.groupby("id")["Low"].transform(lambda s: s.rolling(5).min().shift(-5))
    df["5h"] = df.groupby("id")["High"].transform(lambda s: s.rolling(5).max().shift(-5))

    df["21t"] = df.groupby("id")["Low"].transform(lambda s: s.rolling(21).min().shift(-21))
    df["21h"] = df.groupby("id")["High"].transform(lambda s: s.rolling(21).max().shift(-21))

    return df