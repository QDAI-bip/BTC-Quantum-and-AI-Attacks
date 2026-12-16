# Verworfene und zurückgestellte Ansätze

## Phase 5 · Eingrenzung des Solo-Ziels

Die alleinige Optimierung von Signaturen oder Archivzeugen im Vier-Transaktionen-Referenzformat scheidet als Weg zu einem ungeteilten Gesamtaufwand unter 300 vB aus. Die vier Basisrahmen belegen bereits mindestens 351 vB. Die belegte Archivkompression bleibt als eigene Verbesserung verwendbar. Vorhandene öffentliche Blockhashes allein belegen keine zahlungsspezifische Freigabe. Die ECDSA-Alternative bleibt eine gesonderte, unvalidierte Policy. [Untergrenzen und Trägervergleich](../08-Optimization/Phase5-Solo-Costs-2026-12-11.md)

## Frühere Ansätze

| Ansatz | Entscheidung und Grund |
|---|---|
| Einfacher Hashlock bzw. zweiter Hash, reine Wartezeit, zeitversetztes A_F/B_F ohne eigene Freigabebindung | Als Ersatz verworfen. Öffentlich gewordene Daten und Zeitfolge allein authentifizieren keine Zahlungsabsicht. |
| Erstes Commitment ohne vorab definierte Berechtigung, frei ausgelöstes Fenster | Verworfen. Unberechtigte Einschreibungen können mit der legitimen Auszahlung konkurrieren oder ihr Zeitfenster beeinflussen. |
| Gemeinsames Master-Secret oder Ableitung aus klassischen Private Keys | Verworfen. Gemeinsamer Kompromittierungspunkt. |
| Feste Reserve-UTXOs und V14-E | Historische Vergleichsmodelle. Zurückgestellt wegen Setup-/UTXO-Last, Erschöpfung und ungeklärter Liveness. |
| Unauthentifiziertes Q bzw. P→P′ ohne Authentifizierung | Verworfen. Herkunft und wirksame Autorisierungsbedingungen fehlen. |
| Freie OTS-/Merkle-Programme und bloße txid-Pfade für Witness-Records | Als Konsensformat bzw. Witness-Authentifizierung verworfen. Getrennte Datenbindungen, eindeutige Form und Kostenlimits erforderlich. |
| P2TR als reiner Script-Pfad ohne zusätzliche Konsensregel | Im vollständigen secp256k1-Bruchmodell verworfen. Der Key Path bleibt relevant. |
| HRK-Chain als transparenter Ersatz für unabhängige Secrets | Zurückgestellt. Spätere Revelations ändern das Wissen über frühere Fenster. |
| Signaturverzicht, Zusammenlegung von A/B, harter Verfall des jüngeren Index | Separate Varianten. Die Gleichwertigkeit mit der eingefrorenen Referenz ist in den Quellen unbelegt. |

Historische Details in Q02 Kap. 5–13, Q08 und Q12/Q13. [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki)

## Entscheidungen aus Phase 2

- Gemeinsame C als allgemeiner Ersatz für separat autorisierte Zahlungen zurückgestellt. Der Verbrauch eines einzigen Co-Inputs entwertet den gemeinsam freigegebenen Spend für alle. Als ausdrücklich atomarer Pfad bleibt sie Vergleichskandidat.
- Einen Kurzzeitring als einzigen Beweisweg verwerfen. Ein alter gültiger Record muss nach Ablauf des Rings weiter prüfbar sein.
- Das Entfernen der klassischen Referenzsignaturen bleibt ohne Gleichwertigkeitsnachweis zurückgestellt. Das bevorzugte Gruppenprofil erhält beide Signaturen je Ausgabe.
- Eine Einsparung durch Zusammenzählen von Policy-Pfaden unabhängig eingerichteter UTXOs ist im untersuchten Baumformat unbegründet. Der gemeinsame Baum muss vor Finanzierung gebunden sein. Gemeinsame Rootbildung allein sichert weder die richtige Einrichtung noch den späteren Datenzugang.
