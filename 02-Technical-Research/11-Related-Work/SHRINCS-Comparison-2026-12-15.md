# BIP Q-Day und SHRINCS | Forschungsakte vom 15. Dezember 2026

> **Aktualisierung nach der Priorisierung des fremden Trägers.** Maßgeblich für die Kosten ist die [anschließende Untersuchung zu OP_RETURN und OpenTimestamps](../05-Timestamping/OP-RETURN-Timestamping-2026-12-15.md), insbesondere Abschnitte 3 bis 5. Der Gesamtpreis eines fremden Trägers in der früheren Vergleichsrechnung von Abschnitt 5 wird ausdrücklich nicht Q-Day zugerechnet. Die eigenständige A dient als Ausweichfall. Der Träger braucht keine Post-Quanten-Signatur. Unter „Quellenabgleich nach Erhalt des Dateipfads“ ist dokumentiert, wie der zunächst fehlende Übergabetext vollständig nachgeprüft wurde. Die ursprünglichen Befunde bleiben nachvollziehbar.

Diese Akte ergänzt das [kumulative Journal](../../03-Development-History/11-Research-Journal/Research-Journal-2026-12-14.md), insbesondere 06, 10 und 13–16. Sie enthält eine eigenständige Beschreibung des neuen Prüfprofils. Das **Grundkonzept bleibt erhalten**. Geändert werden versuchsweise die Anordnung der Hashwerte und die Erkennung konkurrierender Anmeldungen. Alle Zahlen bezeichnen neue Modellrechnungen, keine aktivierte Bitcoin-Funktion. Die letzte Rubrik dokumentiert den jeweiligen Übergabestand.

## 1. Referenz und Prüfkriterien

Ein UTXO U ist ein ungenutzter Bitcoin-Output. Sein Sperrprogramm bindet beim Empfang einen klassischen BIP-340-Schlüssel P, eine periodisch wechselnde zweite Berechtigung und eine dauerhafte zweite Signaturmöglichkeit. Pro drei Blockhöhen gibt es einen neuen Kalenderwert. Vor dessen Offenlegung wird eine Zahlungsabsicht im OP_RETURN einer anderen, ohnehin entstehenden Transaktion registriert. Fehlt ein Träger, finanziert der Nutzer eine eigenständige A mit OP_RETURN. Die Zahlung C gibt ausschließlich U aus. Eine alternative, jederzeit verwendbare Reserve ist unabhängig von dieser Anmeldung.

**Abgrenzung.** Ein Angreifer kennt den klassischen Signaturschlüssel, kann alle veröffentlichten Informationen auswerten und Transaktionen unterdrücken oder vorab einstellen. Geschützt werden die exakte Zahlung einschließlich Wechselgeld und Gebühren sowie der Zugriff auf U. Außerdem wird das eigene Risiko der Gebührenquelle von A bilanziert. Eine zweite, bewusst genehmigte Zahlung ist ein anderes Problem als eine Fälschung. Das Mehrgerätemodell behandelt auch konkurrierende ehrliche Aufträge. Der bestätigte Verlauf wird nach Vorgabe als fest vorausgesetzt. Es gibt keine Annahme über eine spätere Aufnahme von C. Unbegrenzte Zensur kann die Ausführung verhindern.

