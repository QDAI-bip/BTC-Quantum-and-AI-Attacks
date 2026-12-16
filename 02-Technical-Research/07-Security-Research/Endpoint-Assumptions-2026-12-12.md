# Sicherheit der an Endpunkte gebundenen Belege

## Modell und Sicherheitsziel

Es gilt das [enge Profil](../01-Cryptographic-Foundations/Candidate-Architectures-2026-12-12.md). Alice empfängt einen ehrlich eingerichteten U nach Aktivierung. Eve kann jederzeit jede klassische Signatur erzeugen, die für eine konkurrierende Zahlung erforderlich wäre. Sie darf bereits vor der Wahl eigene Coins, eigene Policies und Belege erzeugen, Auftragstexte erraten, offene Daten kopieren, Reihenfolge und Blockaufnahme beeinflussen und Reorgs innerhalb der expliziten Präfixannahme herbeiführen. Die Wallet kann nicht verlangen, dass ein Node eine private Chronologie fremder Nachrichten rekonstruiert.

Zu schützen ist das Ereignis, dass ein validierender Node auf einem betrachteten Zweig einen tatsächlichen Spend von u akzeptiert, dessen wirtschaftlicher Effekt nie von Alice gebilligt wurde. Die Eigenschaft schützt kein Guthaben auf einem nachfolgenden ungesicherten Ausgabeweg. Für die strengere Anforderung „nur Bob“ darf keine andere gleichfalls gültig öffnungsfähige Wahl autorisiert worden sein.

### Voraussetzungen

1. **Einrichtung und Bindung.** R wurde von Alice selbst gebildet. Alice prüft U, Betrag, Netzwerk und Programm, bevor sie U als geschützt ansieht. Eindeutige Kodierung, feste Baumform und Hashbindung verhindern eine alternative Öffnung unter anderem P, Profil, Index oder Geheimnis. Die spätere E-Berechnung bindet den tatsächlichen u und alle gebilligten wirtschaftlichen Felder. Sämtliche Spend-Pfade werden durchgesetzt.
2. **Vertraulichkeit je Index.** Bei frischen unabhängigen Sⱼ bleiben unveröffentlichte Werte trotz aller anderen Blätter, Pfade, Zahlungsdaten und alten Q verborgen. Bei Ableitung aus einer Quelle setzt dies eine geeignete PRF, eindeutige Labels und ein Backup außerhalb des kompromittierten klassischen Zustands voraus. Ein verlorener Master ist nicht durch diese Annahme gedeckt. Der Angreifer erkennt den klassischen Schlüssel schon vor dem Funding.
3. **Vorrat und spätere Zielwertbindung.** Vor dem ersten effektiven Bekanntwerden von Sⱼ kann Eve keine nutzbare unbekannte eigene Öffnung erstellen. Zu den vorher feststehenden Q darf sie auch nach Erhalt von Sⱼ keine ungebilligte passende Nachricht finden. Das umfasst einen selbst gewählten Zufallswert, andere Belegschlüssel, viele eigene Inputs, alternative Paarungen und zweite Öffnungen echter Belege. Ein Node erfährt aus Q allein nicht, wann die betreffende Partei das Geheimnis kannte.
4. **Präfix und Freigabe.** Für jedes j bezeichnet τⱼ den frühesten Zeitpunkt, an dem Eve unter diesem Index wirksam neue Q bilden kann, einschließlich früherer Lecks. Bei τⱼ ist der Präfix der von Alice geprüften aktiven Kette durch Dⱼ bereits stabil für die später betrachteten Zweige. Die Wallet prüft vor der ersten Weitergabe Tip ≥ Dⱼ+k. Der stabile Bereich enthält auch die Funding-Instanz mit ihrer Höhe. Es gibt keine Annahme über eine maximale Mempool-Verweildauer.
5. **Konsens.** Die echte Coin-Sicht, Beträge, Höhen, tatsächlichen Transaktionsfelder, Programmrollen und Aktivierungsregeln werden deterministisch im selben Zweig ausgewertet. Fehlende Daten werden niemals durch eine Behauptung des Spenders ersetzt.

## Satz über beliebig viele offengelegte Blätter

Betrachte ein akzeptiertes C. Die beiden vorhandenen Inputs bestimmen U und V. Wegen D=C.nLockTime−k, D>h_U und der Teilbarkeitsprüfung gibt es genau ein j=(D−h_U)/w im zulässigen Bereich. Der geordnete Pfad bindet Sⱼ an sein Blatt. Falls mehrere frühere Öffnungen vorliegen, muss die Rekonstruktion dennoch denselben Lock mit einem **einzigen vollständigen Blatt** an genau dieser Stelle ergeben.

