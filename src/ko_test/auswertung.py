import pandas as pd
from ko_test.pfade import DATA
from ko_test.baseline.formel import barrierenformel

def read():
    datensatz = pd.read_parquet(DATA / "processed" / "datensatz.parquet")
    return datensatz

def vergleich(x, y, richtung):
    #y = barriere und x = Hoch / Tief
    if richtung == "long":
        return x <= y
    else:
        return x >= y
        
def barriere(kurs, d, richtung):
    if richtung == "long":
        barriere = kurs * (1-d)
    else:
        barriere = kurs * (1+d)
    return barriere

def buchstabe(richtung):
    if richtung == "long":
        return "t"
    else: 
        return "h"

def main():
    datensatz = read()
    datensatz = datensatz[datensatz["Status"] == "im Index"]
    datensatz = datensatz.dropna(subset=["1t", "1h", "5t", "5h", "21t", "21h", "vola_cc", "vola_park", "vola_ewma"])

    d = [0.02, 0.05, 0.10, 0.15]

    h = [1, 5, 21]

    r=["long", "short"]
    
    #ergebnis_daten = pd.DataFrame(columns=["Abstand", "Richtung", "Horizont", "Schaetzung_cc", "Schaetzung_park", "Schaetzung_ewma", "Label", "id", "Date", "vxn", "vola_cc", "vola_park", "vola_ewma"])

    datensatz = datensatz[datensatz.groupby("id").cumcount() % 5 == 0]

    new_rows = list()

    for y in d:
        for z in h:
            for w in r:
                df = pd.DataFrame({
                    "Abstand": y,
                    "Richtung": w,
                    "Horizont": z,
                    "Schaetzung_cc": barrierenformel(y, datensatz["vola_cc"], z, w, 0),
                    "Schaetzung_park": barrierenformel(y, datensatz["vola_park"], z, w, 0),
                    "Schaetzung_ewma": barrierenformel(y, datensatz["vola_ewma"], z, w, 0),
                    "Label": vergleich(datensatz[f"{z}{buchstabe(w)}"], barriere(datensatz["Close"], y, w), w).astype(int),
                    "id": datensatz["id"],
                    "Date": datensatz["Date"],
                    "vxn": datensatz["vxn"],
                    "vix": datensatz["vix"],
                    "vola_cc": datensatz["vola_cc"],
                    "vola_park": datensatz["vola_park"],
                    "vola_ewma": datensatz["vola_ewma"]
                }) 
                new_rows.append(df)
                #new_rows.append(list(y, w, z, barrierenformel(y, datensatz["vola_cc"], z, w, 0), barrierenformel(y, datensatz["vola_park"], z, w, 0), barrierenformel(y, datensatz["vola_ewma"], z, w, 0), vergleich(datensatz[f"{z}{buchstabe(w)}"].astype(int), barriere(datensatz["Close"], y, w), w), datensatz["id"], datensatz["Date"], datensatz["vxn"], datensatz["vola_cc"], datensatz["vola_park"], datensatz["vola_ewma"]))
    
    ergebnis_daten = pd.concat(new_rows, ignore_index=True)

    ergebnis_daten.to_parquet(DATA / "processed" / "ergebnis_daten.parquet")

'''
    for x in range(len(datensatz)):
        zeile = datensatz.iloc[x]
        #ergebnis_zeile = ergebnis_daten.iloc[n]

'''
    




if __name__ == "__main__":
    main()