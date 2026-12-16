# BIP Q-Day – Forschungsiteration: Minimum On-Chain Data

Forschungsstand: 10. Dezember 2026 | Weiterentwicklung von HRK-OTS-W

Ich habe den Forschungsauftrag auf unseren bisherigen Entwurf angewendet, insbesondere auf die unabhängigen Geheimnisse, die 2-aus-3-Autorisierung, die zeitlich getrennten Blockchain-Einschreibungen und die Abwehr des Precomputed Authorization Attack.

Das erste Ergebnis ist vielversprechend: Die Grenze von 300 vBytes erscheint architektonisch erreichbar. Allerdings noch nicht mit einem vollständig geprüften Sicherheitsnachweis und nicht ohne Änderungen an der bisherigen Nachweisarchitektur.

Neuer Forschungskandidat – bei Bündelung von 100 Vorgängen

Vollständiger Ausgabevorgang A → B → C

232,56 vB

Zusätzlich einschließlich anteiliger UTXO-Einrichtung

276,67 vB

Tatsächlich gespeicherte Daten inkl. Einrichtung

356,20 Bytes

Sicherheitsstatus

Noch nicht abschließend geprüft

Rechnerischer Architekturentwurf unter definierten Annahmen, keine bereits implementierte Bitcoin-Transaktion. Insbesondere die Gebührenfinanzierung nach einem vollständigen Bruch klassischer Signaturen und die zeitliche Gültigkeit müssen noch abschließend gelöst werden.

## 1. Wo unser bisheriges Modell zu viele Daten benötigt

Unser bisheriger HRK-OTS-W-Entwurf enthält mehrere Nachweise, die sich gegenseitig ergänzen, aber erhebliche Datenmengen erzeugen. Das ursprüngliche Forschungsdokument sieht insbesondere zwei Referenzschlüssel, Geheimnisse, Signaturen, Policy-Merkle-Nachweise und historische Einschreibungsnachweise vor.

BIP-Q-Day_HRK-OTS-W_Modellbeschreibung_2026-12-06(1).pdf

Die jüngsten Forschungsiterationen haben bereits gezeigt, dass allein die historischen Nachweise und Merkle-Pfade mehrere Hundert vBytes beanspruchen können.

| Bestandteil | Optimierungspotenzial |
| --- | --- |
| Klassische Referenzsignaturen | Vollständiger Verzicht |
| Referenz-Public-Keys | Vollständiger Verzicht |
| Merkle-Pfade der Geheimnisse | Ersatz durch rückwärts verwendete Hashketten |
| Historische Transaktionsnachweise | Ersatz durch begrenzten lokalen Konsenszustand |
| Separate Referenz-UTXOs | Vollständiger Verzicht |
| Transaktionsrahmen von A und B | Nutzerübergreifende Bündelung |
| Mehrfache Einschreibung identischer Daten | Vermeidung durch deterministische Rekonstruktion |

Der entscheidende Ansatz besteht darin, Nachweise nicht lediglich zu komprimieren, sondern sie durch andere, möglichst gleichwertige Sicherheitsmechanismen überflüssig zu machen.

## 2. Neuer Modellvorschlag: HRK-Chain

Vorläufige Arbeitsbezeichnung.

Ich würde drei unabhängige Master-Secrets beibehalten, aber untersuchen, ob sich die bisherige Merkle-Struktur durch drei unabhängig voneinander erzeugte Hashketten ersetzen lässt.

Die beiden unabhängigen Freigaben bleiben erhalten. Das dritte Geheimnis dient weiterhin als Reserve.

Warum Hashketten?

Eine Hashkette kann so eingerichtet werden, dass die Offenlegung eines Geheimnisses zwar die Berechnung früherer Geheimnisse ermöglicht, nicht aber zukünftiger Geheimnisse.

Weil die früheren Zeitfenster bei Offenlegung bereits geschlossen sind, kann die nachträgliche Kenntnis dieser Geheimnisse unter unserer Reorg-Annahme keine neue gültige Autorisierung mehr erzeugen.

