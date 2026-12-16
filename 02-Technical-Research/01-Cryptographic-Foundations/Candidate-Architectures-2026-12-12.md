# Auswahl des Lösungsprinzips

## Was eine eigene Transaktion ersetzen kann

Bei frei nach Funding wählbaren Zahlungen und vollständig kopierbarer Öffnung betrachten wir zwei mögliche Entscheidungen Alice→Bob und Alice→Carol. Bis zur ersten Veröffentlichung von C habe sich der für den Node sichtbare Zustand mit der Wahl überhaupt nicht geändert. Kann Alice in diesem Zustand aus den später öffentlichen Daten beide Zahlungen erzeugen, kann Eve dies unter der angenommenen Signaturbrechung ebenfalls. Weder ein abgelaufener Hashlock noch das nun erreichte Alter von U teilt dem Node mit, welche Entscheidung früher fiel. Ein unbestätigtes C hat keinen belegten Vorrang. Das ist der [begrenzte Ausschluss aus Untersuchung 01](../../03-Development-History/09-Discarded-Approaches/Limits-of-C-2026-12-11.md).

Drei Möglichkeiten umgehen jeweils eine Voraussetzung. Ein vorab festgelegtes Template schränkt die spätere Wahl ein. Ein eigenständig fälschungssicherer Nachrichtennachweis verlegt die Sicherheitswirkung in zusätzliche Kryptografie. Ein passender Output in einem anderen **eigenen**, ohnehin geplanten Vorgang nach der Wahl spart eine separate Transaktion. Er ist funktional die frühere Registrierung. Auch die Ausgabe des bisherigen U als vorbereitender geschützter Nachfolger erfordert einen ersten bestätigten Vorgang. Eine Ein-Transaktions-Lösung mit frei wählbarem Effekt und eigenständig notwendigem Zeitbeitrag ist im untersuchten Modell nicht gefunden. Nutzer müssen weder mit einem anderen Nutzer kooperieren noch einem Miner eine private Vorabübermittlung anvertrauen.

## Kandidaten im Vergleich

| Architektur | Ausschluss einer späteren fremden Wahl | Stärkste Einschränkung |
| --- | --- | --- |
| [Erster authentischer Record](../04-Authorization-and-Timing/Priority-Rule-2026-12-11.md) | Ein authentischer erster Treffer bleibt in jeder Fortsetzung des erhaltenen Präfixes derselbe. Kein Ablaufdatum. | Bei einzeln prüfbaren Tags sind im schlechtesten Fall alle früheren Kandidaten zu prüfen. [Aufwand](../06-Consensus-and-Validation/Historical-Validation-2026-12-11.md) |
| [Geschützter Nachfolger](../../03-Development-History/09-Discarded-Approaches/Protected-Successor-2026-12-11.md) | Der Vorgänger ist verbraucht. Neue Übergänge brauchen unbekannte Urbilder. | Kopierte erste Öffnungen können falsche Zustände setzen und die endliche Wiederholungsreserve erschöpfen. [Gegenbeispiele](../07-Security-Research/Protected-Successor-Review-2026-12-11.md) |
| [Tatsächliche Höhe von V als Obergrenze](../04-Authorization-and-Timing/Confirmation-Height-2026-12-11.md) | Die erst nach Aufnahme gewählte Öffnung führt nur zu gleichen oder früheren Höhen. | Der gemeinsame Registrierungsschlüssel wird bekannt. Mehrere Höhenöffnungen desselben Locks können kombiniert werden. [Mischfall](../07-Security-Research/Height-Rule-Review-2026-12-11.md) |
| Ein einziges festes Geheimnis mit einem einzigen D | Ein rechtzeitiger positiver Beleg genügt. | Nach D ist für diesen Coin keine neue Wahl möglich. Das ist die einfachste sichere Vergleichsform bei akzeptiertem letzten Termin. |
| Unabhängige Intervallgeheimnisse gemäß Projektvorschlag | Pro Fenster ist nur der passende Schlüssel nutzbar. Andere Öffnungen lassen sich nicht daraus gewinnen. | Warten bis Fensterende, begrenzte Lebensdauer, bei verspäteter Aufnahme möglicher Verlust des Belegwerts. |
| Gerichtete einzelne Hashkette mit Endpunkten | Eine Öffnung zur Stufe j erlaubt nur frühere Stufen. Kein Pfadbeweis. | Lineare Verifikationsarbeit oder kürzere Reichweite. Ein späterer Wert legt frühere Öffnungen frei und kann alte hinterlegte Aufträge unbeabsichtigt aktivieren. |
| **Unabhängige Endpunkte mit lebendem Beleg-Coin** | Jede Öffnung gehört genau zu einem letzten Belegblock. Freigabe ausschließlich nach dessen Stabilisierung. | Zusätzlicher Input, Zahlungs- und Belegfinanzierung, Baumbeleg und letzter Endpunkt. |

