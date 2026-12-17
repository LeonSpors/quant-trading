# Gemeinsame Archivverarbeitung und Paper-Ausführung

Aus dem Stamm des Worktrees mit Python 3.11 in einer separaten virtuellen Umgebung ausführen. Für die ersten neun UTC-Tage rund 4 GB plus Platz für die temporäre Kontrollrechnung einplanen. Den Pfad ausschließlich für P23 verwenden. Rohdaten, lokale Datenbank und Ausgaben mit Wallet-Aliasen außerhalb der Versionsverwaltung halten.

```powershell
python -m pip install -r p23/requirements.txt
$env:P23_INPUTS = Join-Path $env:LOCALAPPDATA 'quant-p23/archive-v1'
python -B -m p23 fetch --root $env:P23_INPUTS --days 9
python -B -m p23 ingest --root $env:P23_INPUTS --days 9
python -B -m p23 replay --root $env:P23_INPUTS --days 9
python -B -m p23 verify --root $env:P23_INPUTS --days 9
python -B -m unittest -v p23.test_archive
```

Nur `fetch` benötigt im Betrieb Netzwerkzugriff. Die Tageszahl gibt immer die Länge des Präfixes ab dem 18.11.2025 an. Nach einem Abbruch denselben Befehl wiederholen. Bereits vorhandene Dateien werden geprüft. Der Parquet-Hash ist im Manifest verankert. Beim Funding werden Universum, Stunden und endliche Werte geprüft. Die Herkunft des Inhalts zusätzlich anhand der Funding-Hashes der freigegebenen Exporte abgleichen. Eine abweichende Revision in einem frischen Verzeichnis aufbauen.

## Datenfluss

- `ingest` ermittelt die Gruppe vor der Verarbeitung des aktuellen Tages. Die Vorgruppe bleibt nur zur Stornierung ausstehender Signale sichtbar. Marktminuten, Funding, Ereignisse, Lücken und Quellnachweise werden gemeinsam mit dem Ranglistenstand pro UTC-Tag in DuckDB festgeschrieben.
- `replay` liest ausschließlich die Tagespakete. Ein gemeinsamer Signalstrom bedient drei getrennte historische Konten mit jeweils 100 USD. Tag 366 beginnt mit neuem Kapital und fortlaufender Markthistorie. Kürzere Abrufe lassen offene Positionen bestehen.
- Die Bestätigung erfolgt am Ende von Minute +5, der früheste Einstieg am Open von +6. Zeitangaben im Journal sind UTC-Epochenminuten, Tagesstempel Millisekunden. Das Journal erfasst auch belegte Konten. Wie in P22 bestimmt bei Flexibel und DD-Bremse der erste Kandidat den Hebel, auch wenn erst ein späterer Kandidat handelbar ist. Eine Änderung dieser Regel wäre eine neue Revision.
- Bruttoergebnis inklusive offener Positionen abzüglich Gebühren, Slippage, vorzeichenbehaftetem Funding und Betrieb ergibt das Nettoergebnis in USD. Die historischen 12 USD pro Jahr bleiben für die Vergleichbarkeit erhalten. Bei Lücken während einer Position bleibt `minuteDD` leer. `observedDD` und `dailyDD` zeigen den beobachteten bzw. Tagesend-Rückgang als Anteil.
- `verify` baut die Kontrollrechnung aus den Originaldateien in einer temporären Datenbank auf. Abweichungen stoppen die Ausgabe. P21 liefert zwei Vergleichskonten, P22 alle drei. Signal- und Ausführungsfunktionen aus P22 und die zugrunde liegende Fill-Logik werden wiederverwendet. Der Vergleich prüft die Konsolidierung und kann gemeinsame Modellfehler übersehen.

## Abnahme und Grenzen

