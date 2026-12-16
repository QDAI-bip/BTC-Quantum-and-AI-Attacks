# Implementierungsplan für einen isolierten Bitcoin-Core-Prototyp

## Untersuchungsziel

Ein Entwickler soll an einem gepinnten Teststand nachweisen können, dass der [Endpunktentwurf](../01-Cryptographic-Foundations/Candidate-Architectures-2026-12-12.md) auf vollständigen und prunenden Nodes dieselben Gültigkeitsentscheidungen trifft. Die [Quellstellen und offenen Grenzen](Implementation-Feasibility-2026-12-12.md) beziehen sich auf v32.1. Die nachfolgenden Funktionsnamen in der Skizze sind Vorschläge. Der Plan setzt für die Implementierung eine eigene Freigabe voraus.

## 1 · Testprofil und unabhängige Vektoren

Testnetzkennung, Testaktivierung, ausschließlich lokale Versionskennung, feste Werte m,w,k und eindeutige Rollentags einfrieren. Für die ersten Vektoren m=2, w=10, k=6 verwenden. Native U-Form mit 32 Nutzbytes und V-Form mit 33 Nutzbytes inklusive Führungsbyte 0x01. Der Profilwechsel darf nie eine alternative Interpretation bestehender U erlauben. Die Version, die konkreten Tags und das Deployment sind keine Mainnet-Festlegung.

Die in [temporal_model.py](../01-Cryptographic-Foundations/Temporal-Model-2026-12-12.py) verwendeten Konstanten und Feldreihenfolgen mit einem unabhängig implementierten Bitcoin-Serializer abgleichen. Für jedes Blatt vollständige Bytes von A, C, Sighash, E, Q, R, Pfad, beiden Coins und erwarteter Entscheidung publizierbar reproduzieren. Test-Private-Keys ausschließlich aus öffentlichen Fixtures. Die Testversion muss von allen auf dem Teststand anderweitig definierten Programmformen disjunkt sein.

**Abnahme.** Bytegleichheit auch bei unterschiedlichen Inputwerten, vout ungleich null, Outputreihenfolge, Locktime-Übertrag und Scriptlängen an CompactSize-Grenzen. Ablehnung bei vertauschter Endianness oder zirkulärer Verwendung der V-TXID. Der heutige Python-Versuch ist eine erste Referenz für kurze Felder.

## 2 · Ein gemeinsames Konsensprädikat

In einer isolierten Arbeitskopie wäre eine kleine eigene Komponente unter src/consensus sinnvoll. Sie erhält dieselbe aufgelöste Coins-Sicht, Kandidatenhöhe und denselben Aktivierungskontext wie die übrige Inputprüfung. Pseudocode für die neue Zusatzbedingung, unter weiterhin verpflichtenden gewöhnlichen Transaktionsregeln

    CheckTemporalPair(tx, coins, H, activation):
        Für inaktive Regel oder Coinbase die bisherige Behandlung verwenden
        Alle Prevouts auf die beiden exakten nativen Formen und ihre Entstehungshöhe prüfen
        Falls keine seit Aktivierung erzeugte Form vorkommt, bisherigen Pfad fortsetzen
        Verlange genau [U,V] und eindeutige Outpoints, bestätigte Herkunft beider Coins
        Verlange für beide Coins Herkunft ab Aktivierung und h_U < h_V < H
        Verlange Version 2, leere scriptSigs, Sequenzen jeweils 0xfffffffd
        Verlange genau [P,S,m Geschwister,sig64] und leeren V-Witness
        Prüfe Längen vor Allokation und k < nLockTime < 500000000
        Verlange H > nLockTime, setze D = nLockTime − k, verlange D > h_U
        Berechne j und Rest aus (D − h_U) geteilt durch w
        Verlange Rest = 0, 1 ≤ j ≤ 2^m und h_U < h_V ≤ D
        Rekonstruiere das Blatt und den geordneten Pfad mit Index j−1
        Verlange R aus dem realen Programm von U
        Bilde E aus den echten Daten, dann Q und vergleiche mit dem Programm von V
        Bilde die DEFAULT-Nachricht von Input 0 mit den beiden realen Prevouts
        Verlange gültige BIP-340-Signatur zu P

Vor jeder Subtraktion den Wertebereich prüfen, in breiter Arithmetik rechnen, w>0 und die Obergrenze von m bereits bei Profildefinition erzwingen. Eine neue Regel muss die Behandlung vor Aktivierung existierender unbekannter Programme ausdrücklich entscheiden. Für einen isolierten Test gelten die neuen Einschränkungen ab Aktivierung ausschließlich für danach erzeugte Formen. Alte gleich aussehende Coins erhalten keinen Schutzanspruch und dürfen keine Rolle als U oder V eines geschützten Paars übernehmen. Eventuell nötige Unterscheidung der Herkunft wirklich anhand der jeweiligen Coin-Höhe treffen. Keine Skriptalternative darf die Pair-Prüfung umgehen.

**Abnahme.** Die gleiche Funktion greift bei U allein, V allein, umgekehrten oder zusätzlichen Inputs sowie bei leerem oder beschädigtem Witness. Falsche Formate werden verworfen. Unbeteiligte Transaktionen behalten ihre bisherigen Ergebnisse. Bei einer einzigen Prüfung für beide Rollen muss die Verknüpfung ihrer tatsächlichen Ausführung ausdrücklich durchgesetzt sein.

## 3 · Blockpfad, Skriptregeln und Ressourcen