## Auswahl nach Sicherheitsvorrang

Der Vorschlag mit unabhängigen Geheimnissen trägt die Sicherheitsargumentation. Ein Teil der Fensterlogik kann wegfallen. Für den Schutz nach Offenlegung genügt pro Geheimnis eine letzte zulässige Höhe Dⱼ. Die zulässigen Mengen dürfen sich überschneiden. Der [frühere Epochenentwurf](../../03-Development-History/09-Discarded-Approaches/Limited-Horizon-2026-12-11.md) verwendete disjunkte Fenster. Hier kann Alice bei knapper Zeit unmittelbar einen späteren Endpunkt wählen, ohne auf den Beginn eines neuen Fensters warten zu müssen. Jeder Beleg bindet genau einen Endpunkt. Eve kann nach Offenlegung keinen laufenden Endpunkt durch Umnummerieren wählen.

**Konkreter Unterschied.** Bei U in Block 99 und einem Abstand von zehn Blöcken liegen die ersten Endpunkte bei 109 und 119. In der disjunkten Variante darf ein Record für S₂ erst ab 110 zählen. In der einseitigen Variante darf Alice ihn bereits bei 108 bestätigen lassen. Sie muss mit der Öffnung von S₂ in beiden Fällen bis zur Stabilisierung von 119 warten. Ein Record für S₁ in Block 110 ist in beiden Varianten verspätet. Die einseitige Regel vergrößert die Menge früherer möglicher Zielwerte für vorbereitete Treffer. Diese Kosten gehören in die kryptografische Bewertung.

### Wo genau die Unabhängigkeit hilft

Die Voruntersuchung mit drei Stellen legte in C Bestandteile gemeinsamer Ketten offen. Bei zwei Offenlegungen zur Höhe 950.271 und 950.272 ergab sich daraus ein Nachweis für Höhe 952.319. Im neuen Profil gibt ein Blatt nur Sⱼ und Hashwerte von Geschwisterteilbäumen preis. Die vollständige Bindung von Position, Index und Policy verhindert die Zusammensetzung verschiedener Höhenrechte unter den Hashannahmen. Ein späterer Sₗ-Schlüssel soll auch nach vielen Offenlegungen verborgen sein. Frühere *offengelegte* Rechte bleiben für ihre frühere Wahl nutzbar.

Die Geheimnisse können unabhängig zufällig erzeugt und gesichert werden. Ein einzelner zusätzlicher zufälliger Wallet-Seed mit domänengetrennter, pro Coin und Index eindeutiger PRF-Ableitung liefert rechnerische Trennung. Bei Masterverlust sind alle Werte betroffen. Genau **ein** temporärer Wert je Ausgabe wird vorgezeigt. Der Baum ist durch mehrere unabhängige Wahlgelegenheiten bei konstantem Lock begründet. Für einen einzigen Termin entfällt er. Die klassische Signatur bleibt jeweils erhalten.

## Technisches Referenzprofil für die weitere Prüfung

Hier wird bewusst ein enges Profil untersucht. Netzkennung G, Profilkennung, N=2^m Endpunkte, Abstand w>0, Sicherheitsabstand k und Hashdomänen sind vorab gebunden. Zur Reproduzierbarkeit verwendet das Modell m=2, w=10 und k=6. Die größeren Beispiele sind Rechenprofile. Kein Parameter ist eine Mainnet-Empfehlung. H_tag bezeichnet BIP-340-Tagged-SHA256 mit unterschiedlichen festgelegten Rollen. G ist der Genesis-Hash in Wire-Reihenfolge. Alle festen Zahlen werden ohne Vorzeichen little-endian kodiert, der Index j ab 1. P ist der 32-Byte-x-only-Schlüssel. Die Hashfelder sind genau 32 Bytes lang.

    B = H_profile(G || uint32(m) || uint32(w) || uint32(k))
    L_j = H_leaf(B || P || uint32(j) || S_j)
    parent = H_node(left || right)
    R = H_lock(B || P || root(L_1,…,L_N))
    U = natives Programm der neuen Version mit 32 Bytes R

