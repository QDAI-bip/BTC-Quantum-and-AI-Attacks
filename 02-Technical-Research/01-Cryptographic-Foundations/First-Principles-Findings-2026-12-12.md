# BIP Q-Day · Bitcoin-Inherent Temporal Authorization

**Forschungsurteil vom 12. Dezember 2026.** Für einen bereits geschützten Bitcoin-Output ist der Schutz gegen eine nie genehmigte Zahlung unter ausdrücklich benannten Annahmen theoretisch erreichbar. Als Referenz für einen isolierten Core-Versuch ist ein **früher bestätigter Beleg-Output mit einem verbindlichen letzten Block pro Geheimnis** am besten begründet. Es genügt eine Registrierung A vor der Zahlung C. In C wird genau ein temporäres Geheimnis offengelegt. Die gewöhnliche Bitcoin-Signatur bleibt obligatorisch. Die wichtigste ungelöste Betriebsfrage ist die sichere Finanzierung von A bei vollständig kompromittierten klassischen Schlüsseln.

## Für den Projektinitiator

### Alice überweist Bob einen Bitcoin

Alice erhält in Block 99 einen geschützten Coin U über 1,1 BTC. Sie kann erst später entscheiden, wem sie Geld geben möchte. Bei Empfang veröffentlicht sie eine einzige 32-Byte-Festlegung für ihren gewöhnlichen Schlüssel und mehrere verborgene Werte. Der erste Wert gilt für Aufträge bis einschließlich Block 109, der nächste bis 119. Das Beispiel hat insgesamt vier Wahlmöglichkeiten. Die kurze Laufzeit dient der Darstellung.

Alice entscheidet sich für Bob. Sie legt jetzt seine Adresse, einen Bitcoin, ihre eigene geschützte Wechselgeldadresse und die Beträge fest. Aus diesen Angaben, dem genauen Coin und dem ersten Geheimnis berechnet sie einen Prüfwert. Sie erstellt eine kleine Transaktion A, die diesen Prüfwert in einem eigenen, später mit auszugebenden Bitcoin-Output V hinterlegt. A wird in Block 105 bestätigt. Das Geheimnis bleibt bei Alice.

A verwendet im Beispiel einen eigenen Gebühren-Coin über 2.000 sat. Davon werden 1.000 sat als Gebühr von A bezahlt. Die übrigen 1.000 sat bilden V. Mit U und V kann C später 100.000.000 sat an Bob und 9.999.000 sat als Wechselgeld ausgeben. Ihre Gebühr beträgt 2.000 sat.

**Warum wartet Alice bis hinter Block 109?** Noch in 109 könnte jemand mit ihrem Geheimnis einen anderen Auftrag hinterlegen. Alice wartet im Beispiel sechs weitere Blöcke und prüft auf Höhe 115 selbst die Kette. Erst jetzt veröffentlicht sie ihre gewöhnlich signierte Zahlung C, das erste Geheimnis und den kurzen Nachweis seiner ursprünglichen Festlegung. Früheste Bestätigung ist Block 116. Der Sicherheitsabstand von sechs ist eine Rechengröße, keine Finalitätsgarantie.

Ein Bitcoin-Node findet die beiden noch verfügbaren Outputs in seinem normalen Bestand. Er weiß deshalb, dass V in Block 105 entstand. Er berechnet aus der vorgelegten Zahlung und dem offengelegten Geheimnis den erwarteten Prüfwert. Außerdem prüft er, ob genau dieses Geheimnis ursprünglich zur Frist 109 gehörte. Selbst ein Node, der den Blockkörper von 105 längst gelöscht hat, besitzt die nötigen Daten, solange beide Coins verfügbar sind.

Eve kann nun mit Alices offengelegtem Geheimnis einen mathematisch passenden neuen Prüfwert für sich berechnen. Ein neu bestätigter Output wäre aber zu spät entstanden. Für eine spätere Frist müsste Eve ein anderes, noch geheimes Blatt öffnen. Für einen schon vorhandenen früheren Output müsste sie dessen Prüfwert nachträglich auf ihre eigene Zahlung passend machen. Darin liegt der gemeinsame Schutz durch die **ursprüngliche Festlegung** und die **bereits abgeschlossene Historie**.

### Was sich gegenüber dem Intervallvorschlag vereinfacht

Ein eigener Beginn für jedes Zeitfenster ist entbehrlich. Wenn Alice kurz vor 109 eine Zahlung plant, kann sie direkt das bis 119 gültige Geheimnis verwenden und A bereits in 108 bestätigen lassen. Die Wartezeit richtet sich dann nach 119. Das vermeidet einen unnötigen Grenzfall. Ein einziger dauerhaft gültiger Prüfschlüssel mit frei verschiebbarem Enddatum wäre unsicher.

Die Kette muss keinen Sieger unter allen früheren Meldungen bestimmen. Der Validator braucht nur den verbrauchten Beleg V und den ursprünglichen Coin U. Ein zweiter Zeitzeuge B, ein zusätzliches Signaturverfahren und ein dauerhaftes Verzeichnis aller Freigaben entfallen. Der Merkle-Pfad im Witness belegt die Zugehörigkeit des Geheimnisses zu Alices ursprünglicher Festlegung. Den früheren Block von A muss er nicht beweisen.

### Wann der Schutz endet

- Ersetzt ein Reorg nach Offenlegung Block 109, kann dort ein anderer Auftrag erscheinen, selbst wenn A in 105 bestehen bleibt. Der maßgebliche Bereich reicht bis zum letzten zulässigen Block.
- Gibt Alice zwei verschiedene echte Zahlungen unter demselben Geheimnis frei, können beide zulässig sein. Nur eine kann U verbrauchen. Die letzte Wahl hat keinen garantierten Vorrang.
- A braucht eigene verfügbare Mittel. Ein gewöhnlicher, ungeschützter Gebühren-Coin kann im unterstellten Szenario schon vorher verloren gehen. Ein unbrauchbar gewordener V kann dauerhaft gebunden bleiben.
- Nach dem letzten Endpunkt besteht ohne rechtzeitig hinterlegten gültigen Auftrag kein vorgesehener Ausweg. Die Wiederherstellung braucht mehr als den Seed, insbesondere den Zahlungstext und die Kenntnis bereits herausgegebener Freigaben.

## Für Entwickler und Kryptografen

