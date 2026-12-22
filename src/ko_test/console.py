import pandas as pd
from ko_test.pfade import DATA, CONFIGS, merkmale
from ko_test.baseline.formel import barrierenformel
import joblib
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import numpy as np


def read():
    datensatz = pd.read_parquet(DATA / "processed" / "datensatz.parquet")
    id_aktie = pd.read_csv(CONFIGS / "id_aktie.csv")
    return datensatz, id_aktie

def input_():
    ticker = input("Ticker: ")
    richtung = input("Richtung (long / short): ")
    aKurs = input("aktueller Kurs: ")
    barriere = float(input("Barriere: "))
    return ticker, richtung, aKurs, barriere

def finde_id(ticker, id_aktie: pd.DataFrame):
    aktien_id = id_aktie["id"][id_aktie["ticker"] == ticker]
    if aktien_id.empty:
        raise ValueError(f"Ticker '{ticker}' not found in id_aktie.")
    return aktien_id.iloc[0]

def aktuelle_vola(id, zeile: pd.DataFrame):
    close = zeile["vola_cc"]
    parkinson = zeile["vola_park"]
    ewma = zeile["vola_ewma"]
    return close, parkinson, ewma

def berechne(kurs, barriere, richtung):
    if richtung == "long":
        d = (kurs - barriere) / (kurs)
    else:
        d = (barriere - kurs) / (kurs)
    return d

def richtung_z(richtung):
    if richtung == "long":
        return 1
    else:
        return 0
    
def abstand_vola_r(richtung, abstand, vola_park, hori):
    if richtung == "long":
        return np.log(1 - abstand) / (vola_park * np.sqrt(hori))
    else:
        return -np.log(1 + abstand) / (vola_park * np.sqrt(hori))

def main():
    modell = joblib.load(DATA / "modelle" / "logreg.joblib")
    datenatz, id_aktie = read()
    ticker, richtung, aKurs, barriere = input_()
    aktien_id = finde_id(ticker, id_aktie)
    zeile = datenatz[datenatz["id"] == aktien_id].iloc[-1]
    if aKurs == "":
        aKurs = zeile["Close"]
    else: 
        aKurs = float(aKurs)
    close, parkinson, ewma = aktuelle_vola(aktien_id, zeile)
    d = berechne(aKurs, barriere, richtung)
    if d <= 0:
        print("Barriere bereits erreicht!")
    else:
        n = [1, 5, 21]



        print(f"Ticker: {ticker}")
        print(f"Richtung (long / short): {richtung}")
        print(f"Aktueller Kurs (Enter = letzter Kurs aus den Daten): {aKurs}")
        print(f"Barriere: {barriere}")
        print()
        print(f"Abstand zur Barriere: {d:.1%}   Datum: {zeile["Date"]}")
        print()
        if d < 0.02 or d > 0.15:
            print("Achtung! Der Abstand zur Barriere liegt außerhalb der Trainingsdaten, somit ist das Modell eher unsicher.")
            print()
        
        print(f"{'Horizonte':<10}{'Schlusskurse':>12}{'Parkinson':>12}{'EWMA':>12}{'Modell':>12}")
        for x in n:
            tage = f"{x} Tag" if x == 1 else f"{x} Tage"
            a = barrierenformel(d, close, x, richtung, 0)
            b = barrierenformel(d, parkinson, x, richtung, 0)
            c = barrierenformel(d, ewma, x, richtung, 0)

            tabelle = {
                "vxn": zeile["vxn"],
                "vola_cc": zeile["vola_cc"],
                "vola_park": zeile["vola_park"],
                "vola_ewma": zeile["vola_ewma"],
                "Abstand": d,
                "Horizont": x,
                "Richtung": richtung_z(richtung),
                "Schaetzung_park": b,
                "abstand_vola": abstand_vola_r(richtung, d, zeile["vola_park"], x)
            }
            df = pd.DataFrame([tabelle])[modell.feature_names_in_]
            p_modell = modell.predict_proba(df)[0, 1]
            print(f"{tage:<10}{a:>12.1%}{b:>12.1%}{c:>12.1%}{p_modell:>12.1%}")


'''
    print(f"{'1 Tag':<10}{'1s':>12.1%}{'1p':>12.1%}{'1e':>12.1%}")
    print(f"{'5 Tage':<10}{'5s':>12.1%}{'5p':>12.1%}{'5e':>12.1%}")
    print(f"{'21 Tage':<10}{'21s':>12.1%}{'21p':>12.1%}{'21e':>12.1%}")
'''

if __name__ == "__main__":
    main()