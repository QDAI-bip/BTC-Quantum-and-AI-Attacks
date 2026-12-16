# Sicherheitsinvarianten

Geltungsbereich ist ein korrekt vorab geschützter UTXO. Die vollständige Ableitbarkeit klassischer Schlüssel aus bekannten Public Keys ist eine Modellannahme. Quantitative Sicherheit gegen Quantenangreifer bleibt zu begründen.

| ID | Verbindliche Bedingung |
|---|---|
| I1 | Zwei verschiedene vorab autorisierte Slots mit unabhängigen Geheimnissen. Explizite Domänentrennung und Bindung an Policy, Faktor, Fenster und Referenzidentität, sofern diese als Faktor definiert ist. Ableitung aus drei unabhängigen Seeds ist erst nach Analyse der KDF- und Backup-Annahmen ein Ersatz für einzeln generierte Secrets. |
| I2 | Beide historisch authentifizierten Commitments binden eine kanonische Zahlungsabsicht einschließlich Netzwerk, UTXO, Policy, Fenster, Empfänger, Beträgen, Wechselgeld, Version, Sequenzen und Locktime. Jede Abweichung für Gebühren oder Sponsorinputs braucht eine ausdrücklich beschränkte Regel. |
| I3 | `l <= hA < hB <= u` in der aktiven Historie. Intervallgrenzen und Parameter sind vorab gebunden. Wallet-Reveal erst auf geprüftem Tip `>= u+k`. Die genaue Konsensgrenze für C ist in der Referenz noch offen. Die tatsächliche Sicherheitsgrenze hängt zusätzlich von der geprüften Kettenansicht ab. |
| I4 | Alte Autorisierungen bleiben für ihre ursprüngliche Zahlung verwendbar. Verlust eines C-Reveals, Pruning, Snapshot, Reorg und Referenzwechsel dürfen keine Zahlung umdeuten. Eine begrenzte Historie braucht einen gleichwertigen Archivpfad. |
| I5 | Kein schwächerer Spend- oder Recovery-Pfad. Fallback muss Abweichungen ebenso wirksam ausschließen. Bei dauerhaftem Ausfall darf das Modell keine unbedingte Liveness zusagen. |
| I6 | Historische Mitgliedschaft in echten Records aus der aktiven Kette und Reorg-Undo konsensdeterministisch. Gleiches Ergebnis für Pruned Nodes, vollständige Nodes, Initialsync und Snapshot-Nodes bei identischer gültiger Kette. |
| I7 | Kanonisches ressourcenbegrenztes Format für Parser, maximale Datensätze, Proofs, Zustandszugriffe, CPU und Block-Undo. Policy und Gebührenrechnung bleiben von Konsensregeln unterscheidbar. |
| I8 | Setup, Wechselgeld und Gebührenfinanzierung erhalten den beabsichtigten Schutz auch nach Q-Day. Relay, Miner-Kooperation, Wiederherstellung und Verfügbarkeit sind explizite Betriebsannahmen. |

## Phase 2 · Abgeleitete Prüfkriterien

Für geteilte Blockbelege gelten I1–I8 pro geschütztem Input. Die ursprüngliche Autorisierung trägt exakt eine individuelle Zahlung. Eine gültige kompakte Darstellung muss für jede beteiligte Position einen gültigen vollständigen Einzelbeleg implizieren. Bei gesicherten Einzelbelegen muss dieselbe Zahlung unabhängig von der später bestätigten Teilmenge ausführbar bleiben. Die Kosten einer solchen Einzelbestätigung sind separat auszuweisen. Beide klassischen Signaturen bleiben im Hauptkandidaten erhalten.

Der Elternblock von C muss im Phasenprofil die Höhe u+k erreicht haben. Der von der Wallet geprüfte Präfix bis einschließlich u muss bei jeder späteren Verwendung zur aktiven Kette gehören. Datenabruf, Neuordnung von Witnesses und Teilnehmerausfälle dürfen keine neue Zahlungsabsicht autorisieren. Verfügbarkeit der Einzelbelege vor Reveal ist zusätzliche Betriebsbedingung. [Unabhängige Prüfung](Phase2-Batch-Review-2026-12-10.md)

## Phase 5 · Evidenz zu I2, I4, I6 und I8

I2 und I8 wurden an zwei voneinander unabhängigen Folgezahlungen aus derselben Elterntransaktion geprüft. Der tatsächliche Ausgabeindex bleibt Teil der Zahlungsabsicht. I4 ist für den Restore einer bereits autorisierten Zahlung mit kompletter Sicherung und externer Prüfsicht getestet. Der Prüfeinstieg zu I6 kann den Wallet-Descriptor bei vorab festgelegter Fensterzahl entbehren. Die konsistente Herkunft der Block- und UTXO-Sicht aus demselben realen Elternzweig sowie die weiteren Sicherheitsannahmen von I1–I8 bleiben eigene Nachweispflichten. [Folgezahlungen](../10-Benchmarks/Results/Phase5-Followup-Test-2026-12-11.txt) · [Node-Regeltests](../10-Benchmarks/Results/Phase5-Node-Rule-Test-2026-12-11.txt)