| Entscheidungsfrage | Ergebnis |
| --- | --- |
| 1 · Tragende Bitcoin-Eigenschaften | Tatsächlicher Outpoint, Coin mit Wert, Script und Höhe, aktive Zweigordnung, Einmalverbrauch, SHA-256, Witness, nLockTime und vollständige gewöhnliche Signaturprüfung. [Bestandsaufnahme](../06-Consensus-and-Validation/Native-Mechanisms-2026-12-12.md) |
| 2 · Einfacher als disjunkte Intervalle? | Einseitige Endpunkte genügen. Ein einziger Endpunkt spart den Baum bei begrenzter Wahlfrist. Eine gesonderte A entfällt bei einem ohnehin vorhandenen eigenen Träger nach der Wahl. Ein C ohne jedes frühere zahlungsabhängige Ereignis scheitert unter der Übertragbarkeitsannahme. [Varianten](Candidate-Architectures-2026-12-12.md) |
| 3 · Welche Core-Funktionen? | AccessCoin, CheckTxInputs, IsFinalTx, UpdateCoins, DisconnectBlock, TaggedHash und die BIP-340/341-Bausteine. Die Digest-Vorbereitung erfordert bewusste Einbindung. [Codepfade](../06-Consensus-and-Validation/Implementation-Feasibility-2026-12-12.md) |
| 4 · Zusätzliche Kryptografie | Private, von der klassischen Berechtigung unabhängige Werte, konkrete Hashdomänen und Bindung von E. Ein geordneter Baum ermöglicht viele getrennte Rechte unter einem Lock. Die zeitliche Regel trägt eigenständige Sicherheit. [Grundlagen](Fundamental-Principles-2026-12-12.md) |
| 5 · Unvermeidbare Konsenswirkung | Durchsetzung der ursprünglichen Berechtigung, des tatsächlichen Effekts und der vor Offenlegung geschlossenen Einschreibemöglichkeit auf jedem Pfad. In diesem Profil müssen U und V gemeinsam ausgegeben werden. |
| 6 · Eingriff | Eine neue native Witness-Version mit zwei erkennbaren Formen erscheint als Soft Fork möglich. Das bestehende Transaktions-, Block-, UTXO- und Undo-Format reicht. Es entstehen zusätzliche normale Beleg-UTXOs. Der Prüfungskontext reicht über den normalen Script-Cache hinaus. |
| 7 · Sicherheitsannahmen | Verborgene und getrennte Blattwerte, eindeutige Bindung, Sicherheit gegen vorab gewählte Zielwerte auch nach Öffnung, aktive Konsensregeln, korrekte Wallet und stabiler Präfix durch Dⱼ. [Bedingter Beweis](../07-Security-Research/Endpoint-Assumptions-2026-12-12.md) |
| 8 · Grenzen | Kein numerischer Quantensicherheitsbeweis, keine absolute Finalität, keine garantierte Finanzierung, unbeschränkte Lebensdauer oder nachträgliche freie Änderung. Keine allgemeine Zusage für weniger als 300 vB. |
| 9 · Bevorzugte Architektur | Unabhängige Endpunktwerte und bestehender UTXO-Höhennachweis. Gegenüber der vollständigen Erstwahl ist der Aufwand pro Prüfung beschränkt. Gegenüber der nachträglichen Ziffernöffnung entfällt der bekannte Mischangriff unter Blattbindung. Der Preis ist der größere Witness. |
| 10 · Umsetzung | Kanonische Vektoren, isoliertes Paarprädikat, Integration vor Cache und Coin-Verbrauch, Reorg- und IBD-Vergleiche, Wallet-Restore, Kostenmessung und unabhängige Sicherheitsbewertung. [Implementierungsplan](../06-Consensus-and-Validation/Prototype-Plan-2026-12-12.md) |

## Stand der Belege

**Mathematisch** sind die Endpunktarithmetik, die Fallunterscheidung nach der Beleg-Höhe und das frühere [Vorranglemma](../04-Authorization-and-Timing/Priority-Rule-2026-12-11.md) nachvollziehbar. **Kryptografisch bedingt** bleibt der Schluss gegen Umleitung. **Synthetisch** erfüllte das [lokale Modell](Temporal-Model-2026-12-12.py) alle 27 Erwartungen einschließlich mehrerer bewusst zugelassener Gegenfälle. **Praktisch offen** sind unter anderem die Validierung auf einem realen Core-Teststand und die Finanzierung über den gesamten Zahlungszyklus.

Bei vier Endpunkten kosten A und C zusammen rechnerisch **298 vB für ein Ziel oder 341 vB mit Wechselgeld**. Das setzt vorhandene Coins und genau das gerechnete Inputprofil voraus. Mit 65.536 Endpunkten ergeben sich 413 bzw. 456 vB. Kein für den Schutz benötigter Pfad wurde aus der Rechnung entfernt. Eine gesonderte Finanzierungstransaktion oder erneute Versuche kämen hinzu. [Größen und Modellgrenzen](../06-Consensus-and-Validation/Implementation-Feasibility-2026-12-12.md).

**Entscheidung.** Das Verfahren rechtfertigt eine separate Prüfung als Forschungsprototyp. Für einen produktiven Einsatz fehlen insbesondere eine tragfähige Antwort auf I8 für die Gebührenmittel, ein abgesicherter Wiederherstellungsweg und unabhängige Nachweise für Kryptografie und Konsensintegration. Der Arbeitsstand endet vor einer Implementierung in Bitcoin Core. [Fortlaufendes Forschungsprotokoll](../../03-Development-History/11-Research-Journal/Temporal-Research-Log-2026-12-11.md).
