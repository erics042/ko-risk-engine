from ko_test.pfade import DATA
import pandas as pd
from pathlib import Path

def test_price_jumps():
    ordner = Path(f"{DATA}/processed/kurse")
    jumps = list()
    for datei in ordner.glob("*.parquet"):
        df = pd.read_parquet(datei, columns=['Close'])
        df = df.iloc[1:]

        if (abs(df['Close'].pct_change().dropna()) <= 0.5).all() == False:
            jumps.append(datei.name)
    print(jumps)
    print(len(jumps))

        #df.pct_change
        #for x in range (len(df)):
            #if (df.loc[x+1, 'Open'].astype(float) / df.loc[x, 'Open'].astype(float)) >= 1.5:
                #jumps.append([datei.name, x])

test_price_jumps()