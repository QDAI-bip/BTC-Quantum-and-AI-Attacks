# Phase 5 · Was eine unabhängige Einzelausgabe tatsächlich kostet

**Der kompakte Solo-Beleg spart 64 echte Blockchain-Bytes, 64 WU und 16 vB.** Im gemessenen Ein-Fenster-Beispiel kostet eine Zahlung aus einem eigenen geschützten Coinbase-Ausgang einschließlich Setup, beider historischen Einschreibungen und C **938 vB**. Für 1.024 Fenster sind es **1.018 vB**. Für vier getrennte Bitcoin-Transaktionen des Referenzaufbaus schließt bereits eine Untergrenze das Ziel unter 300 vB aus. Die Messung entscheidet nicht über anders aufgebaute Protokolle oder die Sicherheit nach einem vollständigen secp256k1-Bruch.

## Gemessene Transaktionen

Ein einzelnes Mitglied finanziert sich aus einem ihm zustehenden Blockertrag. Die Wallet braucht keinen Mitunterzeichner aus einer Teilnehmergruppe. Beide Miner müssen die Einschreibungen tatsächlich aufnehmen. Setup, A und B sind unterschiedliche Coinbases. Jede enthält einen serialisierten Coinbase-Witness und den SegWit-Commitment-Ausgang des modellierten Blocks. Die zwei Ankerblöcke enthalten jeweils 27 modellierte Transaktions-IDs. Ein historischer Merkle-Pfad enthält fünf Geschwister. Die Auszahlung hat einen Input und zwei 32-B-Programmausgänge. Die Referenzsignaturen stammen aus öffentlichen BIP-340-Testidentitäten. [Messprogramm](../../02-Technical-Research/10-Benchmarks/Phase3-5-2026-12-10-to-2026-12-11/04_Test_Results/phase5_solo_messung.py) · [Vollständige Messreihe](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Solo-Measurement-2026-12-11.txt)

| Unabhängiger Ablauf | Basisbytes | Gesamtbytes | WU | vB |
|---|---:|---:|---:|---:|
| Setup | 145 | 181 | 616 | 154 |
| A oder B, jeweils vollständig | 192 | 228 | 804 | 201 |
| C mit einem Fenster, Vollbeleg | 137 | 1.181 | 1.592 | 398 |
| C mit einem Fenster, kompakt | 137 | 1.117 | 1.528 | 382 |
| **Setup + A + B + C, ein Fenster, kompakt** | **666** | **1.754** | **3.752** | **938** |
| C mit 1.024 Fenstern, kompakt | 137 | 1.437 | 1.848 | 462 |
| **Setup + A + B + C, 1.024 Fenster, kompakt** | **666** | **2.074** | **4.072** | **1.018** |

Die Basiskosten jeder einzelnen Transaktion und die Rundung auf ganze vB gehen in die Summe ein. Die 275,08 vB des früheren 100er-Profils sind ein Durchschnitt bei gemeinsamer Einrichtung und Bestätigung. Der Vergleich 954→938 bzw. 1.034→1.018 vB isoliert die Ersparnis des Codecs bei identischen früheren Transaktionen. Die noch größeren Phase-3-Solowerte verwenden andere Funding- und Blockparameter. [Frühere Benchmarks](Historical-Benchmarks-2026-12-10.md)

## Weshalb die ursprüngliche Autorisierung erhalten bleibt

Bei N=1 besteht jeder A- bzw. B-Baum aus genau einem Blatt. Die beiden Records sind aus der jeweiligen Rolle, der vorliegenden Signatur, dem Schlüssel und der an die tatsächliche Zahlung gebundenen Nachricht berechenbar. 0x52 ersetzt im mitgeführten Archivbeleg das exakt erkannte Coinbase-Ausgangsskript durch einen kurzen Platzhalter. Der Decoder setzt vor der TXID- und Merkle-Prüfung den berechneten A- bzw. B-Record ein. Der ursprüngliche Block, seine Coinbase und die darin enthaltenen Commitments ändern sich dadurch um null Bytes. Andere Felder werden bytegenau erhalten. Der Decoder verwirft mehrdeutige Platzhalter und begrenzt die Länge der expandierten Originaltransaktion. Für ungeeignete Coinbases bleibt der vollständige Beleg verfügbar. [Codec](../../02-Technical-Research/10-Benchmarks/Phase3-5-2026-12-10-to-2026-12-11/06_Research_Tools/solo_wire5.py) · [Grenztests](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Compact-Test-2026-12-11.txt)

Für eine zulässige kompakte Vorlage T und einen festen Rollenrecord K ist die Expansion E(T,K) eindeutig. Der Kompaktprüfer übergibt E mit den unveränderten Geschwisterhashes an denselben historischen Prüfer wie der Vollmodus. Akzeptanz impliziert daher einen konkreten akzeptierten Vollbeleg. In Gegenrichtung lässt sich jeder gültige Vollbeleg mit genau einem geeigneten Skript und ohne kollidierendes Platzhalterskript verlustfrei kürzen. Die Tests bestätigen gleiche C-TXID, verschiedene wtxid, dieselben zwei geprüften Schlüssel-Nachricht-Signatur-Tupel und bytegenauen Restore. Zwei erlaubte Witness-Darstellungen sind beim Gebührenvergleich, bei Relay und bei einer eventuellen Aktivierung ausdrücklich zu berücksichtigen. [Wire-Tests](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Wire-Test-2026-12-11.txt) · [BIP 141](https://bips.dev/141/)

## Untergrenze auch bei anderen Trägern

Das eingefrorene Zeitprofil verlangt einen vor dem Fenster bestätigten Setup-Outpoint, A und B in zwei verschiedenen Blöcken im Fenster sowie C nach Schließung und Sicherheitsabstand. Bei transaktionsgetragenen Einschreibungen sind das vier verschiedene Transaktionen. Schon ein Rahmen mit genau einem Input, einer beliebig kleinen Ausgabe und leerer scriptSig benötigt 60 Basisbytes. Ein eingerichteter 32-B-Programmausgang hebt die Setup-Untergrenze auf 94 Basisbytes. C benötigt mit den vereinbarten zwei Ausgängen 137. Damit gilt **94 + 60 + 60 + 137 = 351 vB** vor jeglichen Witnesses oder Ankerdaten. Sind alle drei Vorbereitungen Coinbases, sind es mindestens **357 vB**. Selbst mit nur einem geschützten 32-B-Ausgang in C blieben im Vier-Transaktionen-Fall mindestens **308 vB**. [Anker und zeitliche Ordnung](../../02-Technical-Research/07-Security-Research/Phase5-Anchor-Costs-2026-12-11.md)

Für zwei hypothetische Träger ohne jeden Transaktionsrahmen lässt sich eine zweite notwendige Bedingung ableiten. Höchstens 299 vB erlauben nach vollständigem 94-vB-Setup und 137 Basis-vB für C noch **272 WU für alles Übrige**. Die beiden offenen 32-B-Geheimnisse, zwei 32-B-Schlüssel, zwei 64-B-Signaturen und das 32-B-Blatt des dritten Slots brauchen schon 288 WU. Selbst kostenlose historische Belege reichten für diese Felder nicht. Ersetzt man die zwei Schlüssel durch ECDSA-Recovery und zählt dafür die zwei weiterhin separat transportierten 32-B-Records, sind wiederum mindestens 288 WU belegt. Bei der gemessenen 154-vB-Einrichtung bleiben nur 32 WU. Im strengen Bruttobudget übersteigen dann schon zwei offene 32-B-Geheimnisse den Rest. Das sind **bedingte Modellgrenzen** für disjunkte übertragene Felder, keine allgemeinen kryptografischen Mindestlängen. [Budgetrechnung](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Remaining-Budget-2026-12-11.txt) · [ECDSA-Variante und Voraussetzungen](../../02-Technical-Research/03-UTXO-Commitments/Phase5-Factor-Binding-2026-12-11.md)

| Möglichkeit | Zulässigkeit und Konsequenz für die nächste Kandidatenauswahl |
|---|---|
| Commitment in einer ohnehin erzeugten Transaktion, einschließlich Coinbase-scriptSig | Kann den zusätzlichen Datenbedarf verkleinern. Bei voller Zurechnung des Trägers gilt die Vier-Transaktionen-Schranke. Die Verwendung eines bereits bezahlten Slots ist separat als marginale Kostenrechnung auszuweisen. |
| Vorhandene Blockhashes als Referenz für A/B | Ein passender Blockhash oder eine Höhe allein trägt keine frühere, zahlungsspezifische Autorisierung der beiden Faktoren. Wenn dieselbe öffentliche Historie mit und ohne ihre Freigabe entstehen kann, belegt eine später berechnete Referenz deren damalige Freigabe nicht. Ein vorab wirklich gebundener Record wäre eine andere Voraussetzung. |
| Selbständiges Blockcommitment außerhalb von Transaktionen | Als neue Architektur offen. Der bestehende 80-B-Header enthält kein frei belegbares 32-B-Feld. Ein Entwurf müsste die Einbindung in die historische Blockvalidierung, die beiden Rollenbindungen, Kosten des vollständigen Trägers und die dauerhafte Nachweisbarkeit festlegen. Der heutige SegWit-Commitment-Weg führt durch die Coinbase. [Headerformat](https://developer.bitcoin.org/reference/block_chain.html#block-headers) · [SegWit-Commitment](https://bips.dev/141/) |
| Setup und A in derselben Coinbase | Widerspricht der im Profil gebundenen Höhenfolge. Zudem hängt A vom tatsächlichen Setup-Outpoint ab, dessen TXID die betreffende Coinbase erst festlegt. [Herleitung](../../02-Technical-Research/07-Security-Research/Phase5-Anchor-Costs-2026-12-11.md) |

## Konsens, Wiederherstellung und Evidenzgrenzen

Der Codec braucht für die Rekonstruktion zwei deterministische Record-Berechnungen. Beide Signaturen werden weiterhin einzeln geprüft. Die Archivdarstellung benötigt weder zusätzliche UTXOs noch einen neuen permanenten Root-Index. Die ursprünglichen Ausgaben, die Aufnahme durch Miner sowie die externe validierte Sicht auf den aktiven Elternzweig mit historischen Merkle-Wurzeln und authentischen Transaktionsanzahlen bleiben erforderlich. Fehlende historische Daten sind vom ungültigen Beleg unterscheidbar. Zwei lokale Geschwisterpfade allein ersetzen diese Angaben nicht. Wallet und Node müssen nach einer Reorganisation die aktuelle Sicht verwenden.

Die Archivmodi sind experimentelle Regeln eines geschützten Witness-Programms. Ein Einsatz erfordert eine durchgesetzte Spendregel mit eigener Versions-/Aktivierungssemantik, begrenzte Validierungsarbeit pro Block, definierte Behandlung der alternativen wtxids und konsistente UTXO-, Pruning- und Snapshot-Pfade. Das Hinzufügen einer neu akzeptierten Kodierung zu einer bereits einschränkend aktivierten Version wäre eine Erweiterung ihres Gültigkeitsbereichs. Eine Soft-Fork-Aussage muss auf das tatsächliche Deployment und dessen Vorgängerregeln bezogen werden. Es ist kein neuer Signaturalgorithmus für die Kompression erforderlich. [Wire-Profil](../../02-Technical-Research/03-UTXO-Commitments/Phase5-Wire-Format-2026-12-11.md) · [Witness-Versionen nach BIP 141](https://bips.dev/141/)

Die Wiederherstellung liest Descriptor und freigegebene C einschließlich aller historischen Belege aus dem Backup. Im kompakten Ein-Fenster-Messbeispiel belegt es 5 + 72 + 3 + 1.117 = **1.197 B**. Es enthält die exakten Reveals und Signaturen im Klartext und muss entsprechend geschützt werden. Es sichert eine bereits autorisierte Zahlung. Der Ersatz verlorener Faktoren, die Verfügbarkeit späterer Fenster und eine aus Seeds wiederhergestellte vollständige Wallet verlangen eigenständige Nachweise. Hash- und Signaturtests liefern keine quantitative Aussage über adaptive Vorberechnung bei vollständigem ECC-Bruch. Die Tests verwenden kontrollierte Daten. Eine Bitcoin-Core-Konsens- oder Mainnet-Validierung ist offen. [Sicherheitsurteil](../../02-Technical-Research/07-Security-Research/Phase4-Assessment-2026-12-10.md)

## Empfänger und Rückgeld als eigenständige Wallets

Im ursprünglichen N=1-Profil wurde der physische Bitcoin-Ausgabeindex gleichzeitig als Blattposition verwendet. Dadurch ist vout=1 selbst bei vorhandenen Belegen für einen Ein-Mitglied-Baum unzulässig. Das Ein-Fenster-Beispiel hat außerdem nach C kein künftiges Einschreibefenster mehr. Seine zwei Zielskripte sind Größen-Fixtures. [Diagnosetests](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Change-Test-2026-12-11.txt)

Das separat gebundene `IndependentProfile` verwendet Blatt 0 für jeden eigenen Ein-Mitglied-Baum. Die tatsächliche TXID und vout werden weiterhin aus den Zahlungsbytes gelesen, gegen den konkreten UTXO verwendet und vollständig im Intent signiert. Eigene Kontext-Domäne, Witness-Modi 0x53/0x54 und Backupversion 2 trennen die neue Policy von vorhandenen Locks. Die Variante ändert die Bedeutung der Blattposition in der vorgeschlagenen Ausgaberegel. Sie benötigt für diese Trennung keine zusätzlichen Wire-Bytes, UTXO-Felder oder Signaturverfahren.

Im verbundenen Experiment finanziert eine 250.000-sat-Coinbase bei Höhe 899.900 eine erste Zahlung in Block 900.026. Der Empfänger erhält 140.000 sat an vout=0 und die Rückgeld-Wallet 100.000 sat an vout=1. Ihre getrennten Policies stehen vor Empfang fest. Beide Wallets nutzen das spätere Fenster j=2 und jeweils zwei eigene bestätigte Records. Beide Zahlungen werden im synthetischen Block 900.066 gegen denselben fortgeschriebenen UTXO-Bestand angenommen. Die Rückgeldzahlung lässt sich samt Originalsignaturen aus dem Backup rekonstruieren. Weder Wallet braucht die Schlüssel der anderen. [Prüfprogramm](../../02-Technical-Research/10-Benchmarks/Phase3-5-2026-12-10-to-2026-12-11/04_Test_Results/test_phase5_folge.py) · [Vier bestandene Tests und Messwerte](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Followup-Test-2026-12-11.txt)

| Getrennt verrechneter Schritt bei vier Fenstern | Rohbytes | WU | vB |
|---|---:|---:|---:|
| Erste Zahlung einschließlich eigener Einrichtung, A und B | 1.818 | 3.816 | 954 |
| Spätere Zahlung des Empfängers mit eigenen A/B | 1.637 | 3.200 | 800 |
| Spätere Zahlung der Rückgeld-Wallet mit eigenen A/B | 1.637 | 3.200 | 800 |
| **Ein Setup, sechs Anker, drei Zahlungen** | **5.092** | **10.216** | **2.554** |

Die beiden Beträge von 800 vB setzen den Empfang der jeweiligen UTXOs durch die bereits berechnete Elternzahlung voraus. Die drei Zahlungen bilden zwei Generationen mit neun verschiedenen öffentlichen Testschlüsseln. Die vier Ausgänge der zweiten Generation wurden im Experiment nicht nochmals ausgegeben. Die Signaturen und Merkle-Belege sind überprüft, die Kettenansicht ist synthetisch.

**Welche Daten braucht der Prüfer?** Beim Backup kommen Profiltyp, Kettenkennung, ρ, N und W aus der Datei. Der zusätzliche Prüfeinstieg `verify_node_payment` verarbeitet dieselben C-Bytes ohne Wallet-Descriptor. Er liest Modus und ρ aus dem Witness. N=1 und der BIP-340-Prüfer sind für diese Regel festgelegt. Kettenkennung, Aktivierungshöhe und W kommen aus den lokal festgelegten Netzwerkparametern. Die Fensterzahl W ist im Lock gebunden, aber nicht als Klarwert im Witness enthalten. Im Experiment ist W=4 für alle drei Wallets fest. Eine abweichende W-Policy bedarf einer entsprechend festgelegten Regel. Es fallen keine zusätzlichen Wire-Bytes, permanenten UTXO-Felder oder Suchen über mögliche Fensterzahlen an. [Wire-Decoder und beide Prüfeinstiege](../../02-Technical-Research/10-Benchmarks/Phase3-5-2026-12-10-to-2026-12-11/06_Research_Tools/solo_wire5.py)

Sieben Tests des neuen Einstiegs bestätigen insbesondere die Ablehnung einer falschen Fensterzahl bei gleicher Merkle-Pfadlänge, eines anderen Netzwerks und einer Änderung von ρ bei unveränderter C-TXID. Der Prüfer unterscheidet fehlende von widersprechenden historischen Belegen. Er benötigt weiterhin Coins, Höhe und historisch validierte Blockmetadaten eines gemeinsamen Elternzweigs. Die Modellschnittstelle nimmt diese Sichten als externe Eingaben entgegen. Der Anschluss an Bitcoin Core und der Nachweis ihrer gemeinsamen Herkunft beim Zweigwechsel stehen aus. [Tests des Prüfeinstiegs](../../02-Technical-Research/10-Benchmarks/Phase3-5-2026-12-10-to-2026-12-11/04_Test_Results/test_phase5_noderegel.py) · [Testprotokoll](../../02-Technical-Research/10-Benchmarks/Results/Phase5-Node-Rule-Test-2026-12-11.txt)

## Reproduktion

Aus dem Projektverzeichnis zeigen diese Aufrufe die vollständigen Transaktionsmesswerte, die Grenzfälle des Codecs und die analytischen Restbudgets. Das Messprogramm gibt mit `--hex` zusätzlich die TXIDs und vollständigen serialisierten Transaktionen aus.

```sh
python3 04_Test_Results/phase5_solo_messung.py
python3 -m unittest discover -s 04_Test_Results -p 'test_phase5_kompakt.py' -v
python3 06_Research_Tools/solo_budget5.py
python3 04_Test_Results/test_phase5_folge.py
python3 -m unittest discover -s 04_Test_Results -p 'test_phase5_noderegel.py' -v
```