Die Verwendung solcher Hashketten ist kryptografisch nicht neu. Sie findet sich bereits in älteren Einmalpasswortverfahren und insbesondere im aktuellen Bitcoin-Entwurf Sundial.

A One-Time Password System+1

Der Sicherheitsunterschied zu unserem bisherigen Modell besteht allerdings darin, dass frühere Geheimnisse nicht mehr vollständig unabhängig bleiben. Deshalb muss diese Änderung gesondert geprüft werden.

## 3. Die größte Einsparung: Verzicht auf historische Merkle-Nachweise

Bislang haben wir vorgesehen, dass C umfangreiche Nachweise darüber mitführt, in welchen historischen Blöcken A und B eingeschrieben wurden.

Das muss möglicherweise nicht sein.

Wir könnten die Konsensregeln so gestalten, dass Nodes die Commitments aus einem begrenzten Zeitraum der Blockchain unmittelbar prüfen können.

C müsste dann keine vollständigen Nachweisketten mehr enthalten. Die Nodes würden anhand der bereits validierten Blockchain feststellen, ob beide erforderlichen Commitments innerhalb des zugelassenen Zeitfensters in unterschiedlichen Blöcken enthalten waren.

| Bisher | Neuer Ansatz |
| --- | --- |
| C enthält historische Merkle-Pfade | Node verwendet lokal validierte Blockdaten |
| Historische Transaktionen müssen nachgewiesen werden | Commitments werden unmittelbar geprüft |
| Umfangreiche Witness-Daten | Kleine Witness-Daten |
| Potenziell unbegrenzt alte Nachweise | Zeitlich begrenzter Datenbestand |
| OpenTimestamps-Beweispfade | Direkte Bündelung von Commitments |

Der Preis dieser Optimierung ist, dass die Nodes einen begrenzten Bestand kürzlich eingeschriebener Commitments verfügbar halten müssen. Außerdem würde die Möglichkeit entfallen, C ohne weiteren Nachweis beliebig lange nach der Autorisierung auszugeben.

Das ist eine Änderung der bisherigen Architektur und keine kostenlose Einsparung.

## 4. Konkrete Datenberechnung

Als einheitliche Vergleichstransaktion verwende ich einen Input und zwei Outputs mit jeweils 32-Byte-Witness-Programmen, beispielsweise Auszahlung und Wechselgeld. Die Berechnung folgt der Gewichtungsregel von BIP 141.

GitHub

Für die erste Modellrechnung gelten folgende Annahmen: drei Hashketten, zwei unabhängige 32-Byte-Geheimnisse, ein 32-Byte-Commitment des nicht verwendeten dritten Faktors, festgelegte Zeitparameter und direkte Prüfung der Referenzeinschreibungen.

| Bestandteil von C | Bytes |
| --- | --- |
| Transaktionsrahmen | 10 |
| Ein Input | 41 |
| Zwei Outputs | 86 |
| Zwei Geheimnisse | 64 |
| Commitment des dritten Faktors | 32 |
| Zeitfenster | 4 |
| Auswahl der Referenzfaktoren | 1 |
| Witness-Rahmen | 4 |
| Gesamtdatenmenge | 242 |

Das ergibt 653 Weight Units bzw. 164 vB für C allein.

Gesamter Ausgabevorgang bei 100 gebündelten Teilnehmern

Die beiden Referenzeinschreibungen enthalten jeweils 100 Commitments in einer gemeinsamen OP_RETURN-Transaktion. Sie finden weiterhin in getrennten Blöcken statt.

| Vorgang | Bytes pro Nutzer | WU pro Nutzer | vB pro Nutzer |
| --- | --- | --- | --- |
| Einrichtung UTXO, anteilig | 44,62 | 176,44 | 44,11 |
| Einschreibung A | 34,79 | 137,12 | 34,28 |
| Einschreibung B | 34,79 | 137,12 | 34,28 |
| Ausgabe C | 242,00 | 653,00 | 164,00 |
| A + B + C | 311,58 | 927,24 | 232,56 |
| Inklusive Einrichtung | 356,20 | 1.103,68 | 276,67 |

