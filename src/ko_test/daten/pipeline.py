import ko_test.daten.fehlende_daten
import ko_test.daten.kurse
import ko_test.daten.markt
import ko_test.daten.rawToProcessed
import ko_test.daten.stammdaten
from ko_test.daten.zusammenfuerhen import add_id, id_datum, kurs_id, indizes
import ko_test.daten.mitgliedschaft
import ko_test.daten.cik
from ko_test.pfade import DATA
from ko_test.baseline.volatlilitaetsschaetzer import ewma, parkinson, close
from ko_test.baseline.labels import labels

def pipeline():
    d1 = id_datum()
    d2 = add_id()
    d2 = d2.sort_values(by=["id", "Date"], ascending=[True, True])
    d2 = close(d2)
    d2 = parkinson(d2)
    d2 = ewma(d2)
    d2 = labels(d2)
    datensatz = kurs_id(d1, d2)
    datensatz = indizes(datensatz)
    return datensatz
    

if __name__ == "__main__":
    ko_test.daten.mitgliedschaft.main()
    ko_test.daten.cik.main()
    ko_test.daten.stammdaten.main()
    ko_test.daten.kurse.main()
    ko_test.daten.markt.main()
    ko_test.daten.fehlende_daten.main()
    ko_test.daten.rawToProcessed.main()
    dataset = pipeline()
    dataset.to_parquet(DATA / "processed" / "datensatz.parquet")
    