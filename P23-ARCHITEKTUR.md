# P23 · Gemeinsame Plattform für Paper-Trading und Forschung

## Entscheidung

Der erste Schritt vereinheitlicht die Auswertung und die Entwürfe. Der bestehende Gateway bleibt die einzige Schnittstelle zum Browser. Die P21- und P22-Worker behalten ihre eigenen Datenbanken, Programme, Prüfpläne und Zeitfenster. Eine Profilrevision kann weder einen Lauf starten noch eine Order senden.

## Stufe 1 im Worktree

| Einstieg | Inhalt | Bisherige Wege |
|---|---|---|
| Übersicht | Archivkurve, Tagesrenditen, Risiko, Stand und Datenqualität | #overview, bisherige Kontoübersicht unter #lab |
| Trading | Paper-Portfolios, Fills und Orderjournal | #portfolios, #execution |
| Strategien | Profile, Regeln, Einstiege, Ausstiege | #profiles, #strategies, #selection, #trailing |
| Forschung | Exportvergleich, historische Studien, Marktphasen, Kandidaten | #comparison, #backtesting, #copy-replay, #regime, #research, #profitability, #intelligence |
| Daten | Markt- und Wallet-Beobachtungen | #markets, #discovery, #smart-money |
| Risiko | Portfolio- und Einzelrisiken | #risk, #risk-lab |
| System | Dienststatus und Konfiguration | #system, #settings |

Die Suche öffnet sich per Strg+K oder Cmd+K. Bestehende Unterpfade wie `#strategies/Einzelkonto` bleiben erreichbar. Die Archivübersicht, der Profilbereich und der eigenständige Vergleich benötigen keinen Live-Stream. Die bisherigen Detailseiten verwenden ihre vorhandenen Schnittstellen.

### Datenfluss

```mermaid
flowchart LR
  A[P21] -->|data| G[Gateway]
  B[P22] -->|data| G
  C[P23 Paper-Engine] -->|Kontrollrechnung| D[Aggregierter Archivbericht]
  D -->|optional und lesend| G
  G --> S[Protokollprüfung und Archivwerte]
  S --> H[Übersicht]
  A -->|export| G
  B -->|export| G
  G --> V[Vergleich auf Anforderung]
  P[Profilentwurf] --> R[Lokale Revisionen]
  R --> J[JSON zur privaten Ablage]
  J -->|Schema und Hashkette| R
```

- `gateway/ui/platform.ts` bildet die freigegebenen Archivwerte auf ein einheitliches Format ab. Exportzeit und letzter historischer UTC-Tag sind getrennte Größen. Die Ansicht zeigt stets genau einen Lauf. Bei Fehlern bleibt der andere verfügbar. Die Übersicht prüft das Protokoll und die Kontoreihen. Eine vollständige Quellenprüfung erfolgt erst im Vergleich.
- Die Säulen laufen in Reihen von je 20 Tagen. Jede Tagesrendite folgt aus zwei aufeinanderfolgenden Kontoständen, einschließlich der Kosten und offenen Positionen. Die Höhe über dem Sockel ist proportional zum Betrag relativ zum größten Tagesausschlag dieser Ansicht. Richtung und Tag sind über Farbe, Auswahl und Schieberegler ablesbar. Höhen zwischen zwei verschiedenen Ansichten sind nicht vergleichbar.
- `gateway/ui/comparison.ts` validiert Code und Plan gegen die festgelegten SHA-256-Werte. Pro Tag müssen UTC-Datum, Quellhash, Funding, Wallet-Gruppe und Fill-Anzahl übereinstimmen. Die beiden Kontrollkurven müssen bei 100 USD beginnen und dürfen pro Tag höchstens 0,000001 USD voneinander abweichen. Die DD-Bremse ist eine eigene P22-Regel.
- Das Archivjahr und der separat kapitalisierte Zusatzzeitraum bleiben getrennt. Monatswerte werden erst nach 30 Tagen ausgewiesen. Beim gemeinsamen Vergleich sind die exportierten Minuten-Maxima der Kontrollen nur verwendbar, wenn beide Perioden die gleiche Länge haben und die Werte innerhalb von 0,0000001 übereinstimmen. Für die Bremse muss die P22-Periode genau das Fenster abdecken. Sonst bleibt der jeweilige Wert offen. Tagesendwerte dienen als zusätzliche Kennzahl.
- Walk-forward und Forward-Tests werden über die bestehenden Ansichten separat behandelt. Versiegelte Ergebnisse gehören weder in den neuen Datentyp noch in die Profilhistorie. Die Übereinstimmung der Kontrollen belegt Reproduzierbarkeit. Sie liefert keine unabhängige Renditebestätigung.

### Profil und Revision

Ein Entwurf verweist auf das P22-Protokoll und eine Referenzregel. Er enthält EUR-Startkapital, Paper-Modus, Kostenumfang, Zielgrenzen und Änderungsgrund. Jede Folgerevision enthält die SHA-256-Kennung ihres Vorgängers. Der Hash schützt vor versehentlichen Änderungen und belegt keine Urheberschaft.

Das Hauptszenario verwendet 200 EUR, das Vergleichsszenario 180 EUR. Gebühren, Funding und Slippage bleiben einbezogen. Serverkosten sind für diese Entwürfe ausgeschlossen. Die historischen 100-USD-Läufe behalten ihre ursprünglichen 12 USD pro Jahr. Eine lineare Skalierung auf die Entwürfe wäre wegen der Kosten und Größenbeschränkungen irreführend.

Die Revisionen liegen im Arbeitsspeicher des Tabs. Vor einem Neuladen die Historie als JSON exportieren. Der Import akzeptiert nur eine vollständige Kette mit demselben Schema und Referenzprotokoll in einem leeren Entwurfsbereich. Keine privaten Journale, Wallets oder Schlüssel in die Begründung eintragen. Importe laufen lokal.

## Abhängigkeiten und Zustände

| Bestehende Dienste | Aufgabe und Grenzen |
|---|---|
| gateway | Anmeldung, Leserechte, Exporte und UI. Neustart beendet bestehende Sitzungen. |
| simulator, lab, market, profit | Getrennte Konten und Marktdaten. Fills, Gebührenmodell und Zeitauflösung je Quelle erhalten. |
| alpha, mission | Lesen Lab und Market. Mission liest auch Alpha. Keine Kontostände verschiedener Kapitalbasen addieren. |
| intelligence, discovery, smart | Forschungsquellen und Wallet-Auswertung. Smart liest Discovery. Privater Eingang von Intelligence bleibt getrennt. |
| backtest, mirror, risklab | Mirror liest backtest_data schreibgeschützt. Risk Lab liest Mirror. Historische Abhängigkeiten vor jeder Ablösung prüfen. |
| trailing, selection, regime | Unabhängige Kontrollen, historische Referenz für P21 und eigene Forward-Zustände. |
| p21, p22 | Separate Tagesprüfungen, Checkpoints und Versiegelung. P22 liest den P21-Export. |

## Lokaler Stand der Konsolidierung

Die [gemeinsame Archivverarbeitung und Paper-Engine](p23/README.md) deckt die Tagesverarbeitung und drei historische Kontrollkonten ab. Die ersten 30 Tage wurden mit den freigegebenen P21- und P22-Archivkurven verglichen. Der lokale Befehl `dashboard` schreibt nach bestandener Kontrollrechnung einen aggregierten Bericht. Der Gateway liest ihn über `P23_REPORT_DIR` und liefert ihn nach Anmeldung unter `/p23/data`. Ohne Konfiguration bleibt der Einstieg ausgeblendet. Der Browser kann keine Rechnung starten. Für den Rückweg reicht es, den Berichtspfad aus der Gateway-Konfiguration zu entfernen. EUR-Entwürfe ohne Betriebskosten bleiben Entwürfe. Der Kontrolllauf verwendet die ursprüngliche Kostenbasis. Eine Ablösung der bisherigen Worker setzt die weiteren Prüfungen voraus.

## Nächste Stufen und Abnahme

1. **Laufregister.** Erst nach Prüfung des jeweiligen Exportformats weitere Adapter hinzufügen. Für jeden Lauf die Profilkennung, Version, UTC-Grenzen, Kapital, Währung, Universum, Ausführungszeitpunkt, Kosten, Testart, Variantenanzahl, Quelldigest, Codehash und Qualitätsbefunde festhalten. Fehlende Angaben explizit als unbekannt behandeln. Nur gleichartige Läufe vergleichen.
2. **Tagesdaten.** Ein begrenzter Import prüft Originalrevision, Manifest, Fills und Funding. Ein UTC-Tag wird erst nach vollständiger Prüfung atomar veröffentlicht. Korrekturen bekommen neue Versionen. Wallet-Ränge dürfen ausschließlich abgeschlossene Vortage verwenden. Lücken bleiben erhalten. Keine interpolierten Preise oder künstlichen Ausführungen.
3. **Gemeinsame Engine.** Der Tagesadapter liefert Marktereignisse an Wallet-Auswahl, Signale, Risikoprüfung, Paper-Ausführung und Kontobuch. Jede Entscheidung erhält ihre Quellzeit und jeder Auftrag einen frühesten Ausführungszeitpunkt nach der Entscheidung. Gebühren, Slippage, Funding und Betrieb getrennt buchen. Für EUR-Profile vor dem ersten Lauf beobachteten Umrechnungskurs, Mindestgrößen, Präzision und tatsächliches Marktuniversum festlegen.
4. **Kontrollvergleich.** Zuerst die bestehenden Regeln unverändert reproduzieren. Gruppen, Kandidaten, Zeitpunkte, Kosten, offene Positionen, Equity und Minutenrisiko vergleichen. Mehrtägige Haltedauer und Hebelwahl bei abgelehnten Kandidaten separat prüfen. Jede fachliche Änderung braucht eine eigene Revision. Offene Abweichungen blockieren eine Migration.
5. **Betrieb.** Forward-Zustände getrennt halten. Studien erst nach regulärem Testende, gesichertem Export und nachgewiesenem Rückweg einzeln ablösen. CPU-Zeit, RAM-Spitzen, I/O und Speicherwachstum vor und nach der Umstellung messen. Die Zahl der Dienste folgt den Messungen.

## Prüfung und Rückweg

`python -B check_p23.py --images` prüft Quellen, Compose, Gateway, Navigation, Revisionskette, UI-Build und isolierte Images. Mit `--exports` folgen beide Offline-Audits und der Vergleich echter Exportpaare. Für die Browserprüfung P21 und P22 umschalten, die Bremse auswählen, Quellen vergleichen, einen Entwurf revidieren und die Historie erneut importieren.

Der erste Schritt benötigt keine Datenmigration. Vor einem späteren Rollout das bisherige Gateway-Image identifizieren und seine Wiederverwendung testen. Ein Rückwechsel betrifft ausschließlich den Gateway. Worker und Volumes bleiben erhalten. Ein Build aus einem normalen Git-Checkout kann wegen der Zeilenenden abweichende Worker-Protokolle erzeugen. Das tatsächlich vorgesehene Image muss vor einer Freigabe mit dem Export übereinstimmen.