Die Bytezahlen sind für das angenommene Serialisierungsformat berechnet. Die Bündelungsgröße, die Finanzierung durch einen gemeinsamen Input und die neue Konsenslogik sind Modellannahmen.

Die Einrichtung ist nur dann so günstig, wenn eine gemeinsame Funding-Transaktion viele geschützte Outputs erzeugt. Wenn 100 Nutzer jeweils eigene Inputs einbringen, steigt der Gesamtbedarf in dieser Modellrechnung auf rund 334 vB pro Nutzer.

## 5. Zweite Optimierung: Unter 200 vBytes mittels Witness

Hier sehe ich noch erhebliches Potenzial.

Statt die Commitments in OP_RETURN-Outputs zu speichern, könnte man sie in einem definierten Bereich des Witness unterbringen, beispielsweise im Taproot Annex.

Der Annex ist bereits in BIP 341 vorgesehen. Seine Verwendung für diesen Zweck müsste allerdings standardisiert werden, da entsprechende Transaktionen nach der gegenwärtigen Bitcoin-Core-Policy nicht standardmäßig weitergeleitet werden.

GitHub+1

Bei dieser Variante würde ich gleichzeitig untersuchen, ob wir die Commitments von 32 auf 40 Bytes vergrößern sollten. Das schafft zusätzlichen Spielraum für die kryptografische Analyse von quantenmechanischen Multi-Target-Angriffen.

Unter Einrechnung von zwei expliziten Referenzpositionen mit insgesamt zwölf Bytes ergibt sich:

Vergleich der vollständigen Ausgabevorgänge (A + B + C)

OP_RETURN, einzeln

482 vB

OP_RETURN, gebündelt

232,56 vB

Witness, gebündelt

189,26 vB

Gewöhnliche Taproot-Zahlung

154 vB

Modellrechnung für einen Input, zwei Outputs und bei Bündelung jeweils 100 Teilnehmer. Ohne Einrichtung, Fallback und zusätzliche Referenzsignaturen.

| Bestandteil | Bytes | WU | vB |
| --- | --- | --- | --- |
| A, anteilig | 41,70 | 44,52 | 11,13 |
| B, anteilig | 41,70 | 44,52 | 11,13 |
| C einschließlich Referenzpositionen | 254,00 | 665,00 | 167,00 |
| Gesamt | 337,40 | 754,04 | 189,26 |
| Inkl. anteiliger Einrichtung | 382,02 | 930,48 | 233,37 |

Die erweiterte Zielmarke von 200 vBytes wird damit rechnerisch unterschritten. Die tatsächliche Datenmenge steigt gegenüber der OP_RETURN-Variante mit 32-Byte-Commitments jedoch an. Das ist insofern keine reine Dateneinsparung, sondern teilweise eine Nutzung des Witness-Rabatts.

## 6. Sicherheitskritische Alternative: Klassische Signaturen zunächst behalten

Ich würde die klassischen Referenzsignaturen noch nicht endgültig aus unserem Modell streichen.

Zwar können wir bei einem vollständigen Bruch von secp256k1 nicht mehr auf deren Unfälschbarkeit vertrauen. Solange dieser Bruch aber nicht eingetreten ist, stellen die Referenzschlüssel unter Umständen eine zusätzliche Hürde dar, wenn eines unserer Geheimnisse kompromittiert wird.

Die Witness-Variante eröffnet uns die Möglichkeit, sogar diese zusätzliche Sicherheit zunächst zu behalten.