**Fall 1.** War Sⱼ bis zu diesem C geheim, bedarf Eve einer vorzeitigen Kenntnis, einer alternativen Öffnung oder eines anderen Bruchs der Voraussetzungen. Eine Veröffentlichung durch Alice ist selbst eine Offenlegung zum Zeitpunkt τⱼ.

**Fall 2.** Eve kennt Sⱼ. Die neue Konsensregel fordert h_U<h(V)≤Dⱼ. Im stabilen Präfix durch Dⱼ stand jeder hierfür nutzbare Beleg vor τⱼ bereits fest. Neue Belege tragen zu große Höhen. Ein schon vorhandener Q könnte nur bei verletzter Bindung oder erfolgreicher Vorarbeit auf einen fremden Effekt öffnen. Eine geänderte Auswahl von j verlangt einen eigenen gültigen Pfad und unterliegt derselben Fallunterscheidung mit ihrem eigenen τⱼ. Damit ist der Satz unter den Voraussetzungen bewiesen.

Für N Indizes reicht eine Vereinigungsabschätzung. Sei Bind die Verletzung der Lock- oder Effektbindung und Node ein Konsensfehler. Für jedes j seien Leak ein wirksames vorzeitiges Leck oder eine vorzeitige Ableitung, Target die erfolgreiche ungebilligte Öffnung eines alten Belegs und Fork der Verlust des erforderlichen Präfixes.

    Pr[Umleitung] ≤ Pr[Bind] + Pr[Node]
                    + Σ_j (Pr[Leak_j] + Pr[Target_j] + Pr[Fork_j])

