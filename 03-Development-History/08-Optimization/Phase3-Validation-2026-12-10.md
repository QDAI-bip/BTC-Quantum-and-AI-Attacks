# Phase 3 · Reproduzierbare Validierung

Stand 10.12.2026. **Die 300-vB-Marke ist bei den untersuchten Profilen ausschließlich durch Amortisierung erreichbar.** Das archivgestützte Profil mit unabhängig autorisierten Einzeltransaktionen erreicht bei vollständiger Teilnahme von 100 Wallets **221,78 vB pro Nutzer für A+B+C** und **275,08 vB einschließlich Setup**. Dieselbe Auszahlung für Position 0 kostet bei separater Bestätigung 758 vB für C und 815,32 vB mit ursprünglichen Anteilen. Ein von Anfang an für einen einzelnen Nutzer eingerichtetes Exemplar mit demselben historischen Format kostet 2.065 vB einschließlich Setup und voller Zurechnung beider Coinbase-Träger. Die Modelle belegen keine gleichwertige Gesamtsicherheit.

## Experimentell bestätigte Wire-Größen

Der Serializer erzeugt echte Bitcoin-Transaktionsbytes aus synthetischen Inputs, Outputs und Witness-Feldern. Ein separater Cursor-Decoder liest die Wire-Daten und berechnet die Basislänge unabhängig vom Stripped-Serializer. Die Größen folgen aus 3·Basislänge + Rohbytes und Aufrundung von WU/4 **je Transaktion**. Die verwendeten Skripte und Authentisierungsdaten repräsentieren hypothetische Spend-Regeln. Die Messung belegt Bitcoin-Framing und Gewicht. Verbindlichkeit der Skripte und Annahme durch Bitcoin Core wurden in dieser Umgebung nicht getestet. [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki)

| Position | Basisbytes | Rohbytes | WU | vB |
|---|---:|---:|---:|---:|
| Setup, eine Funding-Eingabe im ML-DSA-44-Größenprofil | 4.394 | 8.135 | 21.317 | 5.330 |
| A und B, zwei vollständige Coinbase-Transaktionen | 384 | 456 | 1.608 | 402 |
| Historische C, 100 eigenständige Transaktionen | 13.700 | 46.004 | 87.104 | 21.776 |
| Summe | 18.478 | 54.595 | 110.029 | 27.508 |

Bei alternativen Coinbase-Größen zählt die Mehrlänge doppelt, in den A/B-Trägern und in den historischen C-Belegen. Die Sensitivität mit je 50 zusätzlichen ScriptSig-Bytes und 8.192 statt 4.096 Transaktionen je Ankerblock ergibt 276,49 vB pro Nutzer. Ein zusätzlicher A/B-Versuch im gleichen Kostenmodell kostet 4,02 vB pro Nutzer. Weitere Gebührenzahlungen, vorgeschaltete Finanzierung und besondere Recovery-Schritte sind fallabhängig. Werden bei der ersten Einrichtung 100 getrennte ML-DSA-Funding-Inputs benötigt, steigt das bevorzugte Modell auf 1.241,07 vB pro Nutzer. Die atomare Vergleichsvariante aus Phase 2 reproduziert 278,78 vB mit Historie bzw. 276,16 vB mit Direktindex. [Wire-Messwerte](../../02-Technical-Research/10-Benchmarks/Results/Phase3-Wire-Size-2026-12-10.tsv) · [Hex-Transaktionen](../../02-Technical-Research/10-Benchmarks/Results/Phase3-Wire-Examples-2026-12-10.tsv)

## Teilmengen und unabhängige Bestätigung

Für eine Teilmenge mit m Teilnehmern und f nicht impliziten Merkle-Geschwistern je Mitgliederbaum gilt im festen Bezugsprofil einschließlich Setup, A und B

`vB/Nutzer = 271,32 + (376 + 24·f) / m`.

Der Faktor 24 vB entsteht aus drei 32-Byte-Geschwistern im Witness. Der Zustandsraum aller Teilmengen mit vorgegebener Kardinalität wurde analytisch über einen Baum-DP ausgewertet. Für jeden Knoten werden die minimalen und maximalen Frontier-Kosten auf beide Kinder verteilt. Ein besetztes Kind braucht einen Geschwisterhash, falls das andere Kind echte Plätze enthält und keine ausgewählten Positionen hat. Bis neun Mitglieder wurde die Berechnung gegen vollständige Enumeration geprüft.

| Auswahl | vB/Nutzer inklusive Setup |
|---|---:|
| 100 Mitglieder | 275,08 |
| 50 benachbarte Positionen | 280,76 |
| 50 alternierende Positionen | 302,84 |
| Ab 16 Mitgliedern bei günstigster Wahl | erstmals unter 300, bei 16 genau 299,32 |
| Ab 53 Mitgliedern bei ungünstigster Wahl | unter 300 für jede Auswahl von mindestens 53 im festen Profil, bei 53 maximal 299,70 |
| Ein Mitglied an Position 0 | 815,32 |

Die Zahlen setzen 100 ursprüngliche Setup- und A/B-Teilnehmer voraus. Bei getrennter Bestätigung aller Wallets werden gemeinsame Beweise in mehreren Blöcken erneut übertragen. Unvollständige ursprüngliche Einschreibung verändert außerdem die anteilige Trägerrechnung. Zusammenhängende Positionen können Merkle-Pfade teilen. Miner oder Teilnehmer können auch eine ungünstige Belegung herbeiführen, ohne die individuelle Zahlungsbindung zu ändern. [Alle Extremwerte](../../02-Technical-Research/10-Benchmarks/Results/Phase3-Occupancy-2026-12-10.tsv)

Im isolierten SHA-256-Modell bestanden 287 nichtleere Teilmengen für Gruppengrößen 1, 5 und 8 jeweils die unabhängige Einzelprüfung sowie direkte und archivierte Gruppenprüfung. Zusätzliche Tests prüfen Voll-, Rand-, alternierende und Einzelbelegung im 100er-Profil. Gruppenpfade werden aus vorhandenen Einzelpfaden aufgebaut. Geprüfte gemeinsame Nachweise liefern die Pfade der anwesenden Mitglieder zurück. Der Entzug eines anderen UTXO ließ die geprüfte Einzelzahlung zu. Innerhalb des Modells blieben Basis-TXID und Zahlungsabsicht beim Wechsel der Witness-Darstellung stabil. Tests prüfen auch falsche Felder, doppelte Slots/Positionen, Höhenränder, geänderte Historienmetadaten und Rückkehr zum ursprünglichen Zweig. Das Modell nimmt bereits validierte aktive Header und ein gültiges UTXO-View an. Eine deterministische Testfunktion ersetzt die Signaturprüfung. Die Tests bestätigen deshalb keine Schnorr-, ECDSA-, Mehrziel- oder Netzwerksicherheit. [Testprotokoll](../../02-Technical-Research/10-Benchmarks/Results/Phase3-Test-Results-2026-12-10.txt)

## Belegsicherung, Gebühren und Zensur

Der eingesetzte lokale Binärcontainer speichert in dem 100er-Beispiel mit Position 0 **2.178 B öffentliche Daten pro autorisierter Zahlung**. Enthalten sind drei Einzelpfade à sieben Hashes, zehn Fensterhashes, zwei 192-B-Stripped-Coinbases, zwei 12er-txid-Pfade und Formatmetadaten. Die Wallet braucht zusätzlich den autorisierten Transaktionskörper, ihre Öffnungen und den gebundenen Kontext. Aktive Header und verifizierte Transaktionszahlen sind unabhängig davon dem Validator zuzuführen. Ein Test stellte den Einzelbeleg nach Entfernen der Gruppenfixture wieder her und prüfte ihn nach Ablauf des direkten Rings. Der erste Gebrauch setzt die vor Offenlegung geprüften historischen Daten voraus. Öffentliche Backup-Kopien ersetzen keine privaten Faktor-Backups. Authentizität folgt aus Verifikation, Verfügbarkeit aus eigener Aufbewahrung oder voneinander unabhängigen Replikaten.

Eine einfache Policy-Sicherung mit sieben Mitgliedshashes plus Fensterwurzel je Fenster beansprucht 262.144 B bei 1.024 Fenstern bzw. 13.464.576 B bei 52.596 Fenstern vor Formatmetadaten und Privatmaterial. Ein Seed kann eigene Fenstergeheimnisse unter der KDF-Annahme rekonstruieren. Fremde Geschwister und Belege für historische Einschreibungen folgen daraus nicht. Eine rotierende Kurzzeithistorie allein würde Dauerverfügbarkeit verletzen. Ein nach Bereinigung arbeitender Node muss beim Direktmodus zwischen abgelaufenen Ankern und fehlenden lokalen Daten unterscheiden. Epochenwurzeln sind ein alternatives analytisches Archivprofil. [Epochenarchiv](../../02-Technical-Research/04-Authorization-and-Timing/Phase2-Historical-Authorization-2026-12-10.md)

Die Wallet benötigt nach bestätigtem A/B und vollständigem Backup keine weiteren Beiträge anderer Wallets. Sie benötigt weiterhin gültige UTXO-Historie, eigene Faktoren und Aufnahme durch einen Miner. Bei 10 sat/vB und archiviertem Einzel-C mit 758 vB wären hierfür 7.580 sat erforderlich. Fix gebundene niedrigere Gebühren lassen sich nicht durch bloßen Austausch des Witness erhöhen. Erneute Autorisierung oder ein geeigneter empfängerfinanzierter Child-Spend kosten eigenen Blockplatz. Das Modell garantiert keine Liveness bei Ausfall eines Ankers, Zensur, verlorenen historischen Daten oder unbezahlbarer Solo-Gebühr.

## Finanzierung und Eingriffe in Bitcoin

| Profil | Vollbatch vB/Nutzer | Zusätzliche Regeln oder Voraussetzungen |
|---|---:|---|
| Hauptentwurf mit ML-DSA-Funding-Größenproxy | 275,08 | Neues Funding-Programm mit PQ-Prüfung. Dazu neues Q-Day-Witness-Programm, blockweite Gruppenprüfung, historische Belege und A/B-Träger. |
| Setup mit klassischem Schnorr vor dem angenommenen Bruch | 265,89 | Setup-Eingabe der Größenrechnung folgt aktuellem Key Path. Setup muss vor dem Bruch final genug und Schutzregel bereits aktiviert sein. Nach Bruch dürfen Auszahlungen keine klassische Umgehung haben. |
| Einrichtung direkt aus Coinbase | 265,89 | Ohne separaten Setup-Input, für tatsächlich vom Miner verfügbare Blockvergütung. Neue Q-Day-Ausgaberegel sowie Festlegung, wie die realen Coinbase-Output-Indizes in die Policy gelangen. Coinbase-Maturity kann Startfenster verzögern. Kein Pfad zur Überführung beliebiger bestehender Guthaben. |
| Setup als autorisierte Ausgabe eines bereits Q-Day-geschützten UTXO | 275,95 | Designtes Folgeprofil ohne neue Signaturprimitive oder separaten ML-DSA-Input. Wire-Dimension des vorausgehenden Solo-Archivs plus eigenes vorgeschaltetes A/B-Paar gezählt. Frühere Einrichtung des Funding-UTXO bleibt eigener Lebenszyklusposten. Setup C muss die tatsächlich angeordneten 101 Ausgaben im Zahlungsdigest binden. |
| Direkter historischer Rootzugriff | 272,20 | Identische Q-Day-Funding- und Gruppenschnittstellen wie in der Hauptrechnung, zusätzlich deterministischer jüngerer Rootzustand und Undo. Archivpfad bleibt für alte Autorisierungen nötig. |
| Atomare gemeinsame C mit Historie | 278,78 | Transaktionsweite Gruppenprüfung ersetzt blockweite Gruppe. Modellierte PQ-Finanzierung für Setup und beide separaten Träger. Verbrauch einer beliebigen Co-Eingabe verhindert diese atomare Auszahlung. |

**Ein postquantenfähiges Signaturverfahren ist damit keine notwendige Voraussetzung für jeden Setup-Pfad.** Einen bereits exponierten Legacy-Input nach vollständigem Bruch erstmals nur durch sein klassisches Spend-Recht zu schützen bleibt unbelegt. Wenn beide Seiten über die gleichen Schlüssel und öffentlichen Daten verfügen, fehlt in diesem Modell ein Eigentumsmerkmal. Früher authentisch gebundene Daten oder andere unabhängige Berechtigungen bleiben erforderlich.

Alle Varianten können die bisherige Stripped-/Witness-Serialisierung weiterverwenden. Der Archivkandidat braucht trotzdem eine neue Witness-Version ohne klassischen Bypass, die gemeinschaftliche Prüfung bei Blockvalidierung, eindeutige historische Coinbase-Träger und authentische Transaktionszahlen auf der aktiven Historie. Relay müsste vollständige Einzelbelege akzeptieren und Blockproduzenten eine zulässige kompakte Darstellung bilden können. Eine neue Witness-Version erlaubt prinzipiell eine verschärfende Aktivierung. Ob das Gesamtpaket mit Core-Validierung, Snapshot, Reorg und beständiger Relay-Policy als Soft Fork eingeführt werden kann, ist offen. Die nTx-Provenienz muss unabhängig von IBD und Pruning sein. Bei tatsächlich neu zu speichernden vier Bytes pro Block ergeben sich analytisch 210.240 B/Jahr reine Zähler, plus Datenbankaufwand. Der Direktpfad braucht zusätzlich einen begrenzten Ring. [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki) · [BIP 34](https://github.com/bitcoin/bips/blob/master/bip-0034.mediawiki) · [Bitcoin Core v30.0, Blockindex](https://github.com/bitcoin/bitcoin/blob/v30.0/src/chain.h) · [Merkle-Berechnung](https://github.com/bitcoin/bitcoin/blob/v30.0/src/consensus/merkle.cpp)

Bei den Anker-Coinbases fallen durch die OP_RETURN-Roots keine langlebigen Nachweis-UTXOs an. Reguläres Setup verbraucht eine Eingabe und erzeugt 100 geschützte UTXOs plus Wechselgeld, netto +100. Hundert C verbrauchen 100 und erzeugen 200, netto +100. Der Nettoeffekt hängt vom Ausgangsbestand und der Vergleichsauszahlung ab. Direkt aus Coinbase werden 100 neue gewöhnliche geschützte Outputs erzeugt, ohne Funding-UTXO zu verbrauchen. Gruppenerfassung und Multiproof-Prüfung benötigen harte CPU-, Speicher-, Witness- und Blocklimits. Das Referenzprogramm ist isoliert und ersetzt diese Integrationstests nicht.

## Reproduktion

Vom Projektordner aus mit Python 3.9 oder neuer, ohne externe Abhängigkeiten.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_Test_Results -p 'test_phase3.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 06_Research_Tools/qday_benchmark.py
PYTHONDONTWRITEBYTECODE=1 python3 06_Research_Tools/qday_benchmark.py --occupancy
PYTHONDONTWRITEBYTECODE=1 python3 06_Research_Tools/qday_benchmark.py --hex
```

Quantitative Quantenbindung, reale Signatur-Integration, Gleichwertigkeit eines Recovery-Pfads, Core-Konsens, belastbare Fee- und Zensurannahmen bleiben offen. Die gemessenen Wire-Werte und die Akzeptanztests werden als getrennte Evidenz geführt.