| Zusätzliche Sicherheitsbestandteile | Mehrbedarf |
| --- | --- |
| Zwei klassische Schnorr-Signaturen | 128 Bytes |
| Zwei Public Keys | 64 Bytes |
| Zusätzliches Serialisierungsfeld | 2 Bytes |
| Commitment eines späteren Fallback-Pfades | 32 Bytes |
| Mehrbedarf insgesamt | 226 Bytes |

Konservativer Forschungskandidat

245,26 vB

Vollständiger Ausgabevorgang mit zwei zeitlich getrennten Einschreibungen, zwei Geheimnissen, zwei klassischen Signaturen und Fallback-Commitment.

Einschließlich anteiliger Einrichtung

289,37 vB

Tatsächliche Bytes inkl. Einrichtung

608,02

Das Fallback-Commitment reserviert hier lediglich die kryptografische Bindung an einen später zu spezifizierenden Fallback-Pfad. Dessen sichere Funktionsweise und die Kosten seiner tatsächlichen Benutzung sind noch nicht nachgewiesen.

## 7. Adversarial Review – Angriff auf den neuen Entwurf

Ich habe die neue Architektur zunächst gegen unsere zentralen Angriffsszenarien geprüft.

| Angriff | Vorläufiges Ergebnis |
| --- | --- |
| Berechnung sämtlicher klassischer Private Keys | Hashbasierte Faktoren bleiben erforderlich. |
| Precomputed Authorization Attack | Bedingter Schutz durch geheime, UTXO- und zeitfenstergebundene Commitments. |
| Kopieren von C aus dem Mempool | Keine abweichende Auszahlung möglich, sofern alle relevanten Transaktionsparameter gebunden sind. |
| Nachträgliche Einschreibung nach Offenlegung | Zeitfenster bereits geschlossen. |
| Replay gegen andere UTXOs | Outpoint- und Policy-Bindung erforderlich. |
| Kompromittierung eines Master-Secrets | Zweiter unabhängiger Faktor weiterhin erforderlich. |
| Ableitung zukünftiger Geheimnisse | Soll an der Einwegfunktion der Hashkette scheitern. |
| Berechnung früherer Geheimnisse | Möglich; nur bei wirksam geschlossenen Fenstern unkritisch. |
| Begrenzte Reorganisation | Sicherheitsabstand erforderlich. |
| Tiefe Reorganisation | Weiterhin kritisches Restrisiko. |
| Zensur von A, B oder C | Kein unmittelbarer Diebstahl, aber erhebliche Verfügbarkeitsrisiken. |
| Erschöpfung der Hashkette | Sicherer Fallback oder rechtzeitige Migration erforderlich. |
| Gebührenfinanzierung nach Q-Day | Noch nicht vollständig gelöst. |

Drei Probleme müssen wir besonders ernst nehmen

Erstens: Gebührenänderungen. Wenn A und B sämtliche Zahlungsparameter von C binden, können wir nachträglich nicht ohne Weiteres dessen Gebühren erhöhen. Ein begrenzter, vorab autorisierter Gebührenkorridor oder CPFP mit sicher ausgabefähigem Wechselgeld wäre zu untersuchen.

Zweitens: Langfristigkeit. Eine Hashkette mit 1.024 täglichen Zeitfenstern reicht nur rund 2,8 Jahre. Wir dürfen aus einer datensparenden Architektur keine Verpflichtung machen, Bitcoin regelmäßig bewegen zu müssen. Längere Hashketten erhöhen allerdings die Validierungskosten.

Drittens: Unabhängigkeit der Geheimnisse. Unsere ursprüngliche HKDF- und Merkle-Lösung besitzt den Vorteil, dass die Offenlegung eines Geheimnisses nicht automatisch frühere Fenstergeheimnisse offenlegt.

Deshalb habe ich eine weitere Modellrechnung mit vollständig unabhängigen Fenstergeheimnissen und einem gemeinsamen Merkle-Nachweis für 1.024 Fenster durchgeführt. Sie kommt bei Verwendung des Witness-Carriers auf ungefähr 269,26 vB für den Ausgabevorgang ohne zusätzliche Referenzsignaturen und ohne Einrichtung.