Die Ereignisse werden für ein gemeinsames Experiment und nur relevante Freigaben definiert. Diese Inklusion schlechter Ereignisse benötigt keine statistische Unabhängigkeit. Sie liefert keine numerische Garantie. Für M vorab feststehende Ziele und q frische klassische Abfragen mit ideal zufälligen, von den Zielen unabhängigen 256-Bit-Ausgaben liegt der reine Suchterm höchstens bei min(1,Mq/2²⁵⁶). Die Aussage überträgt sich nicht ungeprüft auf adaptive Vorarbeit, Quantenabfragen, korrelierte Eingaben oder viele UTXOs. Eine allgemein anerkannte konkrete Sicherheitsreduktion des vorgeschlagenen Profils fehlt. [Grover, ursprüngliches Suchmodell](https://arxiv.org/abs/quant-ph/9605043) · [frühere kryptografische Analyse](Phase4-Cryptography-2026-12-10.md).

## Was ein Reorg ändern darf

Beispiel U in 99, V in 105, D₁=109, k=6. Alice prüft frühestens auf Tip 115. C kann frühestens in Block 116 bestätigt werden. k zählt die Nachfolger **hinter D₁**. Allein eine tiefe Bestätigung von 105 schützt die Blöcke 106–109 noch nicht. Die Zahl sechs dient dem Test.

| Ereignis | Sicherheitsfolge |
| --- | --- |
| Ein Reorg ersetzt nach der Offenlegung nur Blöcke ab 110. | Keine neue S₁-Einschreibung. Die Zahlung kann nach erneuter Reife und bei verfügbaren Inputs wiederholt werden. |
| Der Block 105 bleibt, aber nach der Offenlegung wird 109 ersetzt. | Ein anderer rechtzeitiger Beleg könnte auf dem neuen Zweig hinzukommen. Auch die fortbestehende Existenz des echten A schützt dann nicht. |
| V wird vor Offenlegung auf Höhe 110 verschoben. | Der S₁-Beleg ist unbrauchbar. Keine Freigabe. Eine spätere Berechtigung erfordert ein dazu passendes A. |
| U selbst wird in anderer Höhe erneut aufgenommen. | Die relative Zuordnung kann sich verschieben. Vor Freigabe neu prüfen. Nach Freigabe gilt die alte Präfixgarantie nicht mehr. |
| Nach einem Reorg wird identischer Spend-Witness gegen anders hohe Coins geprüft. | Das Ergebnis kann sich ändern. Die Höhenregel darf keinen alten positiven WTXID-Cachetreffer ungeprüft übernehmen. |

Das Wissen über ein einmal offengelegtes Sⱼ bleibt bei einem Disconnect erhalten. Gegen beliebiges Ersetzen des früheren zulässigen Bereichs reicht in diesem Modell keine endliche Tiefe. Hat ein alternativer Zweig denselben U und einen frei beschreibbaren zulässigen Block, kann Eve dort mit bekanntem Sⱼ ihr eigenes Q einbringen und die gewöhnliche Signatur liefern. Die Präfixannahme ist ein substanzieller Teil der Sicherheit. [Nakamoto, § 11](https://bitcoin.org/bitcoin.pdf) · [Garay, Kiayias und Leonardos, Bitcoin Backbone](https://eprint.iacr.org/2014/765).

## Zahlungsänderungen, Gebühren und Verlustfälle

**Fremde frühere Einträge.** Die Regel weist keinem V ein exklusives Registrierungsrecht zu. Andere V können U weder verbrauchen noch eine Liste füllen, deren Überlauf die Prüfung sperrt. Wer einen früheren passenden V vollständig kopiert, ermöglicht höchstens dieselbe gebundene Zahlung. Eine fremde Verwendung des echten V als zweiter Input zu einem anderen U verlangt eine alternative Paaröffnung. Dagegen wird Zielwertbindung auch bei frei wählbarem fremdem R und u benötigt.

**Mehrere echte Aufträge.** Werden in einem Fenster zwei gültige Belege für unterschiedliche Ziele abgegeben, gibt ein offengelegtes Sⱼ beide frei, sofern die Effekte rekonstruierbar sind. Bei unabhängigen Blättern setzt ein anderes Fenster dessen eigene Öffnung voraus. Nach zwei echten Öffnungen kann jeder ausführbare Auftrag gewinnen. Die Regel enthält weder Widerruf noch garantierte Auswahl der letzten Absicht. Eine Wallet mit striktem Ziel darf pro freigegebenem Schlüssel nur einen Effekt hinterlegen. Ein manipuliertes oder unerwünschtes A muss vor jeder Öffnung erkannt werden. Die Wallet muss auch an andere Stellen versandte, noch kopierbare Q berücksichtigen.

**Gebühren.** A kann vor Bestätigung mit gleichem Q und gleichem V-Wert anders finanziert werden. Die feste Form von C erlaubt keine nachträgliche Änderung des Rückgelds. Ein vorher exakt festgelegter Korridor könnte ausschließlich den Betrag eines fest benannten Rückgeldoutputs variieren lassen und eine Gesamtgebühr f_min≤f≤f_max erzwingen. Eve könnte dann immer f_max wählen. Diese Erweiterung ist nicht Bestandteil des geprüften Profils. Ein selbst bezahlter Kind-Spend setzt einen geeigneten eigenen Folgeoutput voraus und verursacht weitere Kosten. Eine BIP-125-Policy erteilt keine neue Zahlungsberechtigung. [BIP 125](https://bips.dev/125/).

**Wiederherstellung.** Pro U müssen klassische Schlüsseldaten, gesicherte unabhängige Geheimquelle bzw. Blätter, Parameter, derivierter Pfad, tatsächlicher Funding-Outpoint, ursprünglicher Zahlungstext, v, V-Wert, Belegidentität und Freigabestatus verfügbar sein. Die Wallet protokolliert jeden herausgegebenen Q und schreibt vor Herausgabe von Sⱼ unwiderruflich den Freigabestatus in das eigene konsistente Backup. Bei mehreren Geräten sind koordinierte Zustände nötig. Eine alte Sicherung darf nicht als Nachweis eines bislang geheimen Blatts gelten. Ein Scan der aktiven Kette übersieht private Vorabübermittlungen und verworfene Zweige. Bei unklarer Historie ist eine sichere freie Neubestimmung nicht garantiert. Ein bekanntes vollständiges C kann bei wieder verfügbaren Coins erneut geprüft werden. Der Verlust aller Geheimdaten und ein verstrichener letzter Endpunkt ohne Beleg lassen sich im Grundprofil nicht reparieren.

**Verfügbarkeit von A.** Eine klassische Signatur allein schützt die Finanzierung von A im Szenario nicht. Ein Angreifer könnte die separaten Mittel vor der Belegerstellung ausgeben. Der betrachtete U bleibt davon unberührt. Unabhängigkeit von anderen Nutzern ist durch eigene Mittel denkbar. Eine durchgängig geschützte, aus U selbst finanzierte A-Transaktion ohne fremde Vorwegnahme ist offen. Die Vorgänger-Forschung behandelt das als eigene Anforderung I8. Belege ohne ausführbares C können als dauerhaft blockierte UTXOs verbleiben. Ein ungeschützter Rückzahlungspfad würde die Verfügbarkeit des gültigen V gefährden.

## Evidenzarten

Die Höhenarithmetik und Fallzerlegung sind mathematische Aussagen. Die Aussage gegen Umleitung ist bedingt. Der [isolierte Versuch](../06-Consensus-and-Validation/Implementation-Feasibility-2026-12-12.md) prüft einzelne Konstruktionen mit öffentlichen Testdaten. Die Höhe eines sicheren k, konkrete Krypto-Margen, Überlastungsgrenzen, interoperable Sicherung und eine vollständige Konsensprüfung sind offen.
