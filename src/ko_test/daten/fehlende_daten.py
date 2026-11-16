import pandas as pd
from ko_test.pfade import DATA, CONFIGS
import os 
import requests
import json
from dotenv import load_dotenv

def fehlende_daten(API):
    id_aktie = pd.read_csv(CONFIGS / "id_aktie.csv")
    codes = pd.read_csv(CONFIGS / "eodhd_codes.csv")
    start_daten = pd.read_csv(f"{DATA}/ticker_history.csv", usecols=["Ticker", "Startdatum"])
    yahoo_fehlt = pd.read_csv(DATA / "yahoo_fehlt.csv")
    yahoo_fehlt = yahoo_fehlt.drop_duplicates(subset="id", keep="last")
    ordner = DATA / "raw" / "kurse_eodhd"
    ordner.mkdir(parents=True, exist_ok=True)
    nicht_gefunden = []
    split_nicht_gefunden = []
    for _, row in yahoo_fehlt.iterrows():
        ID = row["id"]
        if os.path.exists(f"{DATA}/raw/kurse/ID{ID}.csv"):
            continue
        ticker = row["yh-ticker"]
        treffer = codes[codes["id"] == ID]["code"]
        if not treffer.empty:
            ticker = treffer.iloc[0]
        datei = ordner / f"ID{ID}.csv"
        if datei.exists():
                continue
        #if not os.path.exists(f"{DATA}/raw/kurse/ID{ID}.csv"):
        data = requests.get(url(ticker, API))
        if data.status_code != 200 or not data.text.startswith("Date"):
            nicht_gefunden.append([ID, ticker, data.status_code])
            continue
        zeilen = data.text.splitlines()
        if len(zeilen) < 2:
            nicht_gefunden.append([ID, ticker, "leer"])
            continue
        kurs_start_datum = pd.to_datetime(zeilen[1].split(",")[0])
        alle_ticker = id_aktie[id_aktie["id"] == ID]["ticker"]
        sdat = start_daten[start_daten["Ticker"].isin(alle_ticker)]["Startdatum"].min()
        sdat = pd.to_datetime(sdat)
        if kurs_start_datum > sdat:
            nicht_gefunden.append([ID, ticker, "zu spät"])
            continue
        #data = pd.DataFrame(data, columns=['Date', 'Open', 'High', 'Low', 'Close', 'Adjusted_close', 'Volume'])
        #data.to_csv(DATA / "raw" / "kurse" / f"ID{ID}.csv")
        datei.write_text(data.text)
        splits = requests.get(url_splits(ticker, API))
        if splits.status_code != 200:
            split_nicht_gefunden.append([ID, ticker, splits.status_code])
            continue
        datei = ordner / f"ID{ID}_split.csv"
        datei.write_text(splits.text)
    df_fehlt = pd.DataFrame(nicht_gefunden, columns=["id", "ticker", "status"])
    df_fehlt.to_csv(DATA / "eodhd_fehlt.csv", index=False)
    print(len(df_fehlt), "Ticker nicht gefunden")
    df_split_fehlt = pd.DataFrame(split_nicht_gefunden, columns=["id", "ticker", "status"])
    df_split_fehlt.to_csv(DATA / "eodsplit_fehlt.csv", index=False)
    

def url(ticker, api):
    url = f'https://eodhd.com/api/eod/{ticker}.US?api_token={api}&from=2014-01-01&period=d'
    return url

def url_splits(ticker, api):
    url = f'https://eodhd.com/api/splits/{ticker}.US?from=2014-01-01&api_token={api}'
    return url

def main():
    load_dotenv()
    API = os.getenv("EODHD_API")
    fehlende_daten(API)

if __name__ == "__main__":
    main()
    
    