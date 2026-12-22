import pandas as pd
from ko_test.pfade import DATA, merkmale
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import joblib


def main():
    datensatz = pd.read_parquet(DATA / "processed" / "ergebnis_daten.parquet", columns=merkmale)

    datensatz["Richtung"] = datensatz["Richtung"].apply(lambda x: 1 if x == "long" else 0)

    datensatz["abstand_vola"] = np.nan
    datensatz.loc[datensatz["Richtung"] == 1, "abstand_vola"] = np.log(1 - datensatz["Abstand"]) / (datensatz["vola_park"] * np.sqrt(datensatz["Horizont"]))
    datensatz.loc[datensatz["Richtung"] == 0, "abstand_vola"] = -np.log(1 + datensatz["Abstand"]) / (datensatz["vola_park"] * np.sqrt(datensatz["Horizont"]))

    datensatz = datensatz.dropna(subset=["vxn"])

    X_train = datensatz[datensatz["Date"].between(pd.to_datetime("2014-01-01"), pd.to_datetime("2022-12-31"))].drop(columns=["Label", "Date"])
    Y_train = datensatz["Label"][datensatz["Date"].between(pd.to_datetime("2014-01-01"), pd.to_datetime("2022-12-31"))]

    X_test = datensatz[datensatz["Date"].between(pd.to_datetime("2023-02-01"), pd.to_datetime("2026-12-31"))].drop(columns=["Label", "Date"])
    Y_test = datensatz["Label"][datensatz["Date"].between(pd.to_datetime("2023-02-01"), pd.to_datetime("2026-12-31"))]

    model = make_pipeline(StandardScaler(), LogisticRegression())

    model.fit(X_train, Y_train)

    test = datensatz[datensatz["Date"] >= pd.to_datetime("2023-02-01")].copy()
    test["p_modell"] = model.predict_proba(X_test)[:, 1]

    brier_formel = ((test["Schaetzung_park"] - test["Label"]) ** 2).mean()
    brier_modell = ((test["p_modell"] - test["Label"]) ** 2).mean()
    print(f"Brier Formel: {brier_formel:.4f}   Brier Modell: {brier_modell:.4f}")

    test["VXN_Stufe"] = pd.cut(test["vxn"], bins=[0, 20, 30, 100],
                               labels=["niedrig (<20)", "mittel (20-30)", "hoch (>30)"])

    tabelle = test.groupby(["VXN_Stufe", "Richtung"], observed=True).agg(
        Formel=("Schaetzung_park", "mean"),
        Modell=("p_modell", "mean"),
        Tatsaechlich=("Label", "mean"),
        Anzahl=("Label", "size"),
    )
    tabelle["Verhaeltnis_Formel"] = tabelle["Tatsaechlich"] / tabelle["Formel"]
    tabelle["Verhaeltnis_Modell"] = tabelle["Tatsaechlich"] / tabelle["Modell"]

    joblib.dump(model, DATA / "modelle" / "logreg.joblib")

if __name__ == "__main__":
    main()