**Herkunft der Annahmen.** Der [Bericht vom 13.12.](../../03-Development-History/08-Optimization/Second-Factor-Size-2026-12-13.pdf) führte die geschlossene Anmeldefrist und die klassische Signaturrekonstruktion ein. Der [Nachtrag vom 14.12.](../../03-Development-History/07-Timestamping-Model/Independent-Registration-2026-12-14.pdf) verwendete einen 40-B-Hash, explizite BIP-340-Schlüssel, einen festen Start und einen anderen Träger. Die [Übergabe vom 15.12. im Ursprungsgespräch](https://chatgpt.com/c/6b20d40d-81fc-83ed-97e5-495caf29cb58) präzisiert drei Blöcke, mindestens ein Jahrhundert, 500 vB sowie den Vorrang für OP_RETURN. Zugänglich waren Zusammenfassung und Gesprächsgrundlage, kein separater Exporttext. Die dort genannte Überschlagsgröße eines 21-stufigen 32-Byte-Pfads von 672 B ist korrekt für die Geschwister allein. Die alte Zahl von 295 vB bezog sich auf 128-Blöcke-Perioden mit 44-B-Coinbase-Eintrag. Keine dieser Größen ist die neue vollständige Ausgangsrechnung.

**Belegstufen.** Rechenresultate folgen aus den ausgewiesenen Formaten. Modellfolgen sind logische Aussagen mit genannten Voraussetzungen. Quellenbefunde geben die aufgerufenen Entwürfe wieder. Sicherheitsansprüche für die Kombination bleiben bedingt. Eine Modellprüfung ersetzt weder Signaturprüfung noch Sicherheitsbeweis oder Konsensintegration.

## 2. Was SHRINCS tatsächlich liefert

Stand 15.12.2026. Am heutigen Tag erhielt der [PR 2407](https://github.com/bitcoin/bips/pull/2407) die Nummer **BIP 363**. Die Nummer ist keine Aktivierung. Grundlage sind [Einreichung vom 10.12., Commit 7bfbd44](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md), [Arbeitsfassung](https://github.com/SHRINCS/shrincs-bip/blob/main/SHRINCS.md) und [fixierter Vergleichsstand](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md). Für Nachprüfung sind insbesondere die Abschnitte „Performance“, „Tree Shapes“, „On Managing State“ und die Kodierung der zustandsbehafteten Signatur relevant. Die [Analyse der Autoren](https://github.com/SHRINCS/Security-Analysis/blob/main/README.md) beschreibt ihren Entwurfsstatus. Die [Diskussion zu großen Bäumen](https://github.com/SHRINCS/Security-Analysis/issues/3) ist ein Grund, quantitative Sicherheitsabschätzungen nicht pauschal auf eigene Baumformen zu übertragen.

| Baustein | SHRINCS | Schluss für Q-Day |
|---|---|---|
| FXMSS | Ein Merkle-Baum authentisiert WOTS+C-Einmalschlüssel. Die Form kann unterschiedlich lange Pfade begünstigen. | Feste, durch die Rolle bestimmte Blätter nutzen. Keine frei programmierbare Baumform im Konsens nötig. |
| BXMSS und UXMSS | Balanciert ergibt konstante Tiefe. Stark einseitig sind die ersten benutzten Blätter besonders kurz. | Beim Kalender zählt das Alter, auch wenn der Nutzer jahrzehntelang nichts signiert. Ein kurzer erster **Signatur**pfad ist kein kurzer erster **Ausgabepfad** nach langer Ruhe. |
| WOTS+C | Eine Auswahl von Nachrichtenrepräsentationen mit konstanter Ziffernsumme optimiert die Winternitz-Signatur. | Die vorhandene Einzelöffnung hat weder eine Winternitz-Prüfsumme noch einen Vektor von Signaturketten. Durch Übernahme entfällt kein einziges Merkle-Geschwister. |
| Öffentlicher Schlüssel | Gemeinsamer öffentlicher Seed, FXMSS-Wurzel und zustandslose Wurzel zu je 16 B. | Die gegenseitige Bindung zweier unabhängiger Möglichkeiten ist nützlich. 16-B-Werte sind nicht als gleichwertiger Ersatz für 40-B-Werte nachgewiesen. |
| Adressierung | Unterschiedliche Hashzwecke, Baumknoten und Positionen erhalten einen definierten Kontext. | Modus, Start, Adresse, Segment, Schritt, Richtung und Ebene eindeutig festlegen. Andere Pfade können keine Knoten umdeuten. |
| Zustandslose Reserve | 5.777 B Signatur, 48 B öffentlicher Gesamtschlüssel, vorgesehenes Budget 2⁴⁰ zustandsloser Signaturen je Schlüssel. | Das Konstruktionsprinzip passt. Der Parametersatz weicht von FIPS 205 ab. Eine alleinige Aktivierung des langen Zweigs benötigt eine explizite Verifikationsregel. |

Bei Tiefe d hat die zustandsbehaftete Signatur 531 + 16d + ceil(min(d,64)/8) B. Beispiele sind 548 B bei d=1, 660 B bei d=8, 789 B bei d=16 und 870 B bei d=21, zusätzlich 48 B öffentlicher Schlüssel. UXMSS mit der vorgeschriebenen maximalen Tiefe 255 besitzt nur 256 nutzbare Blätter. Ein balancierter Baum mit Tiefe 21 bietet 2.097.152 Blätter. Das wäre bei einem Blatt pro Höhenperiode eine **andere Signaturarchitektur**. Ein eigener Zähler, sichere Einmalverwendung und die tatsächliche Generierung der WOTS+C-Schlüssel bleiben Probleme. Schon für BXMSS-20 nennt die Spezifikation 547.649.022 SHA-256-Kompressionsaufrufe zur Schlüsselgenerierung. Diese Einheit ist nicht mit der Anzahl von SHAKE-Aufrufen des Q-Day-Kalenders gleichzusetzen.

Der SHRINCS-Entwurf nennt als eigenes Ziel Kategorie 1 mit 128 klassischen und 64 Quantenbits. Das ist keine Aussage über beliebige abgeschnittene Hashbäume. Eine 16-B-Wurzel hätte bei idealisierter Einzelzielsuche nur etwa 2⁶⁴ Quantenabfragen als generische Größenordnung. Auch 40 B beweisen kein bestimmtes Gesamtsicherheitsniveau. Zielöffnungen, beliebige Kollisionen, Ketten über viele Schritte, viele Nutzer und die Bitcoin-Basisschicht sind getrennt zu untersuchen. Für diese Arbeit bleibt die ursprüngliche Breite erhalten.

**Zwischenstand A.** Flexibilität in der Blattanordnung, deterministisch aus dem Pfad rekonstruierbare Metadaten und eine von Signierzustand unabhängige Reserve sind übertragbar. Die Größe des kurzen SHRINCS-Einmalnachweises ist kein Maß für die Größe eines Geheimnisnachweises.

## 3. Entwurf A · Was sich am Nachweis ändern lässt

### Rechnerische Grenze und Wahl des Kalenderbaums

Zeiteinheit ist eine Gruppe von drei Blockhöhen. Ein Modelljahr zu 365,25 Tagen und 600 Sekunden je Block ergibt 17.532 Perioden, ein Jahrhundert 1.753.200. Die ursprüngliche H₅-Struktur mit 65.536 Öffnungen würde hier nur 3,74 Modelljahre reichen. Ein reiner Baum einzelner Geheimnisse benötigt 21 Geschwister. Bei 40 B Breite sind das 840 B, zuzüglich des zu öffnenden Geheimnisses selbst.

Der Bericht vom 14.12. verwendet bereits Segmente aus rückwärts erzeugten Ketten. Dieser große Gewinn ist **kein neuer SHRINCS-Effekt**. Haben Segmente höchstens T Schritte, werden mindestens ceil(1.753.200/T) Segmentköpfe gebraucht. Ein binärer Baum der Maximaltiefe s hat höchstens 2^s Blätter. Mit einem zusätzlichen Reserveblatt folgt s ≥ ceil(log₂(ceil(1.753.200/T)+1)). Für T = 2.048 sind das 857 Köpfe plus Reserve, also mindestens zehn Ebenen. Die Untergrenze gilt für diese Klasse einzelner binärer Merkle-Öffnungen mit voller Geschwisterbreite. Sie ist keine allgemeine Untergrenze für kryptografische Beweise.

| T je Segment | Mindestzahl Segmentköpfe | Mindesttiefe mit Reserveblatt | Vollständige C in vB |
|---:|---:|---:|---:|
| 1 | 1.753.200 | 21 | 401 |
| 256 | 6.849 | 13 | 321 |
| 512 | 3.425 | 12 | 311 |
| 1.024 | 1.713 | 11 | 301 |
| **2.048** | **857** | **10** | **291** |
| 4.096 | 429 | 9 | 281 |
| 8.192 | 215 | 8 | 271 |

**Neue Komponentenanordnung.** Anstelle zweier getrennter Wurzeln für Kalender und Reserve belegt die Reserve genau ein Blatt eines vollständigen Baums der Tiefe 10. Die Positionen 0 bis 1.022 stehen für Segmente, die Position 1.023 für den Hash eines unabhängigen öffentlichen Reserveschlüssels. Die neue Hauptvariante verwendet 1.023 × 2.048 = 2.095.104 Zeitwerte. Die Reserve ist kein Kettenglied. Ihr öffentlicher Pfad enthält lediglich Geschwisterhashes. Dadurch entfällt im regulären Witness der bisher separate 40-B-Hash F. Die normale C wird um **40 B bzw. 10 vB** kleiner, die Reserve trägt zehn statt eines 40-B-Werts und wächst um **360 B bzw. 90 vB**. Der Nachweis einer gleichbleibenden konkreten Sicherheitsmarge über alle Nutzer ist offen. Die Anzahl der zeitlich möglichen Werte übersteigt den Zielwert trotz des reservierten Platzes.

| Vergleich bei identischer neuer Kodierung | Rohbytes C | WU | vB | Differenz |
|---|---:|---:|---:|---|
| 21 Ebenen, separater Reservehash | 1.182 | 1.641 | 411 | einfacher Merkle-Vergleich |
| 10 Ebenen mit Segmenten, separater Reservehash | 742 | 1.201 | 301 | −110 vB durch bereits bekannte Segmentierung |
| 10 Ebenen, Reserve im selben Baum | 702 | 1.161 | 291 | zusätzlich −10 vB durch neue Anordnung |
| 9 Ebenen für frühe Zeitwerte im optionalen ungleichen Baum | 662 | 1.121 | 281 | weitere −10 vB nur für diese Werte |

Bei exakt gleicher Nutzungsdauer lässt man im Vergleichsbaum mit separatem F dieselbe Zahl Zeitblätter zu und füllt den verbleibenden Platz ohne Ausgabezweig. Eine alternative Anordnung in Anlehnung an die flexible Form von FXMSS nimmt 166 Zeitblätter auf Tiefe 9 sowie 691 Zeitblätter und das Reserveblatt auf Tiefe 10. Die Kraft-Gleichung 166·2 + 691 + 1 = 1.024 beweist die Platzbilanz. Man kann links zuerst die 166 frühen Blätter unterbringen. Sie decken 339.968 Perioden, also rund 19,39 Modelljahre ab Start. Die Gesamtzeit sinkt auf 100,11 Jahre. Damit bleibt kaum Vorlauf für eine alte Empfangsadresse. Bei zeitlich gleichmäßiger Nutzung spart dies im Mittel nur rund 1,94 vB. Ein weiteres Profil ließe das Präfix 111 für die Reserve und die übrigen sieben Achtergruppen des Adressraums für 896 Zeitblätter auf Tiefe 10. Das spart 70 vB in der Reserve gegenüber der vollen Tiefe 10, bei nur 104,67 Jahren. Keine der ungleichen Formen verbessert die reguläre maximale Tiefe. Deshalb wird der vollständige Baum bevorzugt. Eine Verdoppelung der Kettenarbeit allein für weitere zehn vB wird zurückgestellt.

### Spezifikation des Rechenmodells

Notation H, H32 bzw. J bezeichnet SHAKE256 mit 40, 32 bzw. 64 Byte Ausgabe. ASCII-Präfix QD3, ein Byte Ausgabelänge, ein Byte Taglänge, ASCII-Tag, danach je Argument minimales Bitcoin CompactSize seiner Länge und dessen Bytes. u8, u16, u32 und u64 sind vorzeichenlose Little-Endian-Zahlen. G ist der Genesis-Blockhash in Drahtreihenfolge. 01 ist ein Modellprofil, keine Bitcoin-Versionszuteilung. P hat 32 B, z ist ein geheimer 40-B-Kalendersamen, Q der öffentliche 64-B-SLH-Reserveschlüssel. Der geheime Schlüssel zu Q ist getrennt von P und z zu erzeugen. Das U-Programm hat genau 40 B.

~~~text
D           = H("ctx", G, 01, u32(e₀), P)
x[j,2048]   = H("tail", D, z, u16(j))
x[j,t−1]    = H("step", D, u16(j), u16(t), x[j,t])
Leaf[j]     = H("segment", D, u16(j), x[j,0])       j = 0 … 1022
Leaf[1023]  = H("reserve", D, Q)
Node[k,i]   = H("node", D, u8(k), u16(i), left, right)
U.program   = H("root", D, Node[9,0])
~~~

k = 0 bezeichnet die Ebene unmittelbar über den Blättern. i zählt die Eltern von links, beginnend bei 0. Die Seite des eigenen Knotens folgt vom niederwertigsten zum höchstwertigen Bit des Blattindex. Ein fester Modus erzwingt alle Längen und die Reserveposition. Zukünftige abweichende Schemata benötigen getrennte Kontexte. Für die Referenz erzeugt die Wallet 2.095.104 Kettenschritte, 1.023 Endwerte, 1.023 Segmentblätter, eine Reservebindung, 1.023 Innenknoten sowie D und die Programmfestlegung, zusammen 2.098.176 Hashaufrufe je Adresse. Der entschlüsselte Vollbaum der öffentlichen Hashwerte benötigt 2.047 × 40 = 81.880 B im Wallet-Cache. Ein Zwischenstapel oder bedarfsweise Neuberechnung ist möglich. Der Cache ist kein Sicherheitszähler.

### Geprüfter Zeitbezug

Für den Block einer potenziellen C mit Höhe h gilt e = floor(h/3)−1. Die Anmeldung steht in einem der Blöcke 3e, 3e+1 oder 3e+2. C ist nur auf den Höhen 3e+3 bis 3e+5 gültig. U muss bereits vor 3e bestätigt sein. Es gilt e ≥ 1 und 0 ≤ a = e−e₀ < 2.095.104. j = floor(a/2.048), r = a mod 2.048. Geöffnet wird x = x[j,r+1]. Der Node führt genau r+1 Schritte abwärts aus und prüft das Blatt an Position j. Der Start e₀ wird beim Empfang gebunden und **nicht** aus der konkreten Empfangshöhe nachträglich bestimmt.

Das Geheimnis darf frühestens nach vollständiger Prüfung des letzten Anmeldeblocks 3e+2 herausgegeben werden. Nach einem Eintrag im ersten, zweiten oder dritten Block sind es drei, zwei oder eine Blockhöhe bis zur ersten möglichen C. Eine frühere Kenntnis des eigenen Eintrags reicht nicht. Eine Mindestwartezeit ohne festen Schluss verhindert bei Zensur keine später konkurrierende Anmeldung. Ist C dauerhaft unbestätigt, läuft die Öffnung nach drei zulässigen Blockhöhen aus. Nur frühere, schon abgeschlossene Werte sind aus x ableitbar. Der neue Zeitraum erfordert ein verborgenes nächstes Urbild oder ein neues Segment.

**Arbeitsstand B.** Der Vollbaum ist berechnet, sämtliche 1.024 Pfade und die Indexgrenzen für 2.095.104 Slots wurden mit synthetischen Testdaten geprüft. Die noch zu behandelnde Sicherheitsfrage betrifft die Granularität der Gerätekoordination. Zwei UTXOs derselben Adresse teilen in einer Periode dasselbe x.

## 4. Entwurf B · Bitcoin als gemeinsamer Kalender für mehrere Geräte

### Was die Kette übernehmen kann

Bitcoin legt fest, *welches* Zeitglied gültig ist und welche Anmeldungen für dieses Zeitglied vor der Öffnung eingeschlossen wurden. Ein Gerät kann die Position anhand der validierten Höhe rekonstruieren. Dafür ist kein fortgeschriebener Zähler erforderlich. Der Abschluss der drei Anmeldeblöcke verhindert neue passende Einträge nach Freigabe. Die Blockchain belegt keine erste Kenntnis und kann keine privat am Gerät genehmigte, zurückgehaltene Nachricht erkennen.

**Gegenbeispiel zur einfachen Ableitung.** Zwei Geräte aus demselben Backup verwenden dieselbe Periode. Gerät 1 meldet M₁ an, Gerät 2 M₂. Beide Anmeldungen werden bestätigt. Ein einfacher 40-B-Hash erlaubt einem Gerät nicht, eine fremde Absicht ohne Kenntnis ihres Inhalts wiederzuerkennen. Öffnet eines x, sind beide vorher registrierten Absichten technisch nutzbar, soweit die Inhalte verfügbar sind. Der Verlust der klassischen Signatur schließt diese Lücke nicht. Der Kalender vermeidet falsche Indizes, aber noch keine Konflikte.

**Zweites Gegenbeispiel.** Sind zwei UTXOs auf dasselbe Programm eingegangen, teilen sie den Kalender und x. Eine Freigabe bei U₁ kann alle für U₂ schon registrierten Absichten derselben Periode ebenfalls öffnen. Daher muss die Gruppe, in der ein Konflikt erkannt wird, die Gesamtheit der Verwendungen **dieses Geheimnisses** umfassen. Für die beschriebene Ableitung bedeutet das dieselbe Adresse in derselben Periode. Ein auf einen Outpoint beschränkter Scan genügt dafür nicht.

### Vorschlag zur Konflikterkennung

Erster Prototyp mit einem nativen Input und kanonischen Transaktionen. T enthält alle Basisbytes von C einschließlich Version, leerer scriptSig, Outpoint, Sequenz, aller Ausgaben in Reihenfolge, Beträge, Sperrskripte und Locktime. V enthält den Betrag von U und das CompactSize-kodierte Sperrskript. Der Zahlungsdigest erlaubt keine nachträgliche Änderung der Gebühren. B ist der Vorfahrenhash von Höhe 3e−1, sodass die normale Anmeldung erst nach Bekanntwerden des betreffenden Blockhashs vollständig gebildet werden kann. Blockersteller können Kandidaten früher kennen. Dies ist eine Frischeannahme, kein Zeitstempel über private Vorgänge. Der Eingangsindex ist im Eininputprofil 0. Der Belegort ist kein Zahlungsinhalt und liegt außerhalb von T.

~~~text
M = J("intent", G, 01, u64(e), B, T, V, u32(0))
a = H("auth", D, u64(e), Outpoint(U), x, M)
t = H32("scan", D, u64(e), x, a)
OP_RETURN-Payload = Kennung[4] || a[40] || t[32]
C-Witnessinhalt = 01 || P || σ || u32(e₀) || x || Pfad[400] || u16(Ort)
~~~

σ ist eine 64-B-BIP-340-Signatur über einen gesonderten 32-B-Digest des vollständigen M, z.B. H32("classic", M). Die Bindung an U ist sowohl in T und V als auch im Datensatz a ausdrücklich enthalten. Bei t wird der Outpoint bewusst nicht nochmals als separates Argument gefordert. Ein Gerät kann deshalb alle zum selben D, e und x passenden Datensätze anhand der jeweils vorhandenen a erkennen. Das Verfahren ist eine eigene Konstruktion, kein Bestandteil von BIP 363.

**Warum ein zweiter Wert?** a in voller Breite ist die Zahlungsbindung. Der Prüfwert t ermöglicht den Geräten, die zur Adresse gehörenden a herauszufiltern, ohne die fremden Transaktionen zu kennen. Der Prüfwert bindet a und verhindert, dass das Kopieren eines erkannten Markers auf eine andere Absicht automatisch einen gültigen Konflikt erzeugt. Eine unberechtigte Übereinstimmung von t allein genügt niemals für die Ausgabe. Sie kann die Wallet zur Ablehnung der Periode bewegen. Die 32-B-Ausgabe ist eine konservative Parameterentscheidung für diesen Hilfswert, keine bewiesene Mindestbreite. Sie muss als zusätzliche Veröffentlichung über x in die Analyse einfließen. Insbesondere wäre die Annahme falsch, eine PRF allein beweise die Sicherheit des gesamten Commitments nach späterer Preisgabe ihres Schlüssels.

**Ablauf auf jedem ehrlichen Gerät.**

1. T, V und den Zielbetrag selbst prüfen. Nur (a,t) an einen Träger weitergeben. Der zweite Faktor behält x bis zum Schluss. Auch ein PSBT, ein Protokollmitschnitt oder ein ungesichertes Zwischenergebnis darf es vorher nicht nach außen tragen.
2. Die drei vollständigen Anmeldeblöcke einschließlich letzter gültiger Höhe selbst validieren. Die Wallet erfasst alle exakt kodierten Einträge. Ein einzelner Merkle-Inklusionsbeweis oder eine vom Dienst gefilterte Trefferliste belegt nicht die Vollständigkeit. Bei unvollständiger Sicht keine Öffnung.
3. Für jedes sichtbare Paar (aᵢ,tᵢ) den Scanwert mit eigenem D, e und x prüfen. Nur passende aᵢ in eine **Menge** eintragen. Kopien desselben Datensatzes zählen einmal. Die Wallet rekonstruiert aus ihrer konkret bestätigten Zahlungsanweisung den lokalen Sollwert a*.
4. Öffnen nur dann, wenn die Menge exakt {a*} ist. Bei leerer Menge, unbekannter Zahlungsanweisung, zwei verschiedenen passenden a oder falschem Zeitfenster die Periode überspringen. Ein wiederhergestelltes Gerät verwendet keine unbekannte alte Anweisung. Es kann einen neuen Auftrag für eine künftige Periode anlegen. Eine bereits freigegebene alte Zahlung bleibt bis Ablauf wirksam.
5. Bei identischen Anmeldungen den ersten passenden Ort wählen. Der Full Node validiert den am Ort angegebenen Datensatz **einschließlich t**. Andere Einträge dürfen nicht mit einem abweichenden Format ohne t zum gleichen Pfad gehören. Andernfalls wäre eine unerkannte, aber trotzdem wirksame Anmeldung denkbar. Der Node braucht bei dieser Variante nur das referenzierte Paar zu verifizieren. Die Mehrgeräteentscheidung ist eine Wallet-Regel.

**Bedingte Aussage.** Für dasselbe Programm und dieselbe Periode erhalten alle korrekt synchronisierten Geräte dieselbe Menge. Bei zwei verschiedenen autorisierbaren Datensätzen enthält die Menge beide, denn die Konsensprüfung verlangt für beide das gleiche Erkennungsverfahren. Kein regelkonformes Gerät öffnet. Bei genau einem Datensatz können zwei regelkonforme Geräte höchstens dieselbe Absicht freigeben, außer bei einem Bruch der Bindung. Ab dem Schluss hat niemand mehr die Möglichkeit, einen Datensatz für diese Periode hinzuzufügen. Selbst die spätere Ableitung eines älteren Werts aus dem Folgewert ist unschädlich, weil bei dieser späteren Freigabe das alte C-Fenster bereits geschlossen ist.

**Grenzen.** Das Verfahren verhindert keine zweite physische Kopie von x und keine doppelte lokale Berechnung. Es koordiniert, *wofür* x nutzbar wird. Zwei Geräte können denselben gültigen Witness-Inhalt erneut senden. Ein absichtlich abweichendes Gerät mit dem vollständigen zweiten Faktor, ein Datenleck vor Anmeldeschluss oder eine fälschlich als vollständig akzeptierte Ansicht verletzt die Voraussetzungen. Die Wallet-Regel lässt absichtlich höchstens eine unterschiedliche normale Zahlung je Adresse und Periode zu. Bei mehreren UTXOs derselben Adresse kostet dies Parallelität. Die unabhängige Reserve kann eine andere berechtigte Ausgabe signieren. Sie kann von einem vollständigen Schlüsselinhaber nicht zugleich jederzeit verwendet werden und generell durch das normale Anmeldesystem gesperrt sein. Eine strikte Gerätepolitik muss diesen Sonderfall sichtbar behandeln.

**Alternative mit strenger Konsensprüfung.** Ein Node könnte bei C für jedes U alle Einträge prüfen und bei mehreren passenden a ablehnen. Beim vorgeschlagenen 88-B-Output ergeben sich bis zu 34.089 zusätzliche Scanprüfungen je C. Schon 3.445 Zwei-Output-C entsprächen einer groben oberen Schranke von über 117 Millionen Prüfungen. Durch bloßen Indexvergleich ist das wegen des geheimen x nicht vorab gruppierbar. Der zusätzliche Aufwand und die größere Angriffsfläche sprechen gegen diese Verschärfung im Hauptmodell.

**Verworfene Varianten.** Ein nur öffentlicher Adressmarker ohne Bindung an a ist kopierbar. Ein strikt erster, ungeprüfter Fremdeintrag kann U blockieren. Eine nicht sichtbare Aggregationswurzel kann weitere gültige Absichten verbergen. Ein zusätzlicher privater Öffnungswert pro Zahlung könnte die Wirkung des Abflusses von x auf andere Anmeldungen einschränken, erfordert jedoch zusätzliche Witnessbytes und löst keine gleichzeitige selbstständige Freigabe durch zwei Geräte. Die vorgeschlagene sichtbare, gebundene Kennung passt besser zur bestehenden OP_RETURN-Regel.

### Was im Kalenderzustand verbleibt

| Zustand | Nach Wiederherstellung | Dauerhafte Bedeutung |
|---|---|---|
| e und Position | Aus Höhe, festem e₀ und U ableitbar | Kein schreibender Signaturzähler |
| x und Baum | Aus z und Adresskontext rekonstruierbar | z und Ableitungsprofil schützen |
| Schon registrierte Absichten | Abgeschlossene drei Blöcke prüfen | Unbestätigte Daten nicht als Negativbeweis verwenden |
| Exakter Zahlungsentwurf | Nur aus einem gespeicherten oder neu vorgelegten Auftrag | Kein automatisches Rekonstruieren des Empfängers aus a |
| Berechtigung und Benutzerentscheidung | Unabhängig auf jedem Gerät prüfen | Absicht des Besitzers ist keine Ketteninformation |
| Adressen und verwendete Indizes | Deterministisches Schema oder statisches Verzeichnis | Suche nach beliebig großen Lücken bleibt ohne Suchregel offen |

**Arbeitsstand C.** Die Prüfroutine enthält Fälle für zwei unterschiedliche Freigaben, identische Kopien, fremde Programme, ungültige Marker, unvollständige Sicht und zwei Outpoints desselben Programms. Die endgültige Gruppierung gilt pro gemeinsamem x. Ein früher Versuch der Zuordnung nur nach U wurde aufgrund des zweiten Gegenbeispiels verworfen.

### Quellenabgleich nach Erhalt des Dateipfads

Die [Originalübergabe vom 15.12.](../../03-Development-History/07-Timestamping-Model/Timestamping-Research-Notes-2026-12-15.md) wurde inzwischen vollständig eingesehen. Der eingangs dokumentierte fehlende Export betraf nur die erste Arbeitsphase. Die Originaldatei ist unverändert. SHA-256 `b6c2aaac11782df2ccf4bec86cecf8150bf633903eb96e7545539ada2ea23883`. Maßgeblich sind ihre Abschnitte 3 bis 6 als Projektstand. Die ursprüngliche Näherung 1.752.000 Slots verwendet genau 365 Tage je Jahr. Hier wird mit 365,25 und damit 1.753.200 gerechnet. Beide führen zu Tiefe 21. Das Optimierungsziel von 300 vB ist für den ganzen Vorgang gesondert vom Limit 500 vB zu beurteilen. Die Originaldatei unterscheidet ausdrücklich die quantenresistente Finanzierung von A von einer klassischen Gebührenquelle. Der folgende Kostenabschnitt trennt diese Fälle.

## 5. Vollständige Kosten und Finanzierung

### Regeln des Vergleichs

P2TR als Basisreferenz umfasst einen Input und zwei 34-B-Sperrskripte. In Q-Day hat C einen Input und zwei 42-B-Sperrskripte, bestehend aus Versionsopcode, direktem Push und 40 Programmbytes. Die Zahlung und das gesamte Wechselgeld werden gezählt. Der Witness enthält ein einziges gepacktes Element. Die Werte der normalen C einschließlich Marker und Flag sind

~~~text
Basisgröße = 4 + 1 + 41 + 1 + 2·51 + 4                = 153 B
Inhalt     = 1 + 32 + 64 + 4 + 40 + 10·40 + 2         = 543 B
Zusatz     = 2 + 1 + 3 + 543                         = 549 B
Gewicht    = 4·153 + 549                             = 1.161 WU
C          = 153 + 549 = 702 B, ceil(1.161/4)        = 291 vB
~~~

Die Größenregeln stammen aus [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki), [BIP 144](https://github.com/bitcoin/bips/blob/master/bip-0144.mediawiki), [BIP 340](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki) und der [Transaktionsreferenz](https://developer.bitcoin.org/reference/transactions.html). Die 16-B-Differenz der beiden Ausgabeskripte gegenüber der Taproot-Referenz ist bereits in C enthalten. Der frühere Empfangsoutput U zählt zusätzlich 51 B im Lebenszyklus, 8 B mehr als P2TR. Das UTXO-Set benötigt keine 2 Millionen Geheimwerte.

**Konkreter Anker.** Ein Nicht-Coinbase-Output mit Betrag null und genau 76 Nutzbytes aus Kennung, a und t. Skriptbytes beginnen mit 6a 4c 4c, anschließend die 76 B. Das erste 4c ist OP_PUSHDATA1, das zweite die Länge 76. Mit 8 B Betrag und einem Byte Skriptlänge ergeben sich **88 B = 88 vB**, solange die Zahl der Outputs keinen CompactSize-Sprung verursacht. Bei Änderung von 252 auf 253 Outputs kommen zwei Basisbytes hinzu. 75 B würden noch per direktem Push kodiert. Vgl. [Bitcoin Core, script.h](https://github.com/bitcoin/bitcoin/blob/master/src/script/script.h) und [Release Notes 30.0](https://bitcoincore.org/en/releases/30.0/). Ein 79-B-Skript liegt auch unter der früher gebräuchlichen 83-B-Datenträgergrenze. Lokale Relayregeln, Mining und Kooperation sind nicht garantiert.

| Szenario für genau eine bestätigte Registrierung und eine C | Anker bzw. Träger | Gesamt-vB | Bedeutung |
|---|---:|---:|---|
| Nur die durch den Eintrag verursachte Vergrößerung | 88 | **379** | Marginale Vollkosten der angeforderten Autorisierungsdaten plus C |
| Ganzer ohnehin bezahlter P2TR-Träger, 1 Input und 2 P2TR-Ausgaben plus Eintrag | 242 | **533** | Einschließlich der wirtschaftlich anderen Zahlung. Davon 154 vB ohnehin angefallen |
| Separate A, 1 P2TR-Input, 1 P2TR-Wechselgeldausgabe | 199 | **490** | Gebühreninput und ungeschütztes Rückgeld gefährdet |
| Separate A, 1 P2TR-Input, 1 geschütztes 42-B-Wechselgeldskript | 207 | **498** | Gebühreninput gefährdet, bestätigtes Wechselgeld separat geschützt |
| A über hypothetisches Direktprofil mit klassischer Signatur und SHRINCS-Minimum | 365 | **656** | Neue Kryptografie, kleinster Zustandspfad, 42-B-Wechselgeld |
| A über Direktprofil mit SQIsign V | 360 | **651** | Neue Isogenieannahme, 42-B-Wechselgeld |
| A über den unten beschriebenen SLH-Reserveweg eines anderen geschützten UTXO | 7.781 | **8.072** | Kein zusätzlicher Algorithmus, aber weit über dem regulären Ziel |

Die 498 setzen 190 B Basis von A (51 B Transaktionsrahmen mit Input, 88 B Datenträger, 51 B Rückgeld) und 68 Witnessbytes voraus. A misst 258 B bzw. 828 WU, A und C zusammen 960 B bzw. 1.989 WU. Die Summe der beiden einzeln gerundeten Größen und die Rundung des Gesamtgewichts ergeben hier jeweils 498 vB. Die 379-vB-Rechnung entspricht 790 B und 1.513 WU marginal. Wird U bei seinem ursprünglichen Eingang mit mehr als dem bisherigen Skript bezahlt, kommen 8 B im Lebenszyklus hinzu. Die frühere 417-vB-Rechnung des 14.12. setzte 251 vB C und 166 vB A voraus. Für die heute gerechneten 498 ergeben sich +40 vB für die geänderte C, +33 vB für das erweiterte OP_RETURN und +8 vB für das geänderte Wechselgeld. Die 294-vB-Hochrechnung in der Übergabe kombinierte eine 251-vB-C mit einem **32-B**-Eintrag ohne Kennung. Mit 40 B plus Kennung wären es schon im damals geltenden C-Format 306 vB.

**Warum 498 keine vollständige Sicherheitszusage ist.** Nach Ausfall der klassischen Signatur kann ein fremder Akteur einen klassischen Gebühreninput anderweitig ausgeben oder das Rückgeld einer noch unbestätigten A umleiten. Ein geschütztes Rückgeldziel allein hilft erst nach korrekter Aufnahme. Die Prüfung von U bleibt an den historischen Sollwert gebunden. Ohne passende Bestätigung öffnet die Wallet nicht. Das schützt U, heilt aber den möglichen Verlust des Gebühreninputs nicht. Eine fremde A braucht keinen vom Inhaber von U offengelegten Schlüssel. Sie kann die Ausgabe verzögern. Für durchgängige Vermögenssicherheit ist auch das Risiko der eigenen Gebührenquelle einzubeziehen.

### Harte Budgetgrenze für die gewählte Kodierung

Bei C = 291 vB verbleiben genau 209 vB für A. Mit 190 Basisbytes sind das höchstens 76 weitere Witnessbytes. Bei einem Element bleiben **72 B Nutzinhalt**, nach 64 B klassischer Signatur nur acht weitere Bytes. Das ist zu wenig für jeden betrachteten zusätzlichen direkten PQ-Nachweis. Ohne Wechselgeld, bei exaktem Gebühreninput, verbleiben 139 Basisbytes und 280 Witnessbytes, also höchstens 274 B gepackter Inhalt. Das kleinste betrachtete SHRINCS-Paar allein beansprucht 596 B. Diese Rechnung ist eine Folgerung für die gewählten Formate und kein allgemeiner Unmöglichkeitsbeweis für andere kryptografische Verfahren.

| Länge des zusätzlichen Scanwerts | OP_RETURN inkl. Output | C plus marginal | C plus A mit 34-B-Rückgeld | C plus A mit 42-B-Rückgeld |
|---:|---:|---:|---:|---:|
| 0 B | 55 | 346 | 457 | 465 |
| 16 B | 71 | 362 | 473 | 481 |
| 31 B | 86 | 377 | 488 | 496 |
| **32 B** | **88** | **379** | **490** | **498** |
| 40 B | 96 | 387 | 498 | 506 |

Die Zeilen stellen alternative feste Programmprofile dar. Ein Nutzer darf t im Hauptprofil nicht weglassen oder kürzen. Beim Nullprofil fehlen die Konflikterkennung und die für sie notwendige Walletannahme. 31 B sparen durch die Pushgrenze zwei vB. Das 32-B-Profil verwendet eine geläufige Hashbreite, ohne den eigentlichen 40-B-Wert a zu kürzen. 16 B sind eine Option für weitere Analyse von Störung und Zusatzinformationen. Kein Claim über unveränderte Mehrziel- oder Quantensicherheit stützt sich allein auf die Tabellenwerte.

### Was bei PQ-geschützter Finanzierung unter 500 gelangen kann

**Bündelung bei unverändert einzeln sichtbaren Anmeldungen.** Eine eigenständige A kann für mehrere verschiedene Programme je einen OP_RETURN-Output enthalten. Sie braucht keine Merkle-Übertragung und verbirgt keine Konflikte. Ein Reserveinput und ein 42-B-Wechselgeldoutput kosten im Beispiel vor den Anmeldungen 7.693 vB. Jeder zusätzliche Output erhöht A um 88 vB. Somit beträgt die durchschnittliche Größe pro erfolgreicher Zahlung bei n vollständig genutzten Plätzen 379 + 7.693/n vB. Für n = 64 sind das **499,203125 vB im Mittel**. Die volle A hat 36.097 B, 53.299 WU und 13.325 vB. Für n = 63 reicht es nicht. Ein hypothetischer Direktinput mit kleinstem SHRINCS-Nachweis hat 277 vB fixe Kosten und erreicht bei drei Anmeldungen 471,33 vB je Zahlung. Beide Rechnungen gelten für erfolgreiche Einlösung aller betreffenden Anmeldungen und unveränderte Zählerbreiten. Eine einzelne isolierte Zahlung darf nicht mit dieser Umlage angesetzt werden. Außerdem ist die zeitgerechte gemeinsame Aufnahme in drei Blöcken eine betriebliche Zusatzbedingung. Bereits bestätigte Anker bleiben bezahlt, auch wenn keine C folgt.

**Quantitatives Gegenbeispiel zur pauschalen Unmöglichkeit.** Ein anderes Profil mit 127 Segmenten zu 16.384 Schritten und einem Reserveblatt hätte nur sieben Ebenen und C = 261 vB. Eine passgenau finanzierte A ohne Rückgeld mit unabhängigem klassischem und [SQIsign-I-Nachweis](https://sqisign.org/) im Direktprofil des 14.12. läge bei 236 vB. Rechnerisch 497 vB. Für diese Kombination braucht man bis zu achtfach mehr Kettenarbeit, eine zusätzliche komplexe Prüfung und ein anders bewertetes kryptografisches Sicherheitsziel. [NIST IR 8610](https://csrc.nist.gov/pubs/ir/8610/final) führt SQIsign als Kandidaten. Der genaue Gebühreninput müsste vorher verfügbar sein. Keine gleichwertige Sicherheit und Gesamtkomplexität nachgewiesen. Deshalb wird diese Variante ausdrücklich nicht als Lösung des bevorzugten Modells gewertet.

**Bewertung der Vorgabe.** Die reguläre 500-vB-Grenze ist mit Einzelträger als Mehrbedarf und mit einfacher klassisch finanzierter eigener A rechnerisch erreichbar. Sie ist für eine einzige autonome und durchgängig PQ-geschützte A mit Rückgeld in diesem Profil nicht erreicht. Bei gleichen Sicherheitsprioritäten ist die geringste praktische Lockerung ein ohnehin verfügbarer geeigneter Träger, eine Umlage über mehrere echte Zahlungen oder ein größeres Budget für die unabhängige A. Der Reservepfad von U darf im Notfall ohne A ausgeben, aber seine Kosten sind keine reguläre Zielerfüllung. 300 vB sind nur für C allein erreicht. Bei n selbst bezahlten Einzelankern mit 42-B-Rückgeld, von denen nur einer zu einer bestätigten C führt, sind es 291 + 207n vB. Zwei Versuche ergeben bereits 705 vB.

## 6. Entwurf C · Jederzeitige Reserve und statische Wiederherstellung

### Fester zweiter Ausgabepfad

Für die sicherheitsorientierte Variante wird **SLH-DSA-SHAKE-256s** neben derselben klassischen BIP-340-Prüfung gewählt. Basis sind [NIST FIPS 205, Algorithmen 18, 21, 22 und 24 sowie Tabelle 2](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.205.pdf). Das ist eine eigene Protokollentscheidung für Q-Day. SHRINCS liefert die Idee eines dauerhaft verfügbaren zustandslosen Signaturwegs, dessen eigener Parametersatz hier wegen des abweichenden Sicherheitsziels nicht ungeprüft übernommen wird.

Nur das reservierte Blatt 1.023 erlaubt diese Ausgabe. Der programmgebundene Algorithmus ist fest. Der Reserve-Witness enthält kein x und benötigt weder eine vorangegangene A noch einen verfügbaren Sponsor. Er ist auch während des normalen Kalenders gültig. Ein ausschließlich klassischer Schlüssel kann keinen der beiden Zweige öffnen. Es gibt keinen freien Taproot-Key-Path. Ein zusätzlicher früherer Zeitbeleg wäre für die Reserve möglich, aber eine zusätzliche Zensurmöglichkeit sowie ein Hindernis für den beabsichtigten unmittelbaren Zugriff. Die Entscheidung für den Direktweg gilt nur im Ausnahmezweig. Wer einen früheren Zeitbeleg für ausnahmslos alle Ausgaben verlangt, müsste den zeitgebundenen Ersatz aus Abschnitt 12 des Journals in ein anderes fest gebundenes Profil übernehmen.

Die Reserve benutzt kein periodisches Geheimnis. Gegen unbeschränkt lange aufgehobene, früher echte Reservefreigaben wird im Prototyp ein öffentlicher Blockbezug mit längerer Gültigkeitsdauer gewählt. Für r = floor(h/144) ≥ 1 sei Bᵣ der lokal bekannte Blockhash auf Höhe 144r−1. Die 144 sind ein eigener Entwurfsparameter, keine Sicherheitsgrenze. In der nächsten Gruppe kann der Nutzer erneut signieren. Die grundsätzliche Berechtigung erlischt nicht. Auch ein vorab ausgefüllter Auftrag wird damit nicht zu einer unbegrenzt gültigen Reserveausgabe. Der Digest ist vollständig von der regulären Verwendung getrennt.

~~~text
Mᵣ = J("escape", G, 02, u64(r), Bᵣ, T, V, u32(0))
z₁ = H32("classic", Mᵣ)
z₂ = J("second", Mᵣ)
Witness = [ 02 || P || σ || u32(e₀) || Q || τ || 10 Geschwister ]
~~~

Der Node prüft die feste Länge, rekonstruiert D und U über H("reserve",D,Q) an Index 1.023 und fordert sowohl die Schnorr-Signatur über z₁ als auch die reine SLH-Signatur über z₂ mit leerem Kontext. Der programmidentifizierende Code in D bleibt 01, unabhängig vom ausgewählten Ausgabepfad. Das vordere Byte im Witness ist ein separater Zweigselektor. Ein neu entwickeltes Profil mit anderen Algorithmen benötigt eine andere Domäne im Programm.

| Reservemodell | Zweiter öffentlicher Schlüssel | Zweite Signatur | Andere Authentisierungsdaten zum Kalender | Rohbytes C | WU | vB |
|---|---:|---:|---:|---:|---:|---:|
| Vorherige getrennte SLH-Reserve | 64 | 29.792 | 40 | 30.156 | 30.615 | 7.654 |
| Integrierte SLH-Reserve, Tiefe 10 | 64 | 29.792 | 400 | 30.516 | 30.975 | **7.744** |
| Option mit Reservetiefe 3 | 64 | 29.792 | 120 | 30.236 | 30.695 | 7.674 |
| Nur langer SHRINCS-Pfad, eigene Variante | 48 | 5.777 | 400 | 6.485 | 6.944 | 1.736 |

Die letzte Zeile ist eine Größenrechnung. Die echten SLH-Tests benutzen den zweiten Tabellenfall. Bei SHRINCS dürften ausschließlich die stateless markierten Signaturen verifiziert werden, falls kein Einmalzustand zugelassen wird. Ein generischer SHRINCS-Verifizierer, der beide Komponenten akzeptiert, würde eine zusätzliche Ausgabemöglichkeit eröffnen. Die zulässigen Signaturanfragen pro Schlüssel zählen über alle Geräte und auch außerhalb der Blockchain. Die Einsparung von 6.008 vB im seltenen Fall rechtfertigt für sich allein keinen Wechsel zu anderen Sicherheitsannahmen. Das Sicherheitsniveau jedes erlaubten Zweigs ist relevant, weil ein erfolgreicher Angreifer einen beliebigen gültigen Zweig wählen kann.

### Backup und Erreichbarkeit

**Variante 1, feste Unterlagen für Erben.** Bei Adresserstellung sichern: Netzwerk und exaktes Format, Herleitung von P einschließlich Zugriff auf den klassischen privaten Schlüssel, unabhängige Reservequelle mit Algorithmus und Adresse bzw. Index, e₀, die zehn öffentlichen Geschwister des Reserveblatts und die Zuordnung zum Programm. Die **404 B** sind ausschließlich 4 B e₀ und 400 B Merkle-Pfad je Programm. Sie sind weder ein vollständiges Backup noch Geheimschlüssel. Aus diesen öffentlichen Daten und den beiden Schlüsselquellen lässt sich der Reserveweg ohne z, ohne zukünftige Zeitwerte und ohne fortgeschriebenen Zähler bedienen. Die Geschwister sind verifizierbar. Fehlende oder beschädigte Geschwister können aus dem vollständigen Kalender-Backup rekonstruiert werden. Wer nur den reservierten Signierschlüssel ohne Pfad und ohne Möglichkeit zum Wiederaufbau findet, besitzt kein vollständiges Wiederherstellungsverfahren.

**Variante 2, deterministische Wiederherstellung.** Eine statische vollständige Wallet-Quelle kann über getrennte, versionierte Ableitungen pro Netzwerk, Adressindex und Start sowohl z als auch das SLH-Schlüsselmaterial reproduzieren. Für den gewählten Parametersatz benötigt die interne FIPS-Schlüsselerzeugung drei Eingabefelder zu je 32 B, insgesamt 96 B. Eine konkrete Ableitung aus einer Wallet-Entropiequelle muss eigenständig spezifiziert und geprüft werden. Der Test verwendet öffentliche Testbytes, keine standardisierte Wallet-KDF. Eine vollständige Quelle kann die 400 öffentlichen Pfadbytes einmalig neu erzeugen. Das setzt die Rekonstruktion des Kalenders bei der Wiederherstellung voraus, aber weder einen aktuellen noch einen unverbrauchten Geheimwert zur Ausgabe. Soll sogar bei Verlust von z ausgegeben werden können, sind die öffentlichen Wiederherstellungsdaten aus Variante 1 erforderlich.

**Unabhängigkeit der Faktoren.** Ein einzelner kompromittierter klassischer Privatschlüssel darf den zweiten Seed nicht verraten. Zwei physisch getrennte Geräte und getrennte, statische Sicherungen erhalten den stärkeren Zwei-Faktor-Anspruch. Werden beide aus demselben Masterseed abgeleitet, ist die Kompromittierung eines skalaren Schlüssels vom Verlust des gesamten Masterseeds zu unterscheiden. Ein gestohlener gemeinsamer Masterseed kann beide Faktoren preisgeben. Eine realistische Erbschaftslösung sichert die notwendigen Bestandteile samt Formatbeschreibung und Prüfsumme, ohne beide Faktoren in einer ungeschützten Datei zusammenzulegen.

**Auffinden des Kalenderstarts.** Weil e₀ in der Festlegung verborgen ist, kennt ein frisches Gerät ihn nicht aus U allein. Für das Modell ist ein optionales deterministisches Wallet-Raster von 2¹⁸ = 262.144 Perioden sinnvoll. Wähle bei Erzeugung den zuletzt erreichten Rasterbeginn. Ein Empfänger, der die Adresse im zugehörigen Rasterabschnitt verwendet, hat bei einem Übergang höchstens 262.144 Perioden verbraucht. Damit verbleiben mindestens 1.832.960 Perioden oder 104,55 Modelljahre ab dem nächsten vollen Anmeldefenster. Für 100 Jahre muss der erste tatsächlich nutzbare Index a ≤ 341.904 sein. Eine beliebig lange verzögert finanzierte alte Adresse ist keine Garantie für volle 100 Restjahre. Die Wallet sollte solche Adressen nicht erneut zur Zahlung ausgeben. Die Reserve ist davon unberührt.

Je zu prüfendem Empfangszeitpunkt gibt es im aktiven Kalender höchstens acht plausible Rasterstarts. Für alte, abgelaufene Programme muss die Wiederherstellung auch historische Raster und alle tatsächlich benutzten Adressindizes kennen oder durchsuchen. Ohne feste Suchgrenzen, Metadaten oder eine verbindliche Ableitungsregel kann kein beliebiger Seedfund die vollständige Entdeckung aller UTXOs garantieren. Die Suche verursacht bei vielen Adressen erhebliche Rechenkosten. Öffentliche Adresslisten und Pfade vereinfachen dies. Ein statischer Notfallmappenbestand pro Adresse wäre nach der Ausgabe neuer Empfangsadressen zu ergänzen, falls man nur diese Listen zur Entdeckung nutzt. Die Seedvariante mit vollständig spezifizierter, lückenbegrenzter Herleitung vermeidet laufende Sicherheitszähler. Der Entwurf erfordert keine periodische Transaktion und kein periodisches Fortschreiben des Guthabens.

**Was genau dauerhaft bleibt.** Das Protokoll verliert die Ausgabeberechtigung nicht mit Ende des Kalenders. Unverzichtbar bleiben die erforderlichen Schlüssel, auffindbare Programme, Unterstützung der Regeln, tragbare Gebühren und irgendwann Blockaufnahme. Sehr kleine UTXOs könnten wirtschaftlich unter den Kosten des langen Weges liegen. Beispielsweise kosten 7.744 vB bei hypothetischen 10 sat/vB 77.440 sat, bei 1 sat/vB 7.744 sat. Das ist eine Größenrelation, keine Gebührenprognose. Ein ausnahmsloses Versprechen, jeder beliebige Betrag werde immer wirtschaftlich ausgebbar bleiben, folgt daraus nicht. Eine spätere Zusammenführung oder externe Gebührenbeigabe bedarf eines eigenen Mehrinputprofils.

**Arbeitsstand D.** Der statische Reservepfad wurde mit der unabhängigen öffentlichen Nachweiskopie im Integrationsversuch erfolgreich geprüft. Die 144er-Frischebedingung ist kalendarisch öffentlich und hat keine endliche Anzahl von geheimen Werten. KDF, Adressentdeckung und das Modell realer Hardwaregeräte sind separat offen.

## 7. Separater Forschungszweig · Was Bitcoin für SHRINCS leisten könnte

### Der bestehende Standardisierungsentwurf

Die [normative Zustandsregel](https://github.com/SHRINCS/shrincs-bip/blob/main/SHRINCS.md#on-managing-state) verlangt das dauerhafte Weiterschalten des Zählers oder Festhalten der Erschöpfung vor der Berechnung einer zustandsbehafteten Signatur. Bei zweifelhaftem Zählerstand ist dieser Weg gesperrt. Der [Zustandsleitfaden](https://github.com/SHRINCS/shrincs-bip/blob/main/docs/state.md) erläutert, wie ein Gerät nur eine geschützte Wurzel speichern und die übrigen Daten an einen nicht vertrauenswürdigen Host auslagern kann. Der Host ersetzt die geschützte Wurzel nicht. Diese Methode reduziert Speicher, erfordert aber weiterhin eine authentische, gegen Zurücksetzen geschützte Aktualisierung.

**Gegenbeweis zur bloßen Belegung durch Höhe.** Derselbe Geräteschlüssel und dieselbe Bitcoin-Historie sind mit zwei Vorgeschichten vereinbar. Im ersten Fall wurde das Einmalblatt noch nie benutzt. Im zweiten wurde bereits eine Signatur an einen Partner herausgegeben, aber nie übertragen oder bestätigt. Eine aus Seed und Blockhöhe deterministisch wiederhergestellte Wallet kann diese Fälle nicht unterscheiden. Auch ein zweites Gerät kann gleichzeitig für denselben Block eine andere Nachricht freigeben. Selbst das spätere Verfallen einer Transaktion löscht die bekannten Signaturwerte nicht. Ein Zähler je UTXO wäre zudem falsch, wenn derselbe kryptografische Schlüssel mehrere UTXOs schützt. Das kryptografische Budget gilt je Schlüssel.

Aktuelle unabhängige Ansätze sind [Schlüsselherleitung aus BIP39](https://delvingbitcoin.org/t/deriving-shrincs-keys-from-a-bip39-seed-phrase/3583) und [Sjors Provoost, Unterkonten nach der Wiederherstellung, 14.12.](https://delvingbitcoin.org/t/shrincs-subaccounts-for-stateful-signatures-after-a-seed-restore/3666). Im zweiten Vorschlag erzeugt ein wiederhergestelltes Gerät ein eigenes zufälliges Unterkonto mit 62 Bit Kennung. Für bisherige Schlüssel ohne sicheren Zustand bleibt es beim langen stateless-Weg. Neue Empfänge in einem nachweisbar frisch erzeugten Bereich können wieder kurz signiert werden. Eine maskierte 12-B-Ankündigung soll die spätere Entdeckung unterstützen. Die Idee stellt keine verlorenen alten Zähler wieder her. Zufällige Kennungen reduzieren Überschneidungen, ohne sie mathematisch auszuschließen. Die Methode bietet gegenwärtig eine weniger weitreichende Änderung als ein neues Signaturprotokoll.

### Forschungshypothese S1 · Erlaubte Nachricht vor der Signatur einfrieren

Hier wird der Ablauf selbst geändert. Anders als bei herkömmlichem SHRINCS darf **vor** einer verbindlich abgeschlossenen Registrierung keine zustandsbehaftete Signatur erzeugt werden. Der Schlüssel ist exklusiv für dieses Protokoll und hat keinen anderen API-Pfad zur WOTS+C-Nutzung. Die Geräte bilden pro Schlüssel und Periode den vollständigen Digest aller Eingaben zur späteren Signatur einschließlich Protokollkennung, Kontext, Transaktionsinhalt und Eingangsindex. In einer bestätigten Anmeldung stehen der Digest c von 40 B und ein authentisierender, separat abgeleiteter privater Prüfwert w von 32 B über Schlüsselkennung, Periode und c. Das Bitcoin-Netz muss den privaten Prüfwert nicht selbst erzeugen. Alle Geräte benötigen dieselbe vollständige und geprüfte Sicht.

1. Alle Geräte bestimmen das Blatt aus dem unveränderlichen Zeitindex für den **Schlüssel insgesamt**. Bei gleicher Periode und mehreren verschiedenen authentisierten c unterlassen alle die Signatur. Bei genau einem c muss die lokale Absicht mit c übereinstimmen.
2. Erst nach Abschluss darf ein Gerät signieren. Alle Parameter einschließlich Randomizer, Signaturkontext, gewähltem Blatt und WOTS+C-Suchschritt müssten zu einem einzigen reproduzierbaren Transkript führen. Kein freiwilliges Nachsignieren oder weiterer frei wählbarer Signiereingang. Ein Restore kann eine unbekannte Periode überspringen.
3. Unter der Annahme ausschließlich regelkonformer Geräte und der festgeschriebenen Kettenhistorie ist eine einzige unterschiedliche Nachricht je Blatt ableitbar. **Genau eine physische Berechnung** auf unkoordinierten Geräten folgt daraus nicht. Mehrmalige Berechnung derselben Signatur kann Fehler- oder Seitenkanäle betreffen. Der heutige Entwurf erlaubt den Ersatz seines Speichergebots dadurch nicht.

Ein balancierter Baum der Tiefe 21 benötigt 870 B pro Signatur und 48 B öffentlichen Schlüssel. Im kompakten, von der Höhe bestimmten Direktformat mit 97 weiteren Inhaltsbytes und zwei 42-B-Ausgaben kostet die C rechnerisch 409 vB. Ein 88-vB-Datenträger führt zu 497 vB marginal. Eine klassisch finanzierte A mit 42-B-Rückgeld ergibt dagegen 616 vB. Das Rechenbeispiel ist ein alternatives Wallet-Protokoll. Zusätzliche Daten oder Konsensanforderungen zum Erzwingen der korrekten Blattwahl sind darin nicht enthalten. Die umfangreiche Schlüsselerzeugung, die vollständige Steuerung aller Signiergeräte und die Unvereinbarkeit mit den heutigen Regeln sprechen gegen eine Übernahme in den Hauptpfad.

### Forschungshypothese S2 · Ein Blatt pro bestätigter Reservierung

Ein anderer Ansatz ordnet pro Schlüssel **jeder verschiedenen, gültigen bestätigten Reservierung** den fortlaufenden Rang in Block-, Transaktions- und Outputreihenfolge zu. Wiederholungen derselben Reservierung werden dedupliziert. Auch nie vollzogene oder abgelaufene Einträge bleiben dauerhaft verbraucht. Es dürfen keine Ränge nachträglich freigegeben, zusammengelegt oder übersprungen werden, wenn das zu einer anderen Nachricht für ein bereits benutztes Blatt führen könnte. Ohne vollständige Rekonstruktion ab Schlüsselbeginn nur stateless verwenden.

256 bestätigte Reservierungen erfordern so lediglich BXMSS-8. Die direkte C kostet unter gleichen Annahmen 356 vB, hinzu kommen 88 vB marginal oder eine vollständige A. Der geringere Baumaufwand wird durch dauerhaften Zugriff auf bestätigte Registrierungshistorie erkauft. Ein prunender Node mit nur sechs Blöcken Puffer kann diesen globalen Rang nach Verlust des Walletzustands nicht liefern. Die Verwendung von Bitcoin als authentisiertes Reservierungsprotokoll könnte ein eigenständiges Forschungsergebnis sein. Eine sichere Vereinbarkeit mit WOTS+C, der Nachweis über deterministische Mehrfachberechnungen und eine praxistaugliche Wiederherstellung sind unbelegt. **S1 und S2 sind keine Empfehlungen zum zustandslosen Verwenden heutiger FXMSS-Schlüssel.**

## 8. Node-Zustand, Implementierungsumfang und Restrisiken

Die Hauptvariante verwendet keine neue Coinbase-Regel, kein Blockheaderfeld und keine Änderung von Proof of Work oder der allgemeinen Transaktionsserialisierung. Der Träger übermittelt einen gewöhnlichen OP_RETURN-Output. Das bloße Vorhandensein dieses Outputs aktiviert keine historische Bedeutung. Die neue Ausgaberegel braucht einen Bitcoin-Konsensvorschlag. Eine neue native Witness-Version mit 40-B-Programm erlaubt einen klar abgegrenzten Softfork-Entwurf gemäß [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki). Ältere Nodes erzwingen die zusätzliche Bedingung nicht. [BIP 341](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki) macht deutlich, weshalb ein weiterhin allein nutzbarer klassischer Schlüsselpfad für das vorliegende Bedrohungsmodell ungeeignet ist.

**Ermittlung des Orts.** Im vorigen vollständigen Drei-Block-Fenster werden exakt passende Nicht-Coinbase-Outputs in Höhe, Transaktionsposition und Outputposition durchnummeriert, beginnend bei 0. Es zählen alle passenden Datensätze, auch syntaktisch passende Wiederholungen und später kryptografisch unpassende Inhalte. Nur der konkret referenzierte Eintrag muss für C passen. Die Wallet kennt den Ort erst nach Bestätigung. Durch die Platzierung im Witness wird T dadurch nicht verändert. Ein geänderter Ort für denselben Datensatz erzeugt keinen neuen Zahlungsinhalt. Alle Werte außerhalb der aktuellen Liste sind ungültig.

**Speicher.** Jeder 88-B-Output kostet mindestens 352 WU. Aus 4 Mio. WU folgen höchstens 11.363 solcher Einträge pro Block, vor allem weiteren Blockaufwand. Drei Blöcke erlauben höchstens 34.089 Einträge. Ein u16 genügt. Die vorherige abgeschlossene Periode und die laufende Aufnahmeperiode benötigen zusammen höchstens sechs Blöcke. Speichert man pro Eintrag a und t mit zusammen 72 B, ergibt das 6·11.363·72 = **4.908.816 B oder 4,68 MiB** plus Längen, Index- und Verwaltungsdaten. Ein kontinuierlicher Puffer muss nicht sechs volle Blöcke gleichzeitig halten, wenn beim Periodenwechsel früh freigegeben wird. Der Wert ist eine konservative Rohgrenze, kein gemessener Prozessspeicher. Die frühere 1,5-MiB-Näherung setzte nur drei Blöcke, 8.192 Einträge und 64 B je Eintrag voraus. Die frühere 324-MiB-Variante ist ebenfalls kein direkter Vergleich bei gleichen Parametern.

**Weitere Speicheroption.** Bei C kann der Node das Paar aus M, x und D vollständig neu berechnen. Er könnte also je Paar nur H("index",a,t) von 40 B statt 72 B speichern. Das ergibt 2.727.120 B bzw. 2,60 MiB plus Verwaltung. Gegen die Referenz mit exaktem Vergleich entstehen ein zusätzlicher Hash pro Datensatz und eine weitere Zielbindungsannahme. Die Wallet braucht für die Konflikterkennung nach wie vor die Originalpaare. Für das erste Modell deshalb unveränderte Paare vorhalten.

**Rechenkosten.** Pro regulärem Input D, eine Kette von 1 bis 2.048 Schritten, ein Segmentblatt, zehn Innenknoten, ein Programmhash, M, ein klassischer Digest, a und t sowie eine BIP-340-Prüfung. Das ergibt höchstens 2.065 Hashaufrufe der Modellfunktionen außerhalb der Schnorrprüfung. Die Kosten pro Aufruf hängen von Nachrichtenlänge und SHAKE-Rate ab. Im Zwei-Output-Profil passen vor weiterem Blockaufwand höchstens 3.445 reguläre C in 4 Mio. WU. Bei einem Output sind es 4.179, rechnerisch bis zu 8.558.592 reine Kettenschritte. Kein allgemeines Worst-Case-Benchmark. Ein konservatives Prüfbudget für gültige und ungültige Einlieferungen, Tests auf leistungsschwachen Geräten und getrennte Mempool-Limits sind nötig.

**Implementierung.** Der Node extrahiert die Einträge bei der Verarbeitung validierter Blöcke. Beim Neustart muss der Puffer konsistent persistent vorliegen oder aus jüngsten Blöcken neu aufgebaut werden. Pruning darf diese Daten nicht vorher vernichten. Ein nachträglich vollständig synchronisierender Node hat dieselben Eingangsbytes. Ein UTXO-Snapshot allein enthält sie nicht und muss durch die erforderliche jüngste Blockhistorie ergänzt und entsprechend abgesichert werden. Die Mempool-Prüfung verwendet die nächste mögliche Blockhöhe. Ablauf und Referenzfenster sind bei jedem Blockwechsel neu zu beurteilen. Ein zuvor positiver, ausschließlich nach wtxid indizierter Skriptcache darf die aktuelle Höhen- und Ankerprüfung nicht aushebeln. Vor Aktivierung sind Codes, verbindliche Feldgrößen, maximale Inputanzahl, Prüfung des Reservetyps und Fehlersignale festzuschreiben. Wallet- und Relay-Software muss den neuen Ausgabetyp kennen. Eine unangepasste Bestandsnode bietet diesen Schutz nicht.

**Restrisiken.** Das Sicherheitsargument setzt eine bis zum Anmeldeschluss geheim gehaltene und für jede spätere Periode unvorhersagbare Öffnung voraus. Erforderlich sind auch Bindung der Registereinträge und Baumwurzeln, Widerstand gegen alternative Schlüsselöffnungen, viele gleichzeitige Ziele und die Unfälschbarkeit des Reserveschlüssels. Ein Beweis im Quanten-Zufallsorakelmodell unter adaptiven Offenlegungen fehlt. Die externe Verfügbarkeit eines Trägers, die ökonomische Einlösung bei hohen Gebühren und die Verfügbarkeit einer bestätigten C sind davon unabhängig. Die ausgeschlossene Reorganisationsfrage bleibt gemäß Projektübergabe eine getrennte spätere Prüfung.

**Arbeitsstand E.** Der Bestand an Konsensdaten ist beziffert. S1 und S2 sind als eigener Forschungszweig abgegrenzt. Es gibt keinen Beleg dafür, dass Bitcoin die Zustandsvorschriften des heutigen SHRINCS-Verfahrens ersetzt.

## 9. Prüfnachweise und Reproduktion

### Modellprüfung

[Quelltext](../10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_shrincs_20261215.py) und [gespeicherte Rechenwerte](../10-Benchmarks/Results/SHRINCS-Results-2026-12-15.txt). Aus dem Projektordner genügt Python ab 3.9 ohne externe Pakete, Assertions aktiv.

~~~sh
python3 -B output/qday_shrincs_20261215.py
~~~

Das Skript prüft den vollständigen Positionsraum von 2.095.104 Zeitwerten, alle 1.024 Merkle-Pfade, die Randhöhen, einzelne Kettenöffnungen einschließlich Segmentwechsel, Vertauschungen, Startwert, Reserveposition, Längen und Byteänderungen an T und V. Es modelliert die Konfliktprüfung bei gleichen und verschiedenen Outpoints und prüft das Verhalten bei einer unvollständigen Ansicht. Für jeden Slot wird der Index geprüft, nicht jede mögliche Kettenöffnung neu berechnet. Die entsprechenden Testschlüssel sind öffentliche Platzhalter. Im dokumentierten Lauf dauerte die reine Baumkonstruktion lokal 1,463 Sekunden in Python 3.12.16. Dies ist ein einzelner Lauf und kein Hardware-Wallet-Benchmark. Programmwert dieses Tests in Hex:

~~~text
a56b765630cec46edf7f050373f0f3241f9b26e334b00bdc4848b6b0f7ae4c8ffe2fddf0e8122454
~~~

Die Tabellen verwenden exakt serialisierte Modellfelder. Der Vergleich mehrerer Anmeldungen misst die Größe mit identisch langen Byteplatzhaltern. Er simuliert weder eine tatsächlich koordinierte Gruppe noch deren Aufnahme. Die meisten Vergleiche mit anderen Signaturverfahren beruhen auf den publizierten Längen. Dies gilt ausdrücklich auch für SHRINCS.

### Versuch mit echten Signaturgleichungen und künstlichen Zahlungsdaten

[Python-Test](../10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_reservetest.py), [OpenSSL-Test in C](../10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_slh_reservetest.c) und [Laufprotokoll](../10-Benchmarks/Results/Reserve-Results-2026-12-15.txt). Das C-Programm verwendet die **Programmiersprache C**. Es ist nicht mit der als C bezeichneten Zahlung zu verwechseln. Die folgenden Befehle entsprechen der hier vorhandenen macOS-Umgebung mit OpenSSL 4.1.0. In anderen Umgebungen die Include- und Bibliothekspfade auf eine OpenSSL-Version mit SLH-DSA-Unterstützung setzen. Die Programme akzeptieren keine privaten Nutzerschlüssel.

~~~sh
mkdir -p tmp
cc -O2 -Wall -Wextra -I/opt/homebrew/opt/openssl@4/include -L/opt/homebrew/opt/openssl@4/lib output/qday_slh_reservetest.c -lcrypto -o tmp/qday_slh_test
python3 -B output/qday_reservetest.py tmp/qday_slh_test
~~~

1. Der [öffentliche BIP-340-Testvektor 0](https://github.com/bitcoin/bips/blob/master/bip-0340/test-vectors.csv) wird mit dem Testskalar 3 reproduziert. Die Python-Arithmetik ist ausschließlich Demonstrationscode. Sie ist nicht für geheime Produktivdaten ausgelegt.
2. OpenSSL erzeugt einen echten öffentlichen SLH-Schlüssel aus den bewusst öffentlichen Testbytes 00 bis 5f. Er wird als Reserveblatt eingesetzt. Für diesen zweiten Test gilt eine andere Wurzel als im Größenmodell. U.program in Hex ist `41e2aa419c87aeb35a8dfe7033a9981865f8e86fc0b386a1e209b3886a72653880727dcdbdb573e7`.
3. Ein synthetischer Satz von TxOuts in drei Blöcken enthält eine korrekte Registrierung. Die reguläre Signatur und der Pfad werden für alle drei gültigen Höhen akzeptiert, vor und nach dem Zeitfenster abgelehnt. Geänderte Felder, Marker, Positionsbytes, Geschwister und das Geheimnis werden negativ geprüft. Besonders relevant ist ein Test mit umgekehrten Outputs und **korrekt neu erzeugter klassischer Signatur**. Derselbe historische Registereintrag genügt dafür nicht.
4. Der simulierte Reservefall speichert 404 B öffentliche Start- und Pfaddaten. Das Python-Programm entfernt anschließend Baum und Kalender-Testseed aus dem weiteren Ablauf. In der Testhöhe 7.858.476 ist die normale Frist abgelaufen. Der SLH-Schlüssel wird in OpenSSL aus denselben öffentlichen Testwerten erneut erzeugt, die öffentliche Gleichheit geprüft und eine 29.792 B lange Signatur erstellt. Ein separat importierter öffentlicher Schlüssel verifiziert die Signatur. Eine andere Zahlungsreihenfolge und eine geänderte SLH-Signatur werden abgelehnt.
5. Die beiden Signaturen messen 64 und 29.792 B. Die komplette synthetische Reservetransaktion misst 30.516 B, 30.975 WU und 7.744 vB. Der SHA-256-Kontrollwert der Drahtbytes im Versuch ist `b2bc7cc094821f51e3e406d591f7ff7d567b23c985d1b97e4bbc1b16355e0a6c`. Das ist ein einfacher Kontrollhash, keine txid.

Die [OpenSSL-Schlüsseldokumentation](https://docs.openssl.org/4.0/man7/EVP_PKEY-SLH-DSA/) kennzeichnet die vorgegebene Seed-Eingabe ausdrücklich als Testfunktion. Die [Signaturdokumentation](https://docs.openssl.org/4.0/man7/EVP_SIGNATURE-SLH-DSA/) beschreibt den deterministischen Modus. Der Versuch demonstriert Reproduzierbarkeit und die Prüfung eines konkreten Signaturpaares. Er testet **keine** Wallet-KDF, kein echtes Wiederherstellen eines Geräts, keine Bitcoin-Core-Integration, keine vollständigen Bitcoin-Blockdateien und keine Konsensaktivierung. Die synthetische Genesis, Versionsbytes und Testkennungen sind keine öffentlichen Netzwerkzuweisungen. Es ist kein Geld geflossen.

### Prüfsummen der Quelltexte

| Datei in output | SHA-256 |
|---|---|
| qday_shrincs_20261215.py | `8246de75982b97081ebf214607db3077812d02af08ade3464c7f6b1411b9c548` |
| qday_reservetest.py | `5071b88466561930d5677dc1bb84493a13361638fa914c71e30f02bca0eb2b84` |
| qday_slh_reservetest.c | `d56afea9f899ba027a512dfd2fec709dcb33e476ab205402a1aa2cb2709d36d4` |

## 10. Entscheidungsstand und Übergabe

**Was übernommen werden sollte.** Der Drei-Block-Zeitpfad bleibt das reguläre Verfahren. Das Reserveblatt auf der letzten festen Position ist der klarste Anwendungsfall einer aus FXMSS abgeleiteten Idee. Es spart unter den geprüften Parametern pro Zahlung zehn vB. Der Wallet wird die zusätzliche Aufgabe übertragen, 400 öffentliche Pfadbytes zu sichern oder regenerieren zu können. Eine komplexe, nutzerdefinierte Baumform, kleinere Sicherheitsparameter oder ein echtes Einmalsignaturverfahren sind für diese Einsparung unnötig.

**Was zunächst im Prototyp bleiben sollte.** Eine zweite Erkennungsfunktion für den OP_RETURN-Eintrag unterstützt gleichberechtigte Geräte und Wiederherstellung. Sie kostet im 32-B-Profil wegen der Pushgrenze 33 zusätzliche vB im Vorgang. Gegenüber dem 301-vB-Segmentmodell mit 55-vB-Anker ohne Erkennung ergibt sich insgesamt **23 vB Mehraufwand** für die zusätzliche Mehrgerätefunktion, trotz 10 vB kleinerer C. Wer ausschließlich auf Datensparen optimiert, übersieht diesen Unterschied. Das beides einschließende Hauptprofil liegt bei 379 vB marginal und 498 vB mit klassischem Gebühreninput und geschütztem Wechselgeld. Bei einem zweiten Input, zusätzlichem Wechselgeld oder weiteren erforderlichen Transaktionen sind die 498 keine Pauschalzusage.

**Was eindeutig offen bleibt.** Kein hier verifiziertes Verfahren schafft bei gleichbleibenden Annahmen eine vollständig PQ-geschützte autonome Einzel-A mit Rückgeld und vollständiger C unter 500 vB. Die 64er-Umlage und das 497-vB-Isogeniebeispiel ändern die Voraussetzungen. Der klassische Funding-Input ist keine sichere Endlösung für eine bereits eingetretene vollständige Kompromittierung. Die Reserve von U liefert in diesem Fall eine eigenständige, teurere Verfügungsmöglichkeit ohne A. Ein formal nachgewiesener Austausch der Grundarchitektur ist weder erforderlich noch begründet.

### Priorisierte Fortsetzung für eine andere Forschungsgruppe

1. **Sicherheit des normalen Pfads.** Reduktion für H, H32 und den Baum mit Reserveblatt im Mehrnutzerfall erarbeiten. Unterscheide vorab passende Anmeldungen, alternative Öffnungen nach dem Leak, adaptive frühere Freigaben, zusätzliche verräterische Information durch t und konkurrierende ehrliche Geräte. Die Reserve hat eine eigene Fallunterscheidung. Ändert sich die Schlüsselöffnung, ist die Programmbindung betroffen. Bleibt sie gleich, benötigt ein neuer Zahlungsinhalt eine Digestkollision oder neue gültige unabhängige Signatur. Eine echte gemeinsame Schranke ist noch nicht hergeleitet.
2. **Finanzierung.** Als eigenständiges Ziel die autonome, durchgehend geschützte A mit Rückgeld im 209-vB-Restbudget prüfen. Tolerierte Änderungen explizit bilanzieren. Eine Bindung nur der Auszahlungsadresse des Rückgelds schützt noch nicht gegen die erzwungene Vernichtung eines Gebührenbetrags. Vorfinanzierungen und andere erforderliche Transaktionen dürfen aus der Kostenrechnung nicht verschwinden.
3. **Geräte und Wiederherstellung.** Den vollständigen Blockscan gegen teilweise fehlende Daten, Ausfall nach Freigabe und unabhängige Geräte experimentell prüfen. Das Gerät muss den geheimen x-Wert vor Schluss selbst schützen. Öffentliche Pfadkopie, KDF und vollständig beschriebene Suchregel für Adressen testen. Der Zugang zu weiteren Adressen nach Wiederherstellung und die einmalige Auswahl einer konkreten Zahlung sind separate Fragen.
4. **Referenzimplementierung.** Die aktuelle Eininput-Studie in eine unabhängige zweite Implementierung übertragen. Blockverarbeitung, exakte Aufnahme der syntaktischen Datensätze, Pruning, Snapshot-Start, Cache und Relay unter Maximalbelastung messen. Die Fallunterscheidung zwischen garantiertem und optionalem Zustand beibehalten. Die hier ausgeschlossene Kettenfrage separat bearbeiten.
5. **SHRINCS-Forschung getrennt führen.** Bei S1 und S2 zuerst nachweisen, unter welchen Bedingungen alle Signiervorgänge desselben Blattes identische Signiereingaben erhalten. Erst danach eine Abweichung vom aktuellen Entwurf erwägen. Für den bestehenden SHRINCS-Einsatz gelten unverändert die Speicherregeln der Spezifikation.

**Abschlussstand 15.12.2026.** Die rechnerischen Verbesserungen und beschriebenen positiven wie negativen Testfälle sind reproduzierbar. Die kryptografische Übertragung auf Q-Day ist ein Forschungsvorschlag. Die hohen Sicherheits- und Verfügbarkeitsforderungen rechtfertigen aktuell weder eine Freigabe für echte Bitcoin-Verwahrung noch die Behauptung, das Gesamtproblem der 500-vB-Grenze sei gelöst.
