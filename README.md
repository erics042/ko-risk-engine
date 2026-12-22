# Knock-out-Risiko-Engine

Wie wahrscheinlich wird ein Knock-out-Schein in den nächsten 1, 5 oder 21 Handelstagen ausgeknockt? Die Engine vergleicht dafür die Standard-Barrierenformel mit einem Modell, das auf historischen Kursen des Nasdaq-100 trainiert wurde, und zeigt, wo die Formel das Risiko falsch einschätzt.

**Stand:** erste Version (Dezember 2026), work in progress.

## Ergebnis

Die Barrierenformel unterschätzt das Knock-out-Risiko bei weit entfernten Barrieren deutlich, am stärksten in ruhigen Marktphasen: Wo sie für 21 Tage etwa 2 % angibt, wurden Scheine in etwa 9 % der Fälle ausgeknockt. Eine logistische Regression senkt auf ungesehenen Jahren (ab 2023) den Brier-Score von 0,1107 auf 0,1092 und behebt die Unterschätzung in ruhigen Phasen fast vollständig.

![Kalibrierung der Barrierenformel](docs/kalibrierung.png)

Punkte über der Diagonale bedeuten: Es wurde öfter ausgeknockt, als die Formel vorhergesagt hat.

## Daten

- Nasdaq-100 ab 2015 mit historischer Mitgliedschaft, also auch Aktien, die heute nicht mehr im Index sind (gegen den Survivorship Bias)
- Tageskurse von Yahoo Finance und EODHD, VXN und VIX von FRED
- Die Daten liegen nicht im Repository. EODHD ist kostenpflichtig.

## Benutzung

Voraussetzungen: [uv](https://docs.astral.sh/uv/) und eine Datei `.env` im Projektordner mit `SEC_USER_AGENT` und `EODHD_API`.

```
uv sync
uv run python src/ko_test/daten/pipeline.py     # Daten laden und aufbereiten
uv run python src/ko_test/auswertung.py         # Auswertungstabelle der Formel
uv run python src/ko_test/modelle/training.py   # Modell trainieren
uv run python src/ko_test/console.py            # Schein eingeben, Wahrscheinlichkeiten ausgeben
uv run pytest                                   # Tests
```

## Grenzen

- Tagesdaten: Hoch und Tief sind nur eine Näherung für den Kurs, den der Emittent beobachtet.
- Im Testzeitraum ab 2023 gab es wenige unruhige Tage, für hohe Volatilität ist die Aussage unsicher.
- Termine der Quartalszahlen sind noch nicht enthalten.
- Es fehlen FOX, FOXA und LSXMA (etwa 1,5 % der Daten).

## Nächste Schritte

Walk-forward-Validierung Jahr für Jahr, LightGBM, Quartalszahlen und Trend als Merkmale, Depotsicht mit Szenarien.