Die Baumform ist vollständig, mit exakt m geordneten Geschwisterwerten. Bit r von j−1 bestimmt auf Ebene r ab dem Blatt die linke bzw. rechte Rolle. Die Wallet legt ausschließlich das fertige Programm vor. Jeder Coin und jedes Wechselgeld verwendet neue Geheimnisse. Der Funding-Outpoint u wird erst später in die Zahlung eingebunden. Keine Selbstreferenz auf die künftige Funding-TXID. Der echte Funding-Block h_U bestimmt einmalig den Ursprung der relativen Endpunkte. Die Regel ist schon im ursprünglichen Lock festgelegt.

    D_j = h_U + j·w
    C.nLockTime = D_j + k                       Höhenmodus, 0 < Wert < 500000000
    C.version = 2                               beide nSequence = 0xfffffffd
    C.vin = [u,v]                               genau zwei native Inputs
    E = H_effect(B || u || value(U) || value(V) || version || nLockTime
                 || sequence[0] || sequence[1] || vollständiger Outputvektor)
    Q = H_receipt(B || R || uint32(j) || S_j || E)
    V = natives Programm derselben neuen Version mit 33 Bytes 0x01 || Q
    C.witness[0] = [P, S_j, sibling_0, …, sibling_(m−1), sig64]
    C.witness[1] = []

Der Ausgabebetrag von V steht vor Erstellung von A fest. u besteht aus der 32-Byte-TXID in Wire-Reihenfolge und uint32(vout). Die Werte sind je 8 Bytes im gültigen Geldbereich. Version, Locktime und Sequenzen sind je 4 Bytes. Der Outputvektor ist mit kanonischer CompactSize-Anzahl und unveränderten serialisierten CTxOut inklusive Scriptlängen gebunden. Die scriptSigs sind leer. Es gibt keinen Annex. Das Format für V ist absichtlich unterscheidbar. V darf nur im vollständig geprüften Paar verbraucht werden. Sein leerer Witness bedeutet keine Freigabe durch jedermann. Die BIP-340-Signatur von Input 0 über das BIP-341-DEFAULT-Schema bindet auch den tatsächlichen v und beide vollständigen Prevouts.

**Zirkelfreiheit.** Die ID von A und ihr Q enthaltender Output sind bei der Berechnung von Q noch unbekannt. E umfasst deshalb den Wert von V, lässt dessen Outpoint und Script aus und bindet alle wirtschaftlichen Ausgaben. Ein wert- und inhaltsgleicher Beleg ist substituierbar, falls auch seine Höhe passt. Die **Berechtigung, der geschützte Outpoint, die Höhengrenze und der Zahlungseffekt** bleiben fest. Soll ausschließlich eine bestimmte A-Instanz gelten, wäre eine weitere Bindung nötig. Die gewöhnliche, im Szenario fälschbare Signatur allein bietet diese stärkere Garantie nicht.

**Wahl des Hashs.** Das frühere Modell verwendete HMAC. Hier genügt als zu untersuchende Annahme die Verbergung und spätere Zielwertbindung einer festen, domänengetrennten Hash-Eingabe. Es gibt eine einzige feste Feldstruktur, keine frei anhängbare Nachricht. Die Annahme ist ausdrücklich Gegenstand der Prüfung. Die Verwendung von HMAC als Alternative würde die nach Preisgabe erforderliche Zielwertbindung ebenfalls nicht automatisch beweisen.

**Verifikation und Rechtfertigung.** Aus C.nLockTime folgt D. Aus D, h_U und w folgt genau ein j. Der Node prüft die Wurzel, die Höhe des tatsächlichen V und Q aus den realen Zahlungsdaten. Damit entfallen ein separates Indexfeld, eine externe Historie, ein zweiter Zeitzeuge B, ein zweites Geheimnis im Spend und eine Vorrangregel. Die [Sicherheitsanalyse](../07-Security-Research/Endpoint-Assumptions-2026-12-12.md) und die [Core-Prüfung](../06-Consensus-and-Validation/Implementation-Feasibility-2026-12-12.md) benennen die Gegenleistungen.
