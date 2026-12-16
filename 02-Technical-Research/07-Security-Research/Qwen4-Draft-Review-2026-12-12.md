# BIP Q-Day · Kritische Prüfung des Qwen-4-Entwurfs v0.1

**12. Dezember 2026 · Entscheidungsvorlage für die nächste Forschungsrunde**

**Empfehlung.** Das Endpunktmodell als Forschungsansatz weiterverfolgen. Vor einer Weitergabe als implementierbare Spezifikation müssen insbesondere die Bytekodierung, die Freigaberegel der Wallet und die Kosten des gewählten Finanzierungsmodells korrigiert werden. Die bisherige Evidenz trägt weder eine allgemeine Zusage unter 300 vB noch eine quantitative Aussage zur Quantensicherheit.

## 1. Was der Versuch belegt

Die Architektur in den Einträgen 19–27 von `Bitcoin_Inherent_2FA/RESEARCH_STATE.md` stimmt mit der gewählten Forschungsrichtung überein. U ist der geschützte Coin. A finanziert aus dem Vorrat F einen bestätigten Beleg V. C verbraucht U und V gemeinsam. Im Endpunktmodell bleiben die klassische Signatur und ein zeitgebundener Zusatznachweis erforderlich. Im angenommenen Vollbruch liefert die Signatur allein keine unabhängige Sicherheit mehr. Dieses Modell verwendet **einen** zeitlichen Beleg. Die älteren Projektanforderungen I1–I3 mit zwei historischen Belegen sind damit nicht automatisch erfüllt. Der jeweilige Geltungsbereich sollte im Entwurf stehen.

- **Reproduziert.** Das vorhandene Python-Modell erfüllt alle 27 Erwartungen. Auch die Annahme einer zweiten echten Zahlungswahl gehört dazu. Die Zahl 27 misst die Übereinstimmung mit programmierten Erwartungen.
- **Am Quelltext geprüft.** Der Labor-Header entspricht bytegenau der Projektkopie. Der lokale Core-Quellbaum enthält die Aufrufe für Block, Mempool und Reorganisation. Das verlinkte Programm und die erfolgreiche Linkmeldung liegen vor. Der Header setzt ausschließlich im Regtest die Konstanten m=2, w=10, k=6 ein. Die Herkunftsregel zur späteren Aktivierung ist Entwurfsstand.
- **Eigene Gegenrechnung.** Das Python-Testframework von Bitcoin Core 32.1 serialisierte Transaktionsformen mit vorgegebenen Feldlängen. Damit lassen sich die Kosten prüfen. Die Platzhalter sind keine signierten, gültigen Testvektoren.
- **Offen.** Kein Node-Start oder neuer Build in diesem Review. Eintrag 28 bestätigt als späterer Projektstand den ausstehenden Nachweis durch vollständige Blöcke, Reorg, physisches Pruning und Wiederherstellung. Es liegen keine Messwerte zur tatsächlichen Blockaufnahme oder zur kryptografischen Sicherheit vor.

## 2. Die Größenangaben müssen nach Finanzierung getrennt werden

**Fundstellen** · §§ 5.2, 6.8, 8.3, 11, 15, 17.1 sowie Qwens Arbeitsstand § 5 Nr. 5.

Die 112 vB für A in § 15 passen zu einem einzelnen 64-Byte-Signaturelement im Witness. In § 11 und `Prototype/FUNDING_MODEL.md` wurde dagegen ein P2WSH-Vorrat mit Hashlock und ECDSA gewählt. Dieser Unterschied kostet im Rechenbeispiel 28 vB pro A. Die Behauptung, nur N=1 liege unter der Schwelle, ist schon innerhalb der alten Tabelle falsch.

| N | m | Einfache Finanzierung A+C | Gewählter P2WSH-Vorrat A+C | P2WSH plus anteiliger F-Output | P2WSH plus vollständiges Beispiel-Funding |
|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 281 / 324 | 309 / 352 | 352 / 395 | 463 / 506 |
| 2 | 1 | 289 / 332 | 317 / 360 | 360 / 403 | 471 / 514 |
| **4** | **2** | **298 / 341** | **326 / 369** | **369 / 412** | **480 / 523** |
| 1.024 | 10 | 364 / 407 | 392 / 435 | 435 / 478 | 546 / 589 |
| 65.536 | 16 | 413 / 456 | 441 / 484 | 484 / 527 | 595 / 638 |

Alle Zahlen in vB, jeweils **ein Ziel / Ziel plus Wechselgeld** mit 34-Byte-Ausgabeskripten. Nur m=2 ist im C++-Labor implementiert. N=2 ist eine zusätzliche Vergleichsrechnung. Das Python-Zahlungsmodell hat fest zwei Ausgänge. Die Form mit nur einem Ziel wurde für die Größenbestimmung gesondert serialisiert.