Diese Variante sollte unbedingt erhalten bleiben, weil sie näher an unserem ursprünglichen Sicherheitsmodell liegt.

## 8. Auswirkungen auf Bitcoin Full Nodes

Wir dürfen den geringeren Datenbedarf nicht dadurch erkaufen, dass wir die Belastung der Nodes an anderer Stelle unverhältnismäßig erhöhen.

| Ressource | Neuer Entwurf |
| --- | --- |
| Permanentes UTXO-Set | Keine zusätzlichen Referenz-UTXOs |
| Dauerhafter Transaktionsindex | Nicht erforderlich |
| Temporärer Commitment-Speicher | Erforderlich |
| Merkle-Verifikationen | Deutlich reduziert bzw. entfallen |
| Hashberechnungen | Bei Verwendung von Hashketten erhöht |
| Pruned Nodes | Grundsätzlich kompatibel, sofern der erforderliche Datenbestand erhalten bleibt |
| Zusätzliche Vertrauensinstanzen | Nicht erforderlich |
| Zentrale Timestamping-Dienste | Optional, nicht konsensnotwendig |

Als vorläufige Referenz könnten wir einen maximalen Commitment-Datenbestand von 256 KiB pro Block und eine Aufbewahrung von 288 Blöcken untersuchen.

Das ergäbe maximal 72 MiB zusätzlichen temporären Commitment-Datenbestand, zuzüglich Verwaltungsaufwand. Eine entsprechende Begrenzung findet sich bereits im Sundial-Entwurf.

GitHub

Bei 1.024 Hashkettenpositionen müsste ein Node pro Ausgabe maximal etwa 2.048 Hashkettenschritte für die beiden Faktoren berechnen. Dafür benötigen wir zusätzlich eine blockweite Begrenzung der Validierungskosten und praktische Benchmarks.

Für die dauerhafte Gültigkeit historisch autorisierter Transaktionen könnten wir außerdem unseren ursprünglichen Merkle-Nachweis als alternativen, teureren Nachweispfad beibehalten. Dadurch wäre eine alte Autorisierung auch dann noch nachweisbar, wenn die Nodes die betreffenden Commitments nicht mehr im temporären Speicher halten.

## 9. Einordnung in die aktuelle Bitcoin-Forschung

Besonders relevant für unser Projekt ist der am 5. Dezember 2026 auf der Bitcoin Development Mailing List vorgestellte Sundial-Entwurf (Pay to Sealed Epochs).

Dieser verwendet ebenfalls geschlossene Blockhöhenfenster, Hashketten, gebündelte Einschreibungen, direkte historische Referenzen und einen begrenzten Datenbestand.

Der Entwickler gibt einen Datenbedarf von 190,8 vB bei gebündelten Registrierungen an. Er weist allerdings ausdrücklich darauf hin, dass bislang weder eine Implementierung in Bitcoin Core noch eine unabhängige menschliche kryptografische Prüfung erfolgt ist.

Yacine

| Eigenschaft | Sundial | Unser Forschungsmodell |
| --- | --- | --- |
| Hashbasierte Autorisierung | Ja | Ja |
| Geschlossene Zeitfenster | Ja | Ja |
| Gebündelte Commitments | Ja | Ja |
| Zwei unabhängige Faktoren | Nicht als unsere 2-aus-3-Regel | Ja |
| Zwei getrennte Einschreibungsblöcke | Nicht grundsätzlich erforderlich | Ja |
| Klassische Zusatzsignaturen | Nein | Optional |
| Referenzfaktoren mit Reserve | Anderer Fallback-Ansatz | 2 aus 3 |
| Formale End-to-End-Sicherheit | Offen | Offen |

