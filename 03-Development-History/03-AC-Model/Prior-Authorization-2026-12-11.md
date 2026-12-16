# 2 · Eine Ausgabetransaktion C mit einer zuvor bestätigten Transaktion A

## Welche Arbeit kann die Zeit übernehmen?

Eine bestätigte Einschreibung kann belegen, dass eine konkrete Freigabe vor einem bestimmten Punkt der Kette feststand. Diese Reihenfolge kann einen **später offengelegten** Faktor absichern. Ein Kopierer kann anschließend öffentliche Daten verwenden. Er kann ohne einen geeigneten Reorg keine neue Festlegung in einem bereits stabilen und für den Spend maßgeblichen Präfix unterbringen.

Zwei naheliegende Vereinfachungen reichen nicht aus.

- **Nur A und Mindesttiefe.** Ist A allein mit öffentlichen Daten oder einer ebenfalls fälschbaren klassischen Signatur erzeugbar, kann Eve selbst eine Freigabe einschreiben und warten. Bitcoin belegt dann das Alter von Eves Transaktion. Es fehlt eine vorab an U gebundene Eigentümerberechtigung.
- **Geheimes Commitment und offene Registrierungszeit.** Kenne nur Alice zunächst das Urbild s. Sobald sie s in C veröffentlicht, kann Eve eigene Bindungen von s an andere Zahlungen erzeugen. Falls Konsens nur fragt, ob irgendein passendes A genügend Bestätigungen hat, kann Eves nachträgliches A diese Bedingung ebenfalls erfüllen, solange U noch verfügbar ist. Die frühere Bestätigung von Alices A schützt ohne zusätzliche Ausschlussregel nur durch Vorsprung. Ein verzögertes C oder eine Reorganisation können den Vorsprung entwerten.

