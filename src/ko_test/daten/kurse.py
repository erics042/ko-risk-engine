from ko_test.pfade import CONFIGS, DATA
import pandas as pd
import os
import yfinance as yf

def main():
    id_aktie = pd.read_csv(f"{CONFIGS}/id_aktie.csv")
    fehl_liste = list()
    start_daten = pd.read_csv(f"{DATA}/ticker_history.csv", usecols=["Ticker", "Startdatum"])

    for index, row in id_aktie.iterrows():
        ticker_id = row["id"]
        yh_ticker = row["yh-ticker"]
        if not os.path.exists(f"{DATA}/raw/kurse/ID{ticker_id}.csv"):
            ticker = yf.Ticker(yh_ticker)
            data = ticker.history(period="max", auto_adjust=False)
            if data.empty:
                fehl_liste.append([ticker_id, yh_ticker])
                continue
            kurs_start_datum = pd.to_datetime(data.index[0]).tz_localize(None)
            sdat = start_daten[start_daten["Ticker"] == row["ticker"]]["Startdatum"].min()
            sdat = pd.to_datetime(sdat)
            if kurs_start_datum > sdat:
                fehl_liste.append([ticker_id, yh_ticker])
                continue
            data.to_csv(f"{DATA}/raw/kurse/ID{ticker_id}.csv")
    df_fehl_liste = pd.DataFrame(fehl_liste)
    df_fehl_liste.to_csv(f"{DATA}/yahoo_fehlt.csv", header=["id", "yh-ticker"], index=False)


if __name__ == "__main__":
    main()
    