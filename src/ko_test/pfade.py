from pathlib import Path

hier = Path(__file__).resolve()
PROJEKT = hier.parents[2]
DATA = PROJEKT / "data"
CONFIGS = PROJEKT / "configs"
DOCS = PROJEKT / "docs"
merkmale = ["vxn", "vola_cc", "vola_park", "vola_ewma", "Abstand", "Horizont", "Richtung", "Schaetzung_park", "Date", "Label"]