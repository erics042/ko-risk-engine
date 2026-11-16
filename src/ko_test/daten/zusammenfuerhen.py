from pathlib import Path
from ko_test.pfade import DATA, CONFIGS
import pandas as pd
from datetime import datetime, timedelta


def add_id():
    ordner = Path(f"{DATA}/processed/kurse")
    parts = []
    for datei in ordner.glob("*.parquet"):
        df = pd.read_parquet(f"{DATA}/processed/kurse/{datei.name}")
        aktienID = int(datei.name.removeprefix("ID").removesuffix(".parquet"))
        df["id"] = aktienID
        parts.append(df)
    return pd.concat(parts, ignore_index=True)

def id_datum():
    df1 = pd.read_csv(f"{CONFIGS}/id_aktie.csv")
    df2 = pd.read_csv(f"{DATA}/ticker_history.csv")
    df_id_datum = pd.merge(left=df1, right=df2, how="left", left_on="ticker", right_on="Ticker")
    return df_id_datum

def kurs_id(id_datum, datensatz):
    dfDate = id_datum
    daten = datensatz
    daten["Date"] = pd.to_datetime(daten["Date"])
    ein_jahr = pd.Timedelta(days=365)

    for _, intervall in dfDate.iterrows():
        gleiche_id = daten["id"] == intervall["id"]
        start = pd.to_datetime(intervall["Startdatum"])
        ende = pd.to_datetime(intervall["Enddatum"])

        vor = gleiche_id & daten["Date"].between(start - ein_jahr, start)
        nach = gleiche_id & daten["Date"].between(ende, ende + ein_jahr)

        daten.loc[vor, "Status"] = "vor"
        daten.loc[nach, "Status"] = "nach"

    for _, intervall in dfDate.iterrows():
        gleiche_id = daten["id"] == intervall["id"]
        start = pd.to_datetime(intervall["Startdatum"])
        ende = pd.to_datetime(intervall["Enddatum"])
        im_index = gleiche_id & daten["Date"].between(start, ende)

        daten.loc[im_index, "Status"] = "im Index"

    daten = daten.dropna(subset=["Status"])
    return daten


def indizes(datensatz):
    daten = datensatz
    nasdaq = pd.read_csv(DATA / "raw" / "markt" / "IDnasdaq.csv", usecols=['Date', 'Close'])
    nasdaq = nasdaq.rename(columns={"Close": "nasdaq"})
    vix = pd.read_csv(DATA / "raw" / "markt" / "IDvix.csv", usecols=['observation_date', 'VIXCLS'])
    vix = vix.rename(columns={"observation_date": "Date", "VIXCLS": "vix"})
    vxn = pd.read_csv(DATA / "raw" / "markt" / "IDvxn.csv", usecols=['observation_date', 'VXNCLS'])
    vxn = vxn.rename(columns={"observation_date": "Date", "VXNCLS": "vxn"})
    nasdaq['Date'] = nasdaq['Date'].str[:10]
    nasdaq['Date'] = pd.to_datetime(nasdaq['Date'])
    vix['Date'] = pd.to_datetime(vix['Date'])
    vxn['Date'] = pd.to_datetime(vxn['Date'])
    daten['Date'] = pd.to_datetime(daten['Date'])
    daten_nas = pd.merge(left=daten, right=nasdaq, how="left", left_on="Date",  right_on="Date")
    daten_nas_vix = pd.merge(left=daten_nas, right=vix, how="left", left_on="Date", right_on="Date")
    daten_nas_vix_vxn = pd.merge(left=daten_nas_vix, right=vxn, how="left", left_on="Date", right_on="Date")
    return daten_nas_vix_vxn

    