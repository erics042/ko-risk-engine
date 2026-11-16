import ko_test.daten.fehlende_daten
import ko_test.daten.kurse
import ko_test.daten.markt
import ko_test.daten.rawToProcessed
import ko_test.daten.stammdaten
from ko_test.daten.zusammenfuerhen import add_id, id_datum, kurs_id, indizes
import ko_test.daten.mitgliedschaft
import ko_test.daten.cik
from ko_test.pfade import DATA

def pipeline():
    datensatz = indizes(kurs_id(id_datum(), add_id()))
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
    