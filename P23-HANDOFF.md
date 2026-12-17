# P23 · Übergabe zur Konsolidierung von Quant Trading

**Entscheidung vom 17.12.2026:** P21 und P22 weiterlaufen lassen. Jetzt die gemeinsame Auswertung und Datenverarbeitung vorbereiten. Weitere Strategievarianten erst nach den nächsten aussagekräftigen Prüffenstern bewerten. P23 ist der Arbeitsplan für die Konsolidierung. Die Migration steht noch aus.

Branch `codex/p23-konsolidierung` baut auf `features/regime` bei `88dbe99` auf. Commit `d6b2f3d` enthält den P21- und P22-Stand samt Gateway, Dashboard, Compose, Dockerfiles, Prüfskripten und Dokumentation. Laufende Datenbanken und Exporte liegen außerhalb von Git.

## Auftrag für den nächsten Chat

> Lies zuerst diese Datei sowie [P21](code/P21.md) und [P22](code/P22.md). Prüfe Branch, Arbeitsbaum und den aktuellen Stand auf `spors` über Kuberlane MCP ausschließlich lesend. Erstelle eine Übersicht der Dienste, Datenquellen, Speicherorte, Abhängigkeiten, laufenden Tests und Ressourcen. Entwickle als ersten P23-Schritt eine gemeinsame Auswertung der vorhandenen Exporte für identische Zeiträume. Zeige Unterschiede zum letzten vergleichbaren Stand und begründe, welche Ergebnisse bereits belastbar sind. Plane danach die schrittweise Migration mit Kontrollvergleich und Rückweg. Lass bestehende Tests, Protokolle und Volumes unverändert.

### Verbindliche Leitplanken

- Serverzugriff ausschließlich über Kuberlane MCP, Server `spors`. Kein Computer Use. Ziel ist das bestehende [Dashboard](https://quant.spors.dev).
- Nur echte Quelldaten verwenden. Keine synthetischen Testreihen, Zufallsfüllungen, interpolierten Preise oder erfundenen Signale. Paper-Ausführungen und Kostenannahmen klar von beobachteten Marktpreisen trennen. Keine Echtgeldorders.
- Keine neuen Phasen-Unterseiten oder Menüeinträge. Ergebnisse in vorhandene Tabs integrieren. Keine weitere dauerhaft laufende Datenbank und keinen permanenten Container pro Experiment.
- Laufende Forward-Tests unangetastet lassen. Keine Zwischenresultate entsperren, Gruppen verändern, Testzeiten zurücksetzen, Volumes überschreiben oder Dienste pauschal neu starten. Öffentlich freigegebene Statusfelder genügen.
- Diese Übergabe ist kein Deployment-Auftrag. Die hier genannten Messwerte sind datierte Zwischenstände. Vor jeder neuen Entscheidung erneut messen.

## Wo wir stehen

Letzte Bestandsaufnahme über Kuberlane am **17.12.2026 gegen 14:53 Uhr MEZ**. Die Archivtage beziehen sich auf historische UTC-Tage, nicht auf die Laufzeit des Servers. Beide Studien starten am 18.11.2025 mit 365 Archivtagen und anschließend 27 separat kapitalisierten Zusatztagen. Danach beginnt jeweils ein eigener versiegelter 30-Tage-Test.

| Kennzahl | P21 | P22 |
|---|---:|---:|
| Archivfortschritt einschließlich Zusatzzeitraum | 288 / 392 | 95 / 392 |
| Letzter historischer Tag | 01.09.2026 | 20.02.2026 |
| Verarbeitete Fill-Zeilen | 475.824.904 | 172.094.752 |
| Abgeschlossene 30-Tage-Kontrollblöcke | 8 / 11 | 2 / 11 |
| Abgeschlossene Walk-forward-Prüfungen | – | 0 / 9 |
| Bestätigung mit flexiblem Hebel, netto | +52,51 % | +41,55 % |
| Geometrische Monatsrendite | +4,56 % | +11,77 % |
| Maximaler Drawdown | 22,34 % | 9,47 % |
| Abgeschlossene Trades der flexiblen Variante | 61 | 20 |

**Die beiden Spalten decken verschiedene Zeiträume ab.** P22 hatte die Verlustphase des Sommers noch vor sich. Die ersten 95 Tagesquellen stimmten bei Datum, SHA-256, Funding, Wallet-Gruppe und Fill-Anzahl überein. Im direkten Kurvenvergleich über 94 Tage waren alle Tagesstände von Bestätigung 2× und flexiblem Hebel identisch. Diese Reproduktion belegt technische Vergleichbarkeit. Sie liefert keine unabhängige Bestätigung der Rendite.

**Prüfziel:** mindestens 6,18 % geometrisch pro Monat bei einem maximalen Drawdown strikt unter 20 %. Netto bedeutet nach Gebühren, Slippage, Funding und Betriebskosten einschließlich der Bewertung offener Positionen. Beiträge geschlossener Trades sind vor Betriebskosten ausgewiesen. Unter 30 Tagen keine Monatsrendite hochrechnen. Sowohl die feste 2×-Variante als auch die flexible Variante mit 1× oder 2× haben im P21-Archiv die Risikogrenze bereits verletzt. Keine Freigabe für Echtgeld.

### Wesentliche Befunde und ihre Grenzen

Die folgenden Detailanalysen verwenden zusätzlich die geprüften Zwischenstände von **280 Tagen P21** und **86 Tagen P22** am selben Nachmittag. Bei einem neuen Bericht den jeweiligen Stichtag mitführen.

| Beobachtung | Schlussfolgerung für die nächste Prüfung |
|---|---|
| Nach 288 Tagen lag P21 flexibel bei +52,51 % und 22,34 % Drawdown. Feste Bestätigung 2× lag bei +40,51 % und 29,85 %. | Flexibel als Vergleichsregel behalten. Das Risikoziel bleibt verfehlt. Keine Hebelerhöhung ableiten. |
| An den P21-Tagen 141–280 erzielte die Referenz 2× +13,02 %, die feste Bestätigung −6,18 % und flexibel +1,80 %. | Den Nutzen der Bestätigung getrennt nach Marktphase und Zeitfenster prüfen. |
| P22 flexibel erzielte bis Tag 86 aus 19 geschlossenen Trades 45,36 USD vor Betriebskosten. Zwei Shorts auf ETH und BTC lieferten 45,23 USD. | Die übrigen 17 Trades trugen zusammen 0,13 USD bei. Beiträge ausweisen und vollständige Ausschlussläufe getrennt behandeln. Ein abgezogener Gewinn verändert keine Folgepositionen. |
| P21 flexibel bis Tag 280 erzielte auf ETH +72,91 USD, BTC −3,92 USD, SOL −3,48 USD und XRP −5,40 USD. Im frühen P22-Zeitraum fiel die Rendite ohne BTC von 40,89 % auf 3,93 %. | Keine dauerhafte Coin-Sperre aus einer Teilperiode ableiten. Markt, Richtung und Phase gemeinsam prüfen. |
| Bei P21 Bestätigung 2× gewann die tägliche Wallet-Auswahl 5 von 8 Blöcken, zuletzt 2 von 5. P22 flexibel gewann die ersten beiden Blöcke gegen feste Wallets (+5,14 % gegen −6,08 % und +34,87 % gegen −17,69 %). | Kleine Gruppen, unterschiedliche Trade-Zahlen und Datenvorfälle offenlegen. Die Überlegenheit täglicher Auswahl ist offen. |
| Von 41 P21-Einzelausschlüssen erfüllte an Tag 280 keiner beide Ziele. Der kleinste Drawdown lag bei 24,34 %. Das P22-Wallet-Limit reduzierte bis Tag 86 die Rendite von 40,89 % auf 29,36 % bei 8,33 % gegenüber 7,51 % Drawdown. | Prüfen, ob ein Limit wirklich Abhängigkeiten reduziert. Die pauschale Halbierung kostete bisher viel Rendite. |
| P21 Copy + BTC + ETH lag an Tag 280 bei +2,89 % und 27,26 % Drawdown. Copy + Cash lag bei +17,01 % und 20,06 %. | BTC-Trend und ETH-Gegenbewegung als separate Strategien bewerten. Die Ergebnisse kopierter ETH-Trades sind davon unabhängig. |
| P22 hatte an Tag 95 noch keinen durch die Drawdown-Bremse reduzierten Einstieg. | Gleiche Kurven sind bis zur ersten Aktivierung erwartbar. Erst nach tatsächlichen Eingriffen mit der flexiblen Kontrolle vergleichen. |

### Datenqualität und Forward-Tests

- P21 meldete an Tag 280 **keine Rangfolge**. 1.542 betroffene Kontominuten und eine fehlende Signalbestätigung ergaben 1.543 Vorfälle. Alle 247 Stopps waren geklärt. Bei 359 Volumenprüfungen gab es keine abweichende Entscheidung. Beide Volumenberechnungen nutzen dieselben Fills.
- P22 fand bis Tag 86 insgesamt 21.411 fehlende Coin-Minuten bei Aktivität anderer Märkte. 104 weitere Coin-Minuten entsprachen 13 gemeinsamen Minuten ohne beobachtete Fills im gesamten Archiv. Alle acht betroffenen Tage waren Samstage. Eine unabhängige Originalquelle für diese UTC-Zeitfenster prüfen. Die Ursache ist offen. Fehlende Beobachtungen weder als Handelsstillstand werten noch automatisch freigeben.
- Copy Replay (`mirror`) stand bei 1/30 Tagen, planmäßiges Ende 15.01.2027, 00:00 UTC. Trailing, Einstiege (`selection`) und Marktphasen (`regime`) standen bei je 0/30 Tagen, Ende 16.01.2027, 00:00 UTC. Vor jeder neuen Analyse aktuellen Status prüfen.
- P21 und P22 hatten ihre eigenen Forward-Tests noch nicht gestartet. P21 prüft vier feste Varianten. P22 vergleicht unter anderem flexible Positionsgrößen und tägliche Neubewertung innerhalb eines vorher festgelegten Pools von höchstens 24 Wallets. Im Live-Test können keine Wallets außerhalb dieses Pools hinzukommen.

### Nächste Auswertung

1. **P22 ab Tag 120** liefert das erste abgeschlossene Walk-forward-Fenster nach 30 Tagen Vorlauf, 60 Tagen Auswahl und 30 Tagen Prüfung. Vorauswahl anhand der beiden vorherigen Blöcke nachrechnen. Keine nachträgliche Auswahl anhand des Prüfergebnisses.
2. **P21 ab Tag 365 und P22 ab Tag 140** erneut ausführlich auswerten. Den vollständigen Jahreslauf separat ausweisen. Den Vergleich auf den gemeinsamen Zeitraum begrenzen. Falls die Drawdown-Bremse noch nicht ausgelöst wurde, bleibt ihre Wirkung offen.
3. **P22 an den Tagen 240, 264 und 280** auf die Verlustphase und die anschließende Erholung prüfen. Nach Tag 392 den Zusatztest getrennt bewerten. Versiegelte Forward-Ergebnisse erst nach regulärer Freigabe berücksichtigen.

## Warum jetzt konsolidieren?

Auf `spors` liefen 18 gesunde Quant-Container. Der Host hatte vier CPU-Kerne, rund 7,6 GiB RAM mit etwa 3 GiB verfügbar und 29 GiB freien Plattenplatz. Die mittlere Last über fünf Minuten betrug 7,13. Zwei Stichproben zeigten für P21 rund 46 % und P22 rund 35–37 % eines CPU-Kerns. Mission, Market, Profit und Discovery trugen ebenfalls zur Last bei. Mehrere ältere Testdienste waren fast untätig, belegten aber weiter RAM. Das sind Momentaufnahmen. Vor einer Stilllegung CPU-Zeit, RAM-Spitzen, I/O, Netzverkehr und Speicherwachstum über vergleichbare Lastphasen erfassen.

P21 und P22 laden und prüfen denselben Tagesbestand separat, rufen Funding ab, bilden Kerzen, berechnen Wallet-Ränge und Signale und speichern eigene Checkpoints. P22 liest bereits den P21-Export zum Kontrollvergleich. Die doppelte Aufbereitung ist der konkrete Ansatzpunkt. Die unabhängige Reproduktion soll als gezielter Prüflauf erhalten bleiben.

### Zielbild

| Verantwortung | Gemeinsame Aufgabe |
|---|---|
| Gateway und Dashboard | Anmeldung, lesende API, einheitliche Darstellung und Exporte |
| Datenverarbeitung | Tagesquellen einmal verifizieren, normalisierte Kerzen, Fills, Funding und zeitpunktgerechte Wallet-Daten bereitstellen |
| Forschung | Versionierte Strategiekonfigurationen, Backtests, Kontrollgruppen und Walk-forward als begrenzte Jobs |
| Forward-Tests | Getrennte Zustände, vorab festgelegte Regeln und Gruppen, gesperrte Ergebnisse bis zum Testende |
| Portfolio und Risiko | Paper-Konten, Kapital, Ausführungsmodell, Kosten, Risikolimits und Drawdown |
| Analyse | Vergleichbare Kennzahlen, Änderungen seit dem letzten Bericht und begründete Entscheidungen |

Sechs bis acht dauerhafte Dienste sind eine Arbeitshypothese. Maßgeblich sind Messwerte, reproduzierbare Ergebnisse und unabhängige Fehlergrenzen. Die Verantwortlichkeiten können zunächst innerhalb vorhandener Dienste liegen.

### Reihenfolge und Abnahme

1. **Inventar anlegen.** Für jeden Dienst Quelle, Datenformat, Leser, Schreibzugriff, Volume, CPU, RAM, Laufzeit, Kosten des Imports, Lebenszyklus und Abhängigkeiten auflisten. Zwischen dauerhaftem Betrieb, zeitlich begrenztem Job und abgeschlossener Studie unterscheiden.
2. **Gemeinsame Ergebnisansicht zuerst.** Bestehende Exporte lesend einbinden. Pro Lauf Strategie-ID, Version, ursprüngliche Phase, Konfiguration, Code- und Datenhash, Zeitraum, Marktuniversum, Startkapital, Kostenmodell, Ausführung, Testtyp, Variantenanzahl, Datenqualität und Status festhalten. Ein Experiment bleibt über seine Version reproduzierbar.
3. **Vergleichsregeln festlegen.** Prüfen, ob Datenbasis, Startbedingungen, Bewertungszeitpunkt und Kosten übereinstimmen. Fehlen gemeinsame Minutenwerte, maximalen Drawdown für den Vergleichszeitraum als unbekannt kennzeichnen. Tagesstände dürfen nur einen ausdrücklich beschrifteten Tagesend-Drawdown liefern.
4. **Datenaufbereitung bündeln.** Verifizierte Tagesdaten versioniert und atomar bereitstellen. Ranglisten nur aus vorher abgeschlossenen Tagen erzeugen. Originalquellen mit Revision, Pfad und Prüfsumme nachladbar halten. Speicherbedarf und Löschregeln vor einem dauerhaften Rohdatenarchiv messen.
5. **Strategien modularisieren.** Wallet-Auswahl, Einstieg, Richtung, Marktphase, Hebel, Positionsgröße, Cash-Anteil, Stopp, Kosten und Ausführung konfigurierbar machen. Neue Regeln vorab festschreiben. Protokollierte Varianten nachträglich unverändert lassen.
6. **Parallel prüfen.** Altes und neues Verfahren gegen echte identische Tage ausführen. Quellen, Wallet-Gruppen, Signale, Trade-Zeitpunkte, Kosten, Kontostände und Drawdowns vergleichen. Rundungstoleranzen dokumentieren. Jede unerklärte Differenz blockiert die Umstellung des betroffenen Laufs.
7. **Schrittweise umstellen.** Erst nach bestätigter Gleichheit, gesichertem Export, geprüftem Rückweg und Ende aller abhängigen Tests den jeweiligen alten Dienst stilllegen. Bestehende Volumes erhalten. Einsparungen nach der Umstellung erneut messen.

## Einstieg in Code und Betrieb

| Bereich | Dateien oder Schnittstellen |
|---|---|
| Deployment | [compose.paper.yaml](compose.paper.yaml), [compose.private.yaml](compose.private.yaml), Compose-Projekt `quant-paper`, Arbeitsverzeichnis auf dem Server `/opt/quant-trading` |
| P21 | [Worker](code/p21.py), [Engine](code/p21_engine.py), [Audit](code/p21_audit.py), Volume `p21_archive`, intern Port 8780 |
| P22 | [Worker](code/p22.py), [Engine](code/p22_engine.py), [Audit](code/p22_audit.py), Volume `p22_archive`, intern Port 8781 |
| Gemeinsame Logik | [Wallet-Ranking](code/history_wallet.py), [Fills und Funding](code/mirror_data.py), [Ausführung](code/trail_engine.py), [Marktphasen](code/regime_engine.py) |
| Oberfläche | [Gateway](gateway/app.py), [React-Dashboard](gateway/ui/main.tsx). Vorhandene Bereiche Backtesting, Copy Replay, Risk Lab, Trailing, Einstiege und Marktphasen |
| Daten | Geschützte Endpunkte `/p21/data`, `/p21/export`, `/p22/data`, `/p22/export`. Beide Downloads unter Marktphasen → Protokoll. Keine Zugangsdaten oder privaten Exporte einchecken. |

Die Prüfskripte arbeiten offline mit echten, authentifiziert heruntergeladenen Exporten.

```sh
python code/p21_audit.py /pfad/zum/p21.json
python code/p22_audit.py /pfad/zum/p22.json
```

**Vor jedem späteren Rebuild beachten:** Beide Worker versiegeln den Plan und die SHA-256-Werte der Python-Dateien im Image. Die 17 gemeinsamen Python-Abhängigkeiten im laufenden Deployment hatten CRLF-Zeilenenden. Git speichert diese Dateien mit LF. Die neuen P21- und P22-Module im Image hatten LF. Deshalb kann selbst ein inhaltlich identischer Checkout einen anderen Protokollhash ergeben. Die aktiven Images und Volumes beibehalten. Vor einer Migration die Dateihashes des Kandidaten gegen `protocol.code` und den vollständigen Protokollhash gegen `protocol.sha` im jeweiligen Export prüfen. Bei Abweichung die Ursache klären und den Kandidaten isoliert testen. Keine Hashprüfung umgehen und keine Checkpoints zurücksetzen.

## Vorlage für künftige Analysen

> Analysiere den Gesamtzustand von quant.spors.dev über Kuberlane MCP auf spors, ausschließlich lesend und mit echten Daten. Nenne Abrufzeit, historischen Stichtag je Lauf und den gemeinsamen Vergleichszeitraum. Prüfe Datenqualität, Quellen, Kontrollkurven und den freigegebenen Status der Forward-Tests. Vergleiche Strategien mit identischer Datenbasis und Ausführung. Bewerte Nettorendite, geometrische Monatsrendite, maximalen Drawdown, Erholungsdauer, Kosten, offene Positionen, Trade-Anzahl, Gewinnkonzentration, Wallets, Coins, Richtungen und Marktphasen. Trenne Archiv, Zusatztest, Walk-forward und freigegebene Forward-Ergebnisse. Erkläre, was sich seit der letzten vergleichbaren Analyse geändert hat, wo die Evidenz noch fehlt und welche nächsten Prüfungen die Entscheidung ändern würden.

Den Bericht mit einer Entscheidung beginnen. Danach folgen Datenstand und Vergleichstabelle, Ergebnis- und Verlusttreiber, Robustheit, Datenqualität, Ressourcen und nächste Schritte. Jeden Vorschlag mit einer Beobachtung, einer Grenze der Aussage und einem prüfbaren nächsten Schritt verbinden. Bei unklarer Datenqualität keine Rangfolge veröffentlichen.

**Offene Forschung nach der Konsolidierung:** frühere Risikoreduktion, rollierende Gewinnkonzentration, marktphasenabhängige Coin-Auswahl, getrennte Long-/Short-Budgets, Wallet-Qualität und Ähnlichkeit, Wechselrhythmus, adaptive Cash-Reserve, neutrale Marktphasen, Samstagslücken sowie Verlustserien und Erholungsdauer. Erst nach Auswertung der bestehenden Prüfungen priorisieren und unabhängig validieren.
