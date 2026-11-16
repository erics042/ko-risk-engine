import os
from ko_test.pfade import DATA, CONFIGS
from pathlib import Path
import pandas as pd
import pyarrow




def rawToProcessed():
    (DATA / "processed" / "kurse").mkdir(parents=True, exist_ok=True)
    ordner = DATA / "raw" / "kurse"
    vgl_datum_start = pd.to_datetime('2014-01-01')
    vgl_datum_ende = pd.to_datetime('2026-10-01')
    split_ausnahmen = pd.read_csv(CONFIGS / "split_ausnahmen.csv")
    split_ausnahmen['Date'] = pd.to_datetime(split_ausnahmen['Date'])
    skip = split_ausnahmen['Date'].to_list()
    for datei in ordner.glob("*.csv"):
        print(datei.name)
        if os.path.exists(f"{DATA}/raw/kurse/{datei.name}"):
            df = pd.read_csv(f"{DATA}/raw/kurse/{datei.name}", usecols=['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'Stock Splits'])
            df['Date'] = df['Date'].str[0:10]
            df['Date'] = pd.to_datetime(df['Date'])
            df = df[df['Date'] >= vgl_datum_start]
            df = df[df['Date'] <= vgl_datum_ende]
            df = df.reset_index(drop=True)
            df.to_parquet(f"{DATA}/processed/kurse/{datei.name.replace('.csv', '.parquet')}")
            #with open(f"{DATA}/raw/kurse/ID{datei.name}") as dat:
                #for row in parquet.DictReader(dat, columns=['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Dividens', 'Stock Splits']):
    ordner_eodhd = Path(f"{DATA}/raw/kurse_eodhd")            
    for datei in ordner_eodhd.glob("*.csv"):
        if os.path.exists(f"{DATA}/raw/kurse_eodhd/{datei.name}"):
            if datei.stem.endswith("_split"):
                continue
            df = pd.read_csv(f"{DATA}/raw/kurse_eodhd/{datei.name}", usecols=['Date', 'Open', 'High', 'Low', 'Close', 'Volume'])
            df_split = pd.read_csv(f"{DATA}/raw/kurse_eodhd/{datei.stem}_split.csv")
            df_split['Date'] = pd.to_datetime(df_split['Date'])
            df['Date'] = df['Date'].str[0:10]
            df['Date'] = pd.to_datetime(df['Date'])
            df_split = df_split[df_split['Date'] >= vgl_datum_start]
            df_split = df_split[df_split['Date'] <= vgl_datum_ende]
            df['Dividends'] = float("nan")
            df['Stock Splits'] = 0.0
            df = df[df['Date'] >= vgl_datum_start]
            df = df[df['Date'] <= vgl_datum_ende]
            for _, entry in df_split.iterrows():
                datum = entry['Date']
                if datum in skip:
                    continue
                split = entry['Stock Splits'].split("/")
                split = float(split[0]) / float(split[1])
                df.loc[df['Date'] == datum, 'Stock Splits'] = split
                df.loc[df['Date'] < datum, ['Open', 'High', 'Low', 'Close']] /= split
            
            df = df.reset_index(drop=True)
            df.to_parquet(f"{DATA}/processed/kurse/{datei.name.replace('.csv', '.parquet')}")
        

def main():
    rawToProcessed()

if __name__ == "__main__":
    main()