Die Paarprüfung nach erfolgreicher Inputauflösung in ConnectBlock und vor UpdateCoins ausführen. Für einen ersten Versuch alle zusätzlichen Prüfungen unabhängig von Script-Cache und Script-Skip durchführen. Den bestehenden Script-Pfad kontrolliert für die aktiven nativen Formen ergänzen, sodass Versions- und Policy-Flags konsistent sind. Kein pauschales Freigeben beliebiger unbekannter Programme. Die UI oder ein lokaler Test von VerifyScript ohne Höhenkontext darf kein vollständiges positives Konsensurteil suggerieren. [ConnectBlock](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L2301-L2378) · [VerifyWitnessProgram](https://github.com/bitcoin/bitcoin/blob/v32.1/src/script/interpreter.cpp#L1774-L1865).

Je Paar genau eine gewöhnliche Schnorr-Prüfung in eine konsensdefinierte Kostenrechnung aufnehmen. Voll belegte Blöcke mit kurzen und maximalen Pfaden, späten Fehlern und variablen Outputgrößen messen. Keine erneute lineare Überprüfung aller Inputs für jeden einzelnen Input. Festen Grenzwert für m und Worst-Case-Blockarbeit erst nach Messung festlegen. Signatur-Digest aus den zugehörigen aktiven Prevouts vorbereiten. Anschließend den parallelen Prüfpfad auf Lebensdauer der Kontextdaten und identische Fehlentscheidungen prüfen.

**Abnahme.** Gültigkeitsgleichheit mit und ohne Cache, parallele Verifikation und Script-Skip. Vollständige Kostenabrechnung für ungültige späte Pfade. Kein ungeklärter Unterschied zwischen Block- und Mempool-Prüfung. Bei fehlendem Budget oder einer Konsensabweichung bleibt der Versuch im Labor.

## 4 · Relay, Reorg und Synchronisation

Die gemeinsame Prüfung im Mempool auf die nächste Blockhöhe beziehen. Die frühere Bestätigung beider Coins ist zwingend. Für Testzwecke Standardness, Solver, Gebührenbetrachtung und Miner-Vorlage explizit für die zwei nativen Formen behandeln. Kein globales Abschalten der Policy für unbekannte Versionen. Bei MaybeUpdateMempoolForReorg die Paarbedingungen für betroffene Kandidaten samt Nachfahren neu auswerten. [Mempool-Reorg](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L280-L365) · [Policy](https://github.com/bitcoin/bitcoin/blob/v32.1/src/policy/policy.cpp#L200-L290).

Auf Regtest synthetisch zwei Zweige mit derselben A-TXID und denselben C-Bytes, aber V auf 109 bzw. 110 erzeugen. Danach U verschieben, nur C entfernen, A entfernen, einen alternativen rechtzeitigen V erzeugen und einen vor Aktivierung erzeugten Prevout vorlegen. Die Alternative nach Ersetzung von 109 ist ein erwartetes Gegenbeispiel zur Präfixannahme. Konsensvalidierung allein kann den Zeitpunkt des Lecks auf dem verlassenen Zweig nicht kennen.

**Abnahme.** Identische UTXO-Ergebnisse nach sequentiellem Connect, Disconnect/Reconnect, Reindex, Pruning, IBD ohne assumevalid und geprüftem Snapshot-Start mit Hintergrundvalidierung. Der Test muss C nach Löschung alter Blockkörper von A prüfen können, solange die Coins vorliegen. Blockvorlage, Relay und Konsens bleiben getrennt messbar.

## 5 · Wallet und Wiederherstellung

Erzeugung und Wiederherstellung einer frischen unabhängigen Quelle je Policy testen. Der Nutzer sieht Zahlung, Gesamtgebühr, eingeplanten Endpunkt, letzte verbleibende Frist und die Folgen einer weiteren echten Freigabe. Die Wallet friert die Felder von E vor A ein und schützt nLockTime vor automatischer Änderung. Sie erkennt V und dessen tatsächliche Höhe. Beim Vorbereiten der gewöhnlichen Signatur darf kein unnötiger Teilnehmer vorab S erhalten. Ein externer Signierer ist für den Versuch entbehrlich.

Vorgesehene Zustände sind vorbereitet, Q herausgegeben, V bestätigt, Frist stabil, Öffnung protokolliert, C herausgegeben und C bestätigt. Ein Disconnect kann den Kettenstatus zurücksetzen. Der Status einer möglichen Offenlegung bleibt monoton. Testabstürze vor und nach jedem dauerhaften Schreibschritt, veraltete Backups, zwei Geräte, verlorener Zahlungstext, mehrere frühere echte Q und unklare Mempool-Lecks sind Pflichtfälle. [Wallet-Transaktionserstellung](https://github.com/bitcoin/bitcoin/blob/v32.1/src/wallet/spend.cpp#L965-L1212).

**Abnahme.** Kein automatisches neues Ziel nach unsicherem Restore. Die erneute Prüfung eines korrekt gesicherten C verlangt keine historischen A-Blockkörper bei vorhandenen Coins. Ohne gesicherte Zahlungsdaten darf der reine Seed-Restore keine vollständige Wiederherstellbarkeit behaupten.

## 6 · Entscheidungsgrenze für eine weitere Entwicklungsstufe

Ein positives Laborergebnis verlangt unabhängige kryptografische Prüfung des vorab wählbaren Q, der Bindung nach Reveal und der Ableitung vieler Blätter, ein quantifiziertes Präfixmodell, tragfähige Finanzierung von A unter klassischem Schlüsselbruch, Behandlung gestrandeter Belege, belastbare Parameter für Laufzeit und Blockkosten sowie eine überprüfte Wiederherstellungsstrategie. Erst dann wären ein öffentliches BIP-Format, Aktivierungsverfahren und eine produktive Integration eigenständige Entscheidungen. Der vorliegende Arbeitsstand endet beim Plan und den isolierten Testdaten.