Die Regression prüft das Quellenprofil der ersten neun Tage gegen den gemeinsamen Prüfwert der freigegebenen P21/P22-Exporte vom 17.12.2026. Die Tests verändern nur Arbeitsspeicher. Vom 18. bis 26.11.2025 gab es 23.403.296 Fill-Zeilen im Universum, 22 Signale und 14 Bestätigungen. Pro Konto war ein Trade abgeschlossen und einer offen. Die Bremse griff noch nicht ein.

Der längere Abgleich vom 18.11. bis 17.12.2025 umfasst 61.023.688 Fill-Zeilen, 78 Signale und 37 Bestätigungen. Die Regression prüft die Quellhashes und alle 31 Kurvenpunkte inklusive Startwert gegen die auf vier Nachkommastellen gerundeten Serverexporte. Am 29.11. fehlten um 08:48 und 08:49 UTC Kurse aller acht Märkte bei offener BTC-Position. Der Minuten-Drawdown bleibt daher unbekannt. Die tägliche Kurve bleibt verfügbar.

Offen bleiben die erste tatsächliche Bremsung, konkurrierende Einstiege mit abgelehntem Erstkandidaten und der Kapitalwechsel nach Tag 365. Kontrollblöcke, Walk-forward und Forward bleiben bei den separaten Workern.

## EUR-Kapitalvergleich

`python -B -m p23 paper --root $env:P23_INPUTS --days 30` rechnet sechs eigenständige historische Paper-Konten für Flexibel, Wallet-Limit und DD-Bremse mit je 180 und 200 EUR. Der Befehl `dashboard` nimmt die aggregierten Ergebnisse nach dem Kontrollvergleich in den geschützten Bericht auf. Entwürfe im Browser starten keine Berechnung.

Der [EZB-Referenzkurs vom 17.11.2025](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=OJ:C_202505659) bewertet das Startkapital einmalig mit 1,1593 USD pro EUR. Es findet kein Umtausch statt. Die USD-Rechnung enthält keine Wechselkosten oder spätere EUR-Neubewertung. Serverkosten sind null. Handelsgebühren, Slippage, Funding und der Mindestwert von 10 USD entsprechen dem Archivmodell. Mengen werden auf die am 17.12.2026 über Hyperliquid `info/meta` beobachteten [Mengenschritte](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size) abgerundet. Historische Änderungen der Präzision sind unbekannt. Die sechs Szenarien nutzen denselben Signalstrom. Die Kontrollkonten bleiben separat.

## Übergabe an das Dashboard

```powershell
python -B -m p23 fetch --root $env:P23_INPUTS --days 30
python -B -m p23 ingest --root $env:P23_INPUTS --days 30
python -B -m p23 dashboard --root $env:P23_INPUTS --days 30
$env:P23_REPORT_DIR = Join-Path $env:P23_INPUTS 'reports'
node test_engine.mjs (Join-Path $env:P23_REPORT_DIR 'dashboard.json')
python -B -m unittest -v p23.test_archive gateway.test_gateway
```

Die Befehle nacheinander ausführen. Der Import benötigt exklusiven Zugriff. `dashboard` führt die Kontrollrechnung selbst aus und ersetzt erst danach atomar `reports/dashboard.json`. Bei einem Abbruch bleibt ein älterer Bericht erhalten. Das Enddatum im Dashboard prüfen. Nur die ersten 1 bis 365 Tage sind zulässig. Der Zusatztest bleibt getrennt.

Nur das Berichtsverzeichnis dem lokalen Gateway lesend zugänglich machen. Der Gateway akzeptiert nach Anmeldung ausschließlich die feste Datei unter `P23_REPORT_DIR`. Die Prüfsumme erkennt Beschädigungen. Die Verlässlichkeit des Berichts hängt von den Schreibrechten auf dieses Verzeichnis ab. Weder Wallet-Aliase noch Einzelaufträge, Rohdaten oder Entwürfe werden übertragen. Bei fehlender Konfiguration bleibt P23 ausgeblendet. Ein beschädigter Bericht führt zu einer Warnung. Aktualisieren liest den Bericht erneut. Es gibt keinen automatischen Hintergrundlauf.