### Rechenweg

Nach [BIP 141](https://bips.dev/141/#transaction-size-calculations) gilt pro Transaktion Gewicht = 3 × Basisbytes + Gesamtbytes und vB = ⌈Gewicht / 4⌉. Alle Zähler und variablen Längen belegen hier jeweils ein Byte.

- A hat 95 Basisbytes. Das P2WSH-Skript hat 70 Bytes aus 1 + 33 + 1 + 34 + 1. Für t wurden 32 Bytes angenommen. Mit s Bytes für die DER-Signatur einschließlich SIGHASH_ALL sind die zusätzlichen Bytes 2 + 1 + (1+s) + 33 + 71 = 108+s. Das ergibt **488+s WU**. Bei s=71 oder 72 sind das 559 oder 560 WU und jeweils **140 vB**. Die ECDSA-Länge kann variieren. Maßgeblich ist die tatsächliche Kodierung gemäß [BIP 66](https://bips.dev/66/).
- Für C mit n Ausgängen gilt **4 × (92 + 43n) + 135 + 33m WU**. Bei m=2 ergibt das 741 oder 913 WU. Der leere Witness des zweiten Eingangs ist mit einem Zählbyte berücksichtigt.
- Wenn U ohnehin empfangen wird, kostet der zusätzliche P2WSH-Output F im selben Funding 8 + 1 + 34 = **43 vB** zusätzlich. Hat das Funding einen Eingang mit 64-Byte-Signatur und nur U und F als Ausgänge, kostet es insgesamt **154 vB**. Die in § 15.3 angegebenen 111 vB betreffen nur U. Die beiden letzten Spalten sind alternative Bilanzgrenzen. Die 43 vB sind in den 154 vB schon enthalten.
- Kosten für weitere Gebührenvorräte beim Empfänger oder für Wechselgeld, Fehlversuche, Erneuerungen und zusätzliches Gebührenmanagement sind nicht enthalten. Die 154 vB sind ein Größenbeispiel. Die sichere Herkunft dieses ersten Inputs ist eine eigene Voraussetzung.

| Form | Basisbytes | Gesamtbytes | WU | vB |
|---|---:|---:|---:|---:|
| Funding nur U | 94 | 162 | 444 | 111 |
| Funding U + F | 137 | 205 | 616 | 154 |
| A einfach | 95 | 163 | 448 | 112 |
| A mit F und s=71 | 95 | 274 | 559 | 140 |
| A mit F und s=72 | 95 | 275 | 560 | 140 |
| C mit m=2 und einem Ziel | 135 | 336 | 741 | 186 |
| C mit m=2 und Wechselgeld | 178 | 379 | 913 | 229 |

**Konsequenz für das Forschungsziel.** Unter 300 heißt höchstens 299 vB. Bei unverändertem C mit m=2 stehen für A höchstens 113 vB ohne Wechselgeld oder 70 vB mit Wechselgeld zur Verfügung. Schon die 95 Basisbytes von A übersteigen das zweite Budget. Selbst der vollständige Wegfall des Merkle-Pfads spart im Vergleich m=2 zu m=0 nur 17 vB. Das P2WSH-Profil benötigt dann immer noch 309 vB für ein Ziel. Allein durch weniger Baumebenen kann diese Variante das Ziel nicht erreichen.

## 3. Korrekturen an den Konsens- und Walletregeln

### Priorität 1 · Voraussetzungen der Freigabe trennen

**§§ 1, 3.1, 3.3, 9.1, 10.4.** Die Node-Regel prüft die Aufnahmehöhe von C. Sie kann die erste Weitergabe eines Geheimnisses an Dritte zeitlich nicht kontrollieren. Die Wallet muss die erste Offenlegung verhindern, bis derselbe geprüfte Zweig alle Bedingungen erfüllt. Hinzu kommt die Annahme A4 über den Erhalt der Historie bis einschließlich D. Sechs Nachfolgeblöcke sind ein Testparameter.

Für U in Block 99, j=1, w=10, k=6 folgt D=109. V muss in 100 bis 109 liegen. Die Wallet darf bei Tip 115 freigeben, C kann frühestens in Block 116 aufgenommen werden. Eine Bestätigung von V in Block 105 verschiebt die Grenze 109 nicht. Nach Fristende erlischt die Möglichkeit neuer Registrierungen für dieses Blatt. Ein rechtzeitig registrierter Auftrag kann später weiter ausgeführt werden, solange die erforderlichen Coins und Daten verfügbar bleiben.

**§§ 8.2 und 8.3.** Die Wallet wählt j vor A. Der Index geht in Q und über die Locktime in E ein. Eine spätere Bestätigung kann diesen Index nicht umdeuten. Die Vorgabe für einen Planungspuffer vor D sollte eine eigene Variable bekommen. Der Abstand k liegt hinter D. Falls der Planungspuffer ebenfalls sechs Blöcke betragen sollte, würde das Beispiel 105 + 6 ≤ 109 gerade nicht erfüllen.

### Priorität 1 · Bytekodierung eindeutig machen

**§§ 5.1, 6.3, 8.3.** Als exakte Scriptbytes fehlen im Entwurf die direkten Push-Längen. Für das Labor gelten gemäß Header und [BIP 141](https://bips.dev/141/#witness-program) folgende Formen. Die CompactSize-Länge des gesamten Scripts liegt außerhalb dieser Bytes.

| Rolle | Hex-Präfix | Rest | Scriptlänge |
|---|---|---|---:|
| U | `60 20` | R mit 32 Bytes | 34 |
| V | `60 21 01` | Q mit 32 Bytes | 35 |

**§ 6.2.** „Sortiert“ streichen. Die Position bestimmt links und rechts. Es gilt keine lexikografische Sortierung der Hashwerte. Eigene Vergleichsrechnung mit den vier öffentlichen Blättern aus `temporal_model.py` und der synthetischen Netzkennung ergibt zwei verschiedene Lockwerte R.

| Verarbeitung | R in Hex, direkte Hash-Bytefolge |
|---|---|
| Position gemäß Modell und Header | `b7e7b2c56f97731a1f9ae941d0e02336f52596ea5283b732b0516c4a9f4867f0` |
| Lexikografisch sortierte Kinder | `28f88cde3abb88c0d75d3482007ac48493fc6a385eee4be4bd42a68b984de9e3` |

Das erste Ergebnis stimmt mit dem Modell überein. Beide Werte sind ungeeignet als Regtest-Referenz, da der C++-Header den tatsächlichen Genesis-Hash verwendet. Für ein implementierbares Profil muss außerdem eindeutig feststehen, woher der Prüfer m, w und k kennt. Die Bindung an einen Hash ersetzt keine Festlegung der Parameter.

### Priorität 1 · Vorrat und Wiederherstellung konsistent beschreiben

**§ 11.2.** Die erste Tabellenzeile widerspricht dem eigenen P2WSH-Skript. Solange t verborgen und die Hashbindung intakt ist, genügt eine gebrochene Signatur allein nicht zur Ausgabe von F. Ab der ersten Offenlegung des Witness ist die rechtzeitige Finanzierung nicht mehr garantiert. Das berührt die Verfügbarkeit. Daraus folgt keine freie Umleitung von U.

**§§ 8.3, 9.1, 12.** Den Status jedes ausgegebenen Q vor der ersten Weitergabe dauerhaft speichern. Die Nummerierung in § 8.3 verschiebt diesen Schritt hinter die Bestätigung. Auch t oder seine reproduzierbare Ableitung, der F-Outpoint, das vollständige Witness-Skript einschließlich Schlüsselzuordnung und der Verbrauchsstatus gehören in die Sicherung. Die Wallet muss Erstfreigabe und erneute Übermittlung eines bereits festgelegten C unterscheiden. Ein Reorg setzt den Offenlegungsstatus nicht zurück.

### Priorität 2 · Identität des Belegs und Zahlungswirkung trennen

**§§ 3.2, 5.3, 6.5, 8.4.** Geprüft wird die Bedingung h_U < h_V ≤ D. Weder eine bestimmte Höhe innerhalb dieses Bereichs noch genau eine A-Instanz sind Voraussetzung von E und Q. Das bestehende Modell akzeptiert dieselben synthetischen Bytes bei 100, 105 und 109. Der [BIP-341-Digest](https://bips.dev/341/#common-signature-message) bindet die tatsächlichen Outpoints, aber keine Bestätigungshöhen. Die Signatur darf im Vollbruchszenario keine zusätzliche Garantie für die Unverwechselbarkeit des Belegs begründen.

**§§ 7, 12 und 17.** Die Testausgänge enthalten Platzhalter. Ein korrekter Zahlungseffekt garantiert für sich weder die spätere Ausgebbarkeit des Empfänger-Coins noch die Wiederherstellung geschützten Wechselgelds. Ein vollständiger Nachweis für I8 muss mindestens eine Folgezahlung abdecken. Das Testprofil endet für neue Registrierungen nach 40 Blöcken, im Mittel rund 6 Stunden 40 Minuten. Die Rechnung mit 65.536 Endpunkten und w=144 ergibt rund 179,4 Jahre. Für den Höhenmodus gilt D+k < 500.000.000. Die 31 Bits von Coin::nHeight sind eine andere Grenze.

## 4. Kryptografie und Quellen

| Stelle | Korrektur |
|---|---|
| § 4.2 H2 | [Grover](https://arxiv.org/abs/quant-ph/9605043) beschreibt eine Suche mit quadratischer Beschleunigung. Die Größenordnung 2^128 für ein ideales einzelnes 256-Bit-Ziel liefert keine garantierte Sicherheitsuntergrenze für den Gesamtentwurf. |
| § 4.2 H3 | Die generische Quanten-Kollisionssuche nach [Brassard, Høyer und Tapp](https://arxiv.org/abs/quant-ph/9705002) hat im idealisierten Modell die Größenordnung 2^(256/3), also rund 2^85,3 Abfragen. Diese Zahl lässt sich nicht unmittelbar auf ein festes Ziel oder die Sicherheit von Q übertragen. |
| §§ 4.3–4.4 | A3 setzt bereits voraus, dass nach Offenlegung kein ungebilligter Effekt zu einem früheren Q gefunden wird. Die Fallunterscheidung isoliert die Beweisaufgabe. Die Vereinigungsabschätzung liefert ohne Einzelabschätzungen keine Gesamtwahrscheinlichkeit. |
| § 2.3 | [BIP 360](https://bips.dev/360/) entfernt bei P2MR den Taproot-Key-Path. [BIP 361](https://bips.dev/361/) behandelt die Migration und setzt einen eigenen PQ-Signaturvorschlag voraus. Keiner definiert selbst einen neuen PQ-Signaturalgorithmus. |
| § 2.3 | Der im Projekt referenzierte [Beitrag von Boris Nagaev vom 20. Juli 2025](https://groups.google.com/g/bitcoindev/c/uUK6py0Yjq0) bindet eine TXID per MAC und wählt den frühesten gültigen Eintrag. Für die Zuschreibung eines mitverbrauchten Helfer-UTXOs ohne Zahlungsbindung fehlt dort der Beleg. |
| § 2.1 | Der [Preprint](https://www.preprints.org/manuscript/202508.1672) enthält einen Rechenfehler. Für 2.500 ist der aufgerundete binäre Logarithmus 12. Die angegebene Formel ergäbe 526 statt 525. Keine dieser Zahlen sollte als gesicherter Ressourcenbedarf herangezogen werden. Für das Vollbruchmodell kann die Zahl entfallen. |

## 5. Abnahmekriterien für v0.2

1. **Ein Profil festlegen.** Exakte Bytes, positionale Baumregel, Konstanten, Netzkennung, Belegbedingungen und Freigabezeit eindeutig definieren. R0 und R2 als offene Aktivierungsregeln vom Laborumfang trennen.
2. **Kosten am gleichen Profil ausweisen.** Dieselbe Finanzierung in Abstract, Beispiel, Tabelle und Fazit verwenden. Bei vier Endpunkten sind 326 / 369 vB der Ausgangswert für A+C unter den genannten Längenannahmen. Die 298 / 341 vB als Vergleich erhalten.
3. **Vollständigen Regtest-Vektor separat nachweisen.** Funding, F, A, U, V, C, beide Prevouts, Höhen, Digest, Byteanzahl und spätere Ausgebbarkeit des Wechselgelds dokumentieren. Mempool, Blockannahme, Reorg und Pruning getrennt bewerten.
4. **Sicherheitsurteil begrenzen.** A2, A3, A4 und I8 einzeln bewerten. Schutz vor einem nie gebilligten Zahlungseffekt, Verfügbarkeit und Fortgeltung alter Aufträge bleiben getrennte Aussagen.

### Prüfgrundlage

- `QWEN4_PROTOCOL_DRAFT_V0.1.md` · SHA-256 `03ef96171416b6f816de6f05c8c6091751e9f5bf7f6bb38fdb85af7575057c7f`
- `QWEN4_RESEARCH_STATE.md` · SHA-256 `f2b7a88662ff906690a356d0e0f0d707e0997446dfafb7aaeb392393c46ca2a4`
- Im Projektordner `Bitcoin_Inherent_2FA/First_Principles_Temporal_Authorization` insbesondere `CANDIDATE_ARCHITECTURES.md`, `SECURITY_ANALYSIS.md`, `IMPLEMENTATION_PLAN.md`, `temporal_model.py` und die drei Dateien in `Prototype`.
- Core 32.1 im lokalen Labor, insbesondere `src/coins.h`, `src/consensus/tx_verify.cpp`, `src/validation.cpp`, `src/script/script.cpp`, `src/script/script.h` und `test/functional/test_framework/messages.py`. Für die Größenkontrolle wurden CTransaction.get_weight und get_vsize auf die oben angegebenen Eingangs-, Ausgangs- und Witnesslängen angewandt.
