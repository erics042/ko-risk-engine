import ko_test
import pytest
import ko_test.datenmodell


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
        assert x.getStrike() == pytest.approx(fall["erwartet"]["strike"], abs=0.01)
    if "barriere" in fall["erwartet"]:
        assert x.getBarriere() == pytest.approx(fall["erwartet"]["barriere"], abs=0.01)
    if "preis" in fall["erwartet"]:
        assert x.price() == pytest.approx(fall["erwartet"]["preis"], abs=0.01)
    if "hebel" in fall["erwartet"]:
        assert x.getHebel() == pytest.approx(fall["erwartet"]["hebel"], abs=0.01)
    if "wert" in fall["erwartet"]:
        assert x.restwert == pytest.approx(fall["erwartet"]["wert"], abs=0.01)
    if "knock_out" in fall["erwartet"]:
        assert x.knock_out == fall["erwartet"]["knock_out"]
    



