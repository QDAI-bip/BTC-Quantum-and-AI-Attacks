# Finanzierung der Registrierung

**Entscheidung.** Der Laborablauf erzeugt zusammen mit dem Hauptcoin U einen eigenen Gebührenvorrat F im selben Funding. F ist ein nativer P2WSH mit einem frischen, vom temporären Zahlungsgeheimnis unabhängigen Zufallswert t und einer gewöhnlichen Signatur. A verbraucht F und erzeugt einen einzigen Beleg V. Dieser Aufbau benötigt keine eigene Transaktion zur Bereitstellung von F. Er bietet vor der Veröffentlichung von A einen zusätzlichen Schutz des Vorrats. Eine Zusage dauerhafter Verfügbarkeit bei vollständig gebrochenen klassischen Schlüsseln folgt daraus nicht.

    F.script = P2WSH(SHA256 <SHA256(t)> EQUALVERIFY <komprimierter Test-Pubkey> CHECKSIG)
    Witness(A) = [ECDSA-Signatur mit SIGHASH_ALL, t, witnessScript]
    value(F) = fee(A) + value(V)
    fee(C) = value(U) + value(V) − Summe der Outputs in C

Das äußere Witness-Programm bindet den SHA-256-Hash des gesamten Scripts. Das innere SHA256-Opcode prüft t. Der zusätzliche Wert dient nur der Reserve. Das für C reservierte Blattgeheimnis wäre hier gefährlich, weil A vor dem Ende seines Fensters bekannt wird. Nach Bekanntgabe des F-Witness könnte ein Inhaber der klassischen Signierfähigkeit auch eine andere F-Ausgabe erfüllen. Schon eine einmalige konkurrierende Bestätigung kann den einzigen Vorrat verbrauchen. U bleibt dabei für den Angreifer unzugänglich. Die Wallet braucht rechtzeitige Aufnahme eines passenden A und muss die Herkunft und Höhe von V selbst prüfen.

| Mögliche Finanzierung | Wirkung und verbleibende Voraussetzung |
| --- | --- |
| Klassischer Vorrat | Kleinste Referenz. U behält seinen Schutz, während F bereits vor der Wahl gefährdet ist. |
| Zusammen mit U empfangener Hashlock-Vorrat | Eine Einrichtung und ein zusätzlicher regulärer Output. Verborgenes t schützt ruhende Mittel. Ein offener Mempool lässt ein Rennen bei der ersten Verwendung zu. Mehrere Vorräte erhöhen die Zahl möglicher Versuche und die Kosten. |
| Vorab vollständig festgelegtes A | Ein Covenant könnte genau einen späteren Übergang erzwingen. Wenn Q beim Funding noch frei wählbar sein soll, kann es in einem einzigen festen A nicht bereits enthalten sein. Eine vorab geleistete klassische Signatur erzwingt keinen exklusiven Übergang. |
| A aus U selbst | Benötigt eine neue Zustandsübergangsregel, die Wert, Schlüssel und Nachfolger bindet. Ein kopierbarer Trigger kann weiterhin eine falsche Festlegung und Gebührenverbrauch verursachen. [Frühere Untersuchung](../../02-Technical-Research/07-Security-Research/Protected-Successor-Review-2026-12-11.md) |
| Bereits anderweitig geschützter Coin bezahlt A | Verschiebt die Voraussetzung auf dessen eigene rechtzeitige Freigabe. Ein früherer eigener ohnehin geplanter Spend kann einen V-Output mittragen, wenn der neue Effekt zu diesem Zeitpunkt feststeht. Das ist eine Einsparung im Einzelfall. |
| Keine Gebühr, Miner oder spätere Gebühr aus C | Eine reguläre Nicht-Coinbase-Transaktion braucht einen vorhandenen Input. C soll erst nach A und Fristschluss erscheinen. Eine gemeinsame Aufnahme von A und C beseitigt die nötige Zeittrennung. Frei verfügbare Blockaufnahme und Drittfinanzierung liefern keine eigenständige Verfügbarkeitsgarantie. |

Ein sicherer Erstempfang vor dem Schlüsselbruch oder eine bereits sicher autorisierte Elternzahlung bleibt Voraussetzung für U und F. Der synthetische Blockertrag im Versuch liefert nur den Anfangszustand. Ein fehlgeschlagener Versuch kann F/V dauerhaft binden und fremde Zensur kann jeden Ablauf verzögern. Für freie Wahl ohne öffentliche Vorwegnahme bleibt die Finanzierung ein offenes Forschungsziel. [BIP 141, P2WSH](https://bips.dev/141/) · [BIP 143, Signatur über den tatsächlichen Betrag](https://bips.dev/143/).