Wir sollten Sundial daher systematisch auswerten, statt sämtliche technischen Lösungen nochmals unabhängig zu entwickeln. Insbesondere sollten wir sauber herausarbeiten, worin der zusätzliche Sicherheitsnutzen unserer unabhängigen, zeitlich getrennten On-Chain-Zwei-Faktor-Authentifizierung liegt.

Quellen: Sundial – Bitcoin Development Mailing List und technischer Entwurf einschließlich Referenzimplementierung.

## 10. Fortlaufende Rangliste der Modelle

Die Rangliste ist vorläufig. Solange kein gleichwertiges Sicherheitsniveau nachgewiesen ist, darf ein kleinerer Datenbedarf nicht automatisch zu einer besseren Platzierung führen.

| Modell | Ausgabe in vB | Beurteilung |
| --- | --- | --- |
| V1–V3: Ursprüngliche Referenz-UTXO-Modelle | Noch einheitlich zu berechnen | Hoher Ressourcenbedarf |
| V4–V5: Versteckte Referenzschlüssel | Noch einheitlich zu berechnen | Weniger UTXOs |
| V6–V7: HRK-OTS-W | Über 500 in bisherigen Rechnungen | Sicherheitsreferenz |
| V8: Zero-Knowledge-Variante | Offen | Weiter untersuchen |
| HRK mit unabhängigen Fenstergeheimnissen und Witness | 269,26 | Besonders interessant |
| HRK-Chain mit OP_RETURN | 232,56 | Interessant |
| HRK-Chain mit Witness, Signaturen und Fallback-Commitment | 245,26 | Konservativer neuer Kandidat |
| HRK-Chain mit Witness | 189,26 | Datensparsamster Kandidat |
| Gewöhnliche Taproot-Zahlung | 154 | Vergleichsmaßstab |

## 11. Fortschritt hinsichtlich unserer Forschungsziele

Unter 700 vB

Rechnerisch erreicht

Unter 500 vB

Rechnerisch erreicht

Unter 300 vB

Mehrere plausible Kandidaten

Unter 200 vB

Ein plausibler Kandidat

Keine Zielmarke gilt bislang als abschließend sicherheitstechnisch nachgewiesen.

## 12. Nächste Forschungsprioritäten

Ich würde die weitere Forschung insbesondere auf folgende fünf Punkte konzentrieren:

- Unabhängige Geheimnisse erhalten: Unter 300 vB gelangen, ohne die Unabhängigkeit unserer ursprünglichen Fenstergeheimnisse aufgeben zu müssen.

- Langfristigkeit gewährleisten: Keine erzwungenen regelmäßigen Bitcoin-Transaktionen und keine unsicheren Fallback-Pfade.

- Historische Nachweise optimieren: Direkte Referenzierung im Normalfall, kompakter kryptografischer Nachweis als langfristiger Rückfallpfad.

- Sundial adversarial prüfen: Dessen technische Lösungen übernehmen, soweit sie unserem Sicherheitsmodell standhalten.

- Gebührenfinanzierung nach Q-Day lösen: Auch sämtliche vorbereitenden Transaktionen müssen unter den angenommenen Bedingungen zuverlässig eingeschrieben werden können.

Der bestehende stündliche BIP-Q-Day-Forschungsagent ist bereits eingerichtet. Ich habe ihn in diesem Durchgang nicht verändert.

Mein Fazit: Wir sollten die Grenze von 300 vBytes als verbindliches Entwicklungsziel beibehalten. Die bisherigen Ergebnisse rechtfertigen dieses Ziel. Noch nicht gerechtfertigt wäre allerdings die Behauptung, wir hätten es bereits ohne Sicherheitsverlust erreicht.

Die langfristig überzeugendste Lösung wäre ein Modell, das mit ungefähr 200–300 vBytes zwei unabhängige, zeitlich getrennte On-Chain-Autorisierungen ermöglicht und dabei weder das UTXO-Set dauerhaft vergrößert noch auf die Unfälschbarkeit elliptischer Kurven angewiesen ist.

Maximum security. Minimum on-chain data. Minimum protocol complexity.
