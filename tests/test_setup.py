import ko_test
import pytest
import ko_test.datenmodell
from ko_test.baseline.simulation import simulation
from ko_test.pfade import DATA
from pathlib import Path
import pandas as pd
from ko_test.baseline.formel import barrierenformel
import math


def test_addition():
    assert 1 + 1 == 2


def test_functioning_package():
    assert ko_test.hello() == "Hello from ko_risk!"

FAELLE = [
    {
        "name": "Long nach 1 Jahr (Paper)",
        "eingabe": dict(typ="long", A=0.015, startstrike=5370, startkurs=5800,
                        refzins=0.03, finauf=0.015, bezug=1, tage=360, kurs_neu=5800),
        "erwartet": dict(strike=5617.17, barriere=5701.43, preis=182.83, hebel=31.72),
    },
    {
        "name": "Short nach 1 Jahr",
        "eingabe": dict(typ="short", A=0.015, startstrike=6000, startkurs=5700,
                        refzins=0.03, finauf=0.015, bezug=1, tage=360, kurs_neu=5700),
        "erwartet": dict(strike=6090.68, barriere=5999.32, preis=390.68, hebel=14.59),
    },
    {
        "name": "Turbo: Barriere gleich Strike",
        "eingabe": dict(typ="long", A=0.0, startstrike=5370, startkurs=5700,
                        refzins=0.03, finauf=0.015, bezug=1, tage=360, kurs_neu=5800),
        "erwartet": dict(strike=5617.17, barriere=5617.17),
    },
    {
        "name": "Knock-out mit Restwert",
        "eingabe": dict(typ="long", A=0.015, startstrike=5370, startkurs=5700,
                        refzins=0.03, finauf=0.015, bezug=1, tage=180, kurs_neu=5500),
        "erwartet": dict(knock_out=True, wert=7.81),
    },
    {
        "name": "Knock-out mit Kurslücke unter den Strike",
        "eingabe": dict(typ="long", A=0.015, startstrike=5370, startkurs=5700,
                        refzins=0.03, finauf=0.015, bezug=1, tage=180, kurs_neu=5450),
        "erwartet": dict(knock_out=True, wert=0.00),
    },
    {
        "name": "Short mit Knock-out",
        "eingabe": dict(typ="short", A=0.015, startstrike=6000, startkurs=5700,
                         refzins=0.03, finauf=0.015, bezug=1, tage=180, kurs_neu=6000),
        "erwartet": dict(knock_out=True, wert=45.17),
    },
]

@pytest.mark.parametrize("fall", FAELLE, ids=[f["name"] for f in FAELLE])

def test_knockout_werte(fall):
    x = ko_test.datenmodell.OELC(fall["eingabe"]["startstrike"], 
                                 fall["eingabe"]["startkurs"], 
                                 fall["eingabe"]["refzins"], 
                                 fall["eingabe"]["finauf"], 
                                 fall["eingabe"]["A"],
                                 fall["eingabe"]["bezug"],
                                 fall["eingabe"]["typ"])
    x.tageVor((fall["eingabe"]["tage"]))
    x.setKurs(fall["eingabe"]["kurs_neu"])
    if "strike" in fall["erwartet"]:
        assert x.strike == pytest.approx(fall["erwartet"]["strike"], abs=0.01)
    if "barriere" in fall["erwartet"]:
        assert x.barriere == pytest.approx(fall["erwartet"]["barriere"], abs=0.01)
    if "preis" in fall["erwartet"]:
        assert x.price() == pytest.approx(fall["erwartet"]["preis"], abs=0.01)
    if "hebel" in fall["erwartet"]:
        assert x.getHebel() == pytest.approx(fall["erwartet"]["hebel"], abs=0.01)
    if "wert" in fall["erwartet"]:
        assert x.restwert == pytest.approx(fall["erwartet"]["wert"], abs=0.01)
    if "knock_out" in fall["erwartet"]:
        assert x.knock_out == fall["erwartet"]["knock_out"]
    

def test_high_low():
    ordner = Path(f"{DATA}/processed/kurse")
    for datei in ordner.glob("*.parquet"):
        df = pd.read_parquet(datei, columns=['High', 'Low'])
        assert (df['High'] >= df['Low']).all()

def test_incl():
    ordner = Path(f"{DATA}/processed/kurse")
    fehler = list()

    for datei in ordner.glob("*.parquet"):
        df = pd.read_parquet(datei, columns=['Date', 'Open', 'High', 'Low', 'Close'])

        open_zu_hoch  = df['Open']  > df['High']
        open_zu_tief  = df['Open']  < df['Low']
        close_zu_hoch = df['Close'] > df['High']
        close_zu_tief = df['Close'] < df['Low']

        verletzt = open_zu_hoch | open_zu_tief | close_zu_hoch | close_zu_tief
        schlechte_zeilen = df[verletzt]

        for _, zeile in schlechte_zeilen.iterrows():
            fehler.append([datei.name, zeile['Date'], zeile['Open'],
                           zeile['High'], zeile['Low'], zeile['Close']])

    df_fehler = pd.DataFrame(fehler, columns=['Datei', 'Date', 'Open', 'High', 'Low', 'Close'])
    print(df_fehler.to_string())
    print(len(df_fehler), "verletzte Zeilen")

    assert len(df_fehler) == 0

def test_gt():
    ordner = Path(f"{DATA}/processed/kurse")
    for datei in ordner.glob("*.parquet"):
        df = pd.read_parquet(datei, columns=['Date'])
        assert df['Date'].is_monotonic_increasing == True
        #assert pd.to_datetime(df.loc[x, 'Date']) < pd.to_datetime(df.loc[x+1, 'Date'])

def test_no_dupl():
    ordner = Path(f"{DATA}/processed/kurse")
    for datei in ordner.glob("*.parquet"):
        df = pd.read_parquet(datei, columns=['Date'])
        assert df['Date'].duplicated().any() == False

FAELLE_FORMEL = [
    (0.05, 0.02, 21, "long", 0.0),
    (0.05, 0.02, 21, "short", 0.0),
    (0.03, 0.02, 5, "long", 0.001),
    (0.03, 0.02, 5, "short", 0.001),
]

@pytest.mark.parametrize("d, vola, t, richtung, drift", FAELLE_FORMEL)
def test_formel_gegen_simulation(d, vola, t, richtung, drift):
    formel = barrierenformel(d, vola, t, richtung, drift)
    sim = simulation(d, vola, t, richtung, drift)
    assert formel == pytest.approx(sim, abs=0.015)

            

            