Eine Regel „erste öffentliche Meldung zu U gewinnt“ kann einen späteren Eintrag ausschließen. Kann aber jeder die erste Meldung für ein öffentlich erkennbares U erzeugen, kann eine fremde Meldung die legitime Ausgabe blockieren. Wird stattdessen der erste **inhaltlich autorisierte** Eintrag ausgewählt, muss die Konsensregel diese Autorisierung früh überprüfen oder eine eindeutige historische Auswahl samt ausreichender Datenverfügbarkeit beweisen. Ein einzelner Inklusionspfad belegt nur, dass ein bestimmtes A vorhanden war. Ein Stichtag zeigt die zeitliche Alternative ohne globales „first seen“ oder negatives Archivprädikat. [Stewart et al., Commit–Delay–Reveal](https://pmc.ncbi.nlm.nih.gov/articles/PMC6030263/), [DropKick, Disclosure und Prioritätsregeln](https://conduition.io/bitcoin/dropkick/), [Sundial, Sealed epochs](https://github.com/yacinealloul/bips/blob/sundial/bip-sundial.md).

## Einfacher zeitlicher Vergleich mit Stichtag

Bei der regulären Einrichtung von U bindet Alice ihren gewöhnlichen Public Key P, einen pro UTXO frisch und unabhängig vom klassischen Schlüssel gezogenen 32-Byte-Geheimwert s über seinen Hash Y und die letzte zulässige Registrierungshöhe H. Öffentlich ist der gebundene Hashwert. Privat bleibt zunächst das Urbild s. H ist öffentlich und stellt eine Sicherheitsgrenze für die Zeit der Registrierung dar.

Alice wählt ihre Zahlung innerhalb der verfügbaren Frist. Sie berechnet D_i aus dem tatsächlichen Spend C wie bei [Variante C allein](Spend-Only-2026-12-11.md#umfang-des-digests), einschließlich des richtigen Prevout-Scripts für diese zeitliche Variante. Ihre Transaktion A trägt ein Commitment auf den konkreten Spend in einem eindeutig erkennbaren OP_RETURN-Output. Der Träger steht damit in einem von der TXID gebundenen Feld. H bestimmt die **letzte Höhe für A**, weder den Empfänger noch den Zeitpunkt, zu dem C nach der Wartezeit bestätigt werden muss.

Illustratives Prädikat. Die Tags sind ASCII, H wird als fester 32-Bit-Wert little-endian kodiert, k ist ein öffentlicher Konsensparameter für den nötigen Abstand. Die Höhenarithmetik erfolgt ohne Überlauf.

```text
Y       = TaggedHash("BIP-Q-Day/secret", s)
R_A     = TaggedHash("BIP-Q-Day/timed-output", P || Y || Uint32LE(H))
M_i     = G || D_i
commit  = TaggedHash("BIP-Q-Day/timed-commit", s || M_i)

AcceptTimed(C, i, candidate_block) genau dann, wenn
  die gewöhnlichen Transaktions- und UTXO-Regeln erfüllt sind,
  der Spend das native geschützte Programm mit R_A ausgibt,
  s, P und H das gebundene R_A nach obiger Ableitung öffnen,
  BIP340.Verify(P, D_i, sig_K) == true,
  A mit einem OP_RETURN-Datensatz für commit im Vorfahren B enthalten ist,
  height(B) <= H,
  height(candidate_block) >= H + k + 1.
```

Der Reveal trägt s und den Inklusionsnachweis für A. Ein Witness-lokaler Wert für Höhe oder Root reicht dafür nicht. Der Vollnode muss den betreffenden Block B im Präfix des **konkret geprüften Elternblocks** nachschlagen. Der feste Abstand bezieht sich auf das **Ende der Registrierung**. Ein bloßer Abstand von A wäre schwächer, wenn später noch ein zweites A registriert werden könnte. Alices Wallet hält s privat, bis es ihren bestätigten Anker und eine Elternsicht mit mindestens Höhe H+k geprüft hat. Konsens kann verhindern, dass C zu früh bestätigt wird. Er kann nicht verhindern, dass ein Wallet C außerhalb des erlaubten Zeitpunkts verbreitet.

**Beispiel.** H sei 950.020 und der illustrative Abstand k=6. Alice registriert ihre konkrete Zahlung an Bob in Block 950.017 und veröffentlicht C frühestens von einem geeigneten Tip auf Höhe 950.026 aus. Der früheste Inklusionsblock für C hat Höhe 950.027. Wenn Eve s dann lernt, kann sie die Hashformel für eine andere Zahlung auswerten. Ein neuer Treffer in Block 950.027 oder später erfüllt die Zeitbedingung nicht. Kopiert Eve Alices altes Commitment, bleibt es an Alices Zahlung gebunden. Umschreiben des Präfixes bis H, vorzeitige Veröffentlichung oder eine hinreichend erfolgreiche Vorbereitung vor H sind die relevanten Gegenfälle. k=6 illustriert die Zählweise und ist keine Sicherheitszusage für Mainnet.

### Formale Restannahme

Sei P_H der zum ersten öffentlichen Reveal von Alice korrekt geprüfte Kettenpräfix bis einschließlich H. Das Sicherheitsargument setzt voraus, dass jeder später für C akzeptierte Zweig denselben P_H enthält. Unter dieser Annahme hat jeder zulässige A-Datensatz schon festgestanden, als Eve s noch nicht kannte. Für eine andere Zahlung mit eigener Nachricht M' muss Eve mindestens eine der folgenden Bedingungen erfüllen.

1. Sie öffnet das feste R_A mit einem anderen Schlüssel, Geheimnis-Commitment oder Stichtag, oder findet ein alternatives Urbild des festen Y.
2. Sie verwendet einen zuvor veröffentlichten Commitment-Wert für die andere Nachricht. Das umfasst einen Digest-Bindungsbruch, einen alternativen Treffer für ein legitimes Commitment und den Treffer auf Vorrat gegen eine beliebige Menge früher eingeschriebener Datensätze.
3. Sie findet vor H ohne Alices Freigabe einen passenden Wert unter der von U gebundenen, noch verborgenen Berechtigung, etwa durch Erraten von s oder durch Kompromittierung des Wallets.
4. Sie täuscht die historische Inklusions- oder Zweigprüfung oder bricht die Annahme über P_H.

Die bloße Möglichkeit vieler vorab eingeschriebener Zufallswerte ist deshalb eine echte Annahme für Parameter und Spielmodell. Vor dem Reveal kann Eve Kandidaten auf s und passende Digests vorbereiten. Nach dem Reveal kann sie viele alternative Digests gegen ihre früheren Werte testen. Ein bindendes 256-Bit-Commitment mit geheimem hochentropischem Urbild soll beides begrenzen. Ein quantitativer Nachweis über zugängliche Datensätze, Vorarbeit und adaptive Quantenabfragen steht aus. Die Analyse unterstellt insbesondere nicht, dass die Suche gegen viele vorab festgelegte Werte genauso teuer ist wie die Suche nach einem einzigen Urbild.

### Aufwand und Verfügbarkeit

- **Konsens.** Ein neuer geschützter Witness-Typ wäre grundsätzlich als Soft Fork möglich. Zusätzlich zu einer gewöhnlichen Signatur braucht er Öffnungs-, Höhen-, Vorfahren- und Inklusionsprüfung. OP_RETURN dient hier als Träger vorhandener Bitcoin-Daten. Die Konsensbedeutung entsteht erst durch die neue Spend-Regel.
- **Bitcoin Core.** Der Pfad durch CheckInputScripts bzw. die zugehörige Inputvalidierung muss den zu prüfenden Elternzweig kennen. Bei historischer Prüfung aus dem Witness muss A in kanonischer Form vorhanden sein. Ein TXID-Merkle-Pfad braucht eine authentische Baumform oder gleichwertige Regeln gegen die Mehrdeutigkeit von Blättern und inneren Knoten. Ein historischer Root allein authentifiziert keine vom Witness behauptete Transaktionsanzahl. Naheliegende Modelle sind ein selbstenthaltener eindeutiger Beleg oder ein Beleg gegen unabhängig validierte Blockindex-Metadaten. Bei vollständig verarbeiteten Blöcken speichert Core nTx. Pruning und ein Snapshot-Start können unterschiedliche Datenverfügbarkeit bewirken und dürfen keine unterschiedliche Konsensgültigkeit bewirken. Ein konkretes Belegformat und Snapshot-Verhalten bleiben offen. [Bitcoin Core v32.1, Blockindex](https://github.com/bitcoin/bitcoin/blob/v32.1/src/chain.h#L40-L118), [Bitcoin Core, ConnectBlock und DisconnectBlock](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L1993-L2425), [BIP 54, Merkle-Mehrdeutigkeit](https://bips.dev/54/).
- **Zusatzlast.** A muss übertragen und bestätigt werden. C muss die Öffnung und den historischen Beleg tragen, sofern der Node dem Konsens genügende Daten nicht bereits hält. Eine Inklusionsprüfung allein verlangt kein dauerhaftes globales Register früherer A. Eine Variante mit einem solchen Register müsste dessen Speicherung, Undo und Reindex mittragen. Mempool und Script-Cache müssen bei neuen Elternzweigen veraltete positive Ergebnisse verwerfen.
- **Liveness.** Die Frist kann durch Zensur, verlorene Belege, unbestätigte Finanzierung oder einen Bedienfehler verstreichen. Eine nach H erstmals gewählte Zahlung ist in dieser Referenzform nicht autorisierbar. Ein verlorener oder nach Reveal ersetzter Commit darf nicht durch einfaches Neuverwenden von s gerettet werden. Die spätere Änderung von Gebühren oder Empfänger würde vor dem Reveal schon eine passende rechtzeitige Einschreibung benötigen. Mit genau einem A, das genau eine Zahlung bindet, ist keine solche zweite Eingabe verfügbar. Ein sicherer Wiederholungs- oder Wiederherstellungsweg ist separat zu begründen.

Ein A ohne festen Stichtag könnte die Zahlung zu beliebiger Zeit bindend einschreiben, wenn sein Inhalt schon einen eigenständig verifizierbaren, dauerhaft unfälschbaren Nachweis über die tatsächliche spätere Zahlung trägt. Das ist die unabhängige Prüfung aus Variante 1, hier auf zwei Transaktionen verteilt. In diesem Fall ist eine historische Aufnahmeprüfung für das reine Umleitungsverbot redundant. Die Reihenfolge wäre nur für ein zusätzliches, ausdrücklich gewünschtes Zeitkriterium gerechtfertigt.

## Angriffsmatrix in der verlangten Reihenfolge

Für **C mit A** gilt die Spalte ausschließlich für das Prädikat mit Stichtag. „Akzeptiert“ meint Konsensgültigkeit unter den aktiven Regeln und verfügbaren Inputs. Relay und tatsächliche Blockaufnahme sind gesondert.

| Angriff | 1 · C allein | 2 · C mit einem bestätigten A |
| --- | --- | --- |
| **Precomputed Authorization Attacks** | Eigene Schlüssel und Nachweise können auf Vorrat erzeugt werden. Der Ziel-Output verlangt das bereits gebundene Schlüsselpaar. Eine gewöhnlich signierte Transaktion auf Vorrat hat keinen unabhängigen Nachweis. Die Beweispflicht umfasst Mehrzielarbeit, Fälschung nach legitimen Signaturen und vorbereitete Digest-Kollisionen. | Eigene oder zufällige Commitments können vor H bestätigt werden. Die Prüfung erwartet zugleich eine Öffnung der bei Einrichtung gebundenen Berechtigung und einen passenden Nachrichtenwert. Effektive Angriffe über viele registrierte Werte bleiben für die quantitative Analyse relevant. |
| **Kopieren offengelegter Autorisierungsdaten** | Kopieren von proof lässt den genehmigten Effekt bestehen. Eine andere Nachricht benötigt eine Fälschung oder eine verletzte Bindung. Der private Signierschlüssel bleibt im normalen Betrieb verborgen. | Nach Reveal ist s vollständig bekannt. Kopierte ältere Records sind auf ihre Nachrichten festgelegt. Eine Umleitung verlangt einen passenden anderen schon vor H vorhandenen Record oder einen Bruch von Bindung oder Präfix. |
| **Konkurrierende Transaktionen im Mempool** | Eine Konkurrenz allein mit neu erzeugter klassischer Signatur ist konsensungültig. Ob andere Nodes C sehen und weiterleiten, ist von der Gültigkeit unabhängig. Zwei tatsächlich genehmigte Konflikte bleiben beide Kandidaten, solange U verfügbar ist. | Vor Reveal bleibt s geheim. Danach muss ein Konflikt mit neuem Empfänger einen rechtzeitig gebundenen Record zeigen. Ohne Cutoff könnte Eve auf Nachreifung setzen. Der Mempool entscheidet keine historische Reihenfolge. |
| **Nachträgliche Autorisierung durch Eve** | Öffentliche Witness-Daten verleihen keine neue Signierfähigkeit. Ein frisch erzeugter Bitcoin-Sig reicht allein nicht für einen neuen Effekt. | Neue Records nach H erfüllen die Inklusionsbedingung nicht. Eve kann eine nachträgliche Berechtigung erzeugen, falls sie das offengelegte s kennt und einen geeigneten Ersatzpräfix einbringen kann. |
| **Replay** | D_i bindet Outpoint, Inputindex und den vollständigen definierten Effekt. Die Nachricht zum Zweitnachweis bindet außerdem G. Wiederholung desselben Effekts ist bei wieder verfügbarem U erwünscht oder zulässig. Zweige mit gleicher Domäne und gemeinsamen Prevouts können denselben Spend annehmen. | Der Record bindet denselben Kontext wie D_i. Ein kopierter Record für einen anderen UTXO erfüllt die Prüfung nicht. Bei identischer Domäne, Ausgabedaten und A-Historie kann ein anderer Zweig denselben Effekt akzeptieren. |
| **Blockchain-Reorganisationen** | U kann wieder verfügbar werden oder wegfallen. Es gibt keinen für die Autorisierung entscheidenden A-Block. Unter weiterhin aktivem Konsens erlauben bereits veröffentlichte Nachweise auch auf dem Ersatzzweig nur ihre gebundenen Effekte. | Der Node akzeptiert nur A im konkret geprüften Zweig. Ein Reorg durch H verletzt P_H. Ein gültiger späterer Ersatzzweig kann eine nach der Offenlegung erzeugte Freigabe bei einer eigentlich geschlossenen Höhe einschließen. Safety ist hier ausdrücklich präfixabhängig. |
| **Manipulation der Zahlungsdaten** | Empfänger, Betrag, Rückgeld, Inputfinanzierung, Gebühren und andere gebundene Felder ändern D_i. Ein bereitgestelltes D_i im Witness könnte diese Prüfung nicht ersetzen. | Dieselben Daten ändern D_i und damit den erwarteten Record. Ein anderer Record muss noch innerhalb des ursprünglichen Stichtags authentisch belegt werden. Witness-Identität jenseits der gebundenen Felder ist in beiden Varianten ein eigenes Kriterium. |

## Auswahl nach Phase 2

**C allein** ist die tragfähige Referenz für frei wählbare zukünftige Zahlungen. Sie braucht einen einzelnen vom UTXO vorab gebundenen privaten Berechtigungsfaktor und eine zusätzliche durchgesetzte Gültigkeitsprüfung. Sie verlangt für die Autorisierung weder eine besondere Bitcoin-Historie noch ein Zeitfenster. **C mit einem A** zeigt, wie Kettenzeit die nachträgliche Nutzung eines später veröffentlichten Urbilds verhindern kann. Dafür fallen eine feste Registrierungsschranke, eine belastbare Präfixannahme und eine Inklusionsprüfung an. Zeit belegt hier Reihenfolge. Die Rolle des Eigentümers folgt weiterhin aus dem an U gebundenen privaten Wissen.

Sundial illustriert einen verwandten Umgang mit mehreren versiegelten Epochen und einem separaten Ausweichpfad. Seine zusätzlichen Komponenten lösen andere Zeit- und Verfügbarkeitsfragen. Sie sind für das hier gewählte lokale Einzelprädikat entbehrlich. Auch weitere Referenzschlüssel oder eine zweite Hilfstransaktion sind aus dem Sicherheitsziel nicht abzuleiten. [Sundial, Entwurf](https://github.com/yacinealloul/bips/blob/sundial/bip-sundial.md), [Phase 1, HRK-OTS-W-Abgleich](../../02-Technical-Research/11-Related-Work/Prior-Research-Comparison-2026-12-11.md).
