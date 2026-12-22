Immer mehr Privatpersonen beginnen ihr Vermögen an den Kapitalmärkten anzulegen und sich mit dem Thema Investieren auseianderzusetzen. Resultierent daraus steigt die Vielfalt von Finanzinstrumenten immens. Dabei wird die Popularität von Optionen und das Handeln mit diesen in den vergangenen Jahren immer beliebter. Ich möchte ich im Rahmen dieses Projektes genauer mit den Knock-out-Optionen befassen und mit Hilfe von maschinellem Lernen eine Engine bauen, die das Risiko von diesen Optionen in den Knock-out zu laufen zuverlässiger und schneller bewerten kann als es die herkömmlichen Vorgehensweisen samt Formeln schaffen. Hauptsächlich besteht das Ziel darin, diese Art von Finanzinstrument zugänglicher für die Ottonormalverbraucher zu machen, indem Risiken klarer und verständlicher aufgezeigt werden. Außerdem möchte in diesem Rahmen die Frage beantworten können ob das Verfahren mit ML bessere Risikoeinschätzungen liefert als es die herkömmlichen Methoden schaffen.

Nach Abschluss des theoretischen Teils weiß ich nun wie ich die Knock-out-Wahrscheinlichkeit berechne und wie diese Art der Finanzinstrumente eigentlich genau funktioniert. Die Reihenfolge Preis, Barriere dann Strike und das in Spezialfällen sogar der Issuer nachzahlen muss finde ich super interessant. Auch wie sich die ganzen Formeln zusammensetzen und dass man letzendlich aus den Basisdaten weitere Daten wie Größe des Hebels usw. ausrechnen kann ist faszinierend. 

Zum Abschluss der Phase 1 fasse ich nochmal das Gelernte zusammen. Der Preis eines Long-Scheins ist Kurs - Strike und der Hebel ist Kurs / Preis. Der Faktor A bestimmt das Puffer zwischen Barriere und Strike. Die Barriere orientiert sich also immer am Strike. Äußert spannen ist, dass sich Dritte an dem Gewinn über den Aufschlag der Bank beteiligen können und teilweise gar nicht mehr so viel für die Bank übrig bleibt. Die Bank gewinnt über den zusätzlichen Aufschlag welcher zusammen mit den Zinsen die die Bank selbst zahlt den Strike nach oben treiben. Ich habe sechs neue Tets implementiert welche verschiedene Fälle testen wie zum Beispiel Long ohne Knock-out oder Short mit Knock-out.

Zu Beginn der zweiten Phase entscheide ich mich dazu die Werte des NASDAQ 100 für meine Trainingsdaten zu verwenden wobei ich den Survivorship-Bias umgehe, indem ich auch bereits aus dem Index gefallene Unternehmen für ihre Laufbahn im NASDAQ 100 berücksichtige

## Abschluss Phase 2 – Datenbasis (Stand 16.11.2026)

Das Universum ist der Nasdaq-100 ab 2015 mit historischer Mitgliedschaft: Für jeden Tag weiß ich, welche Aktien damals im Index waren, auch wenn sie heute verschwunden sind. So umgehe ich den Survivorship Bias. Jede Aktie bekommt eine feste eigene ID, weil Ticker nicht eindeutig sind (FB und META sind dieselbe Aktie, unter DTV liefen zwei verschiedene Firmen). Kurse kommen von Yahoo, die 40 bei Yahoo fehlenden Aktien von EODHD. Bei fünf davon war der Ticker später neu vergeben, dort helfen die `_old`-Codes von EODHD. Den angeblichen Split von SIAL am 22.09.2014 rechne ich bewusst nicht ein, es war die Übernahmeankündigung von Merck KGaA. Bekannte Lücken: FOX, FOXA und LSXMA (etwa 1,5 % der Daten), Dividenden der EODHD-Aktien, Termine der Quartalszahlen. Die ganze Verarbeitung läuft mit einem Befehl (`pipeline.py`).

## Abschluss Phase 3 – Die Formel als Maßstab (Stand 20.12.2026)

Ich schätze die Volatilität auf drei Arten (Schlusskurse, Parkinson aus Hoch und Tief, EWMA) und habe die Barrierenformel mit Drift gegen eine eigene Monte-Carlo-Simulation getestet. Als Labels dienen das tiefste Tief und das höchste Hoch der nächsten 1, 5 und 21 Handelstage. Ausgewertet habe ich Barrieren mit 2, 5, 10 und 15 % Abstand, long und short, an jedem fünften Handelstag.

Meine drei Befunde:
1. Mit der Parkinson-Volatilität schätzt die Formel am besten (Brier-Score 0,1105 gegenüber 0,1143 mit Schlusskursen), ist aber insgesamt nur wenig besser als die bloße durchschnittliche Häufigkeit (Brier Skill Score meist 0 bis 0,10).
2. Bei weit entfernten Barrieren unterschätzt die Formel das Risiko deutlich: Wo sie für 21 Tage etwa 2 % angibt, passiert es in etwa 9 % der Fälle. Bei nahen Barrieren liegt sie ziemlich richtig. Der Grund sind die dicken Ränder echter Kursverläufe.
3. Am stärksten unterschätzt sie in ruhigen Marktphasen. Bei Long-Scheinen mit 10 % Abstand und 5 Tagen sagt sie bei VXN unter 20 etwa 1,0 % voraus, tatsächlich waren es 2,9 %. Bei VXN über 30 ist das Verhältnis deutlich kleiner. Die geschätzte Volatilität ist in ruhigen Zeiten niedrig, Kurssprünge kommen aber trotzdem vor.

## Erste Version des Modells (Stand 22.12.2026)

Eine logistische Regression mit den Merkmalen VXN, den drei Volatilitäten, Abstand, Horizont, Richtung, der Vorhersage der Formel und dem Abstand in Volatilitätseinheiten. Training bis Ende 2022, Test ab Februar 2023, mit einer Lücke von etwa 21 Handelstagen, damit die Labels des Trainings nicht in den Test schauen.

Ergebnis auf den Testjahren: Der Brier-Score sinkt von 0,1107 (Formel) auf 0,1092 (Modell). In ruhigen und normalen Phasen hat das Modell die Unterschätzung fast behoben: Das Verhältnis von tatsächlicher zu vorhergesagter Häufigkeit sinkt bei Long von 1,11 auf 1,02 und bei Short von 1,17 auf 1,06. Bei hohem VXN gibt es im Testzeitraum nur 3.888 Fälle, dort ist keine belastbare Aussage möglich. Auffällig: Im Aufwärtsmarkt ab 2023 wurde eher Short unterschätzt, über alle Jahre eher Long. Welche Richtung unterschätzt wird, hängt also von der Marktphase ab.

Die Konsole (`console.py`) zeigt für einen eingegebenen Schein die Knock-out-Wahrscheinlichkeit für 1, 5 und 21 Tage, nach Formel mit drei Volatilitäten und nach Modell.

