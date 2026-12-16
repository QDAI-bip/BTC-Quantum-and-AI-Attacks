# BIP Q-Day | Erstoffenlegung und Autorisierung ohne eigene Vortransaktion

**Kumulatives Forschungsjournal · begonnen am 14. Dezember 2026 · Bitcoin-Konsensforschung**

> **Aktueller Einstieg · 15. Dezember 2026 · Abschnitte 15–22**  
> Zuerst Abschnitt 22 und die [Rechnung zum Timestamping](../../02-Technical-Research/05-Timestamping/OP-RETURN-Timestamping-2026-12-15.md) lesen. Für die Kryptografie, die Gerätekoordination und die unabhängige Reserve folgt die [SHRINCS-Akte](../../02-Technical-Research/11-Related-Work/SHRINCS-Comparison-2026-12-15.md). Die Originalübergabe wurde in 17 abgeglichen. Der aktuelle Ansatz verwendet Drei-Block-Perioden und direkte oder gemeinsam geschriebene OP_RETURN-Einträge einer ohnehin stattfindenden Transaktion. C allein 291 vB, direkte Mitnahme zusätzlich 88 vB, eigenständige A samt C alternativ 498 vB. Die früheren Einträge bleiben als historische Herleitung erhalten.

> **Aktueller Einstieg nach der Zusatzprüfung vom 14.12.2026**  
> Abschnitt 06 bestimmt den gültigen Rahmen. Untersucht wird eine fest fortgeschriebene bestätigte Historie, K = 0. Die frühere 72-Block-Annahme ist entfallen. Abschnitte 02 und 03 beantworten die Fragen unabhängig. Abschnitte 04 bis 07 spezifizieren die Konstruktionen. Abschnitte 08 bis 11 liefern Ressourcen, Quellen und Tests. Abschnitt 12 enthält die Schlussbewertung. **Abschnitt 13 präzisiert die Empfehlung für H₅.** Wegen der zeitlichen Verschiebung bei wiederverwendeter Adresse gilt der feste Start mit 295 vB als bevorzugter Forschungsentwurf für den kurzen Hashpfad. Die 294 vB des relativen Starts setzen ein einziges U je Programm voraus.
>
> Die erste Kenntnis im Netzwerk ist aus Blöcken nicht bestimmbar. Die frühere exklusive Festlegung auf eine frei gewählte Zahlung braucht eine zahlungsabhängige Bindung. Sie kann als Wurzel in der Coinbase liegen. Ohne jede individuelle Voranmeldung kann eine zweite Signatur die Umleitung verhindern, aber keine frühere Wahl bescheinigen. Die Verfahren D (direkt), Z (Signatur mit Zeitbeleg) und H (Geheimnis mit Frist) sind Forschungsmodelle. [Vierseitiger PDF-Nachtrag](../07-Timestamping-Model/Independent-Registration-2026-12-14.pdf) · [Größen- und Hashprüfung](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_folgepruefung.py) · [Kalenderprüfung](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_kalenderpruefung.py)

Dieses Dokument enthält den Forschungsstand selbst. Es setzt weder Zugriff auf eine Unterhaltung noch Kenntnis der älteren Arbeiten voraus. Die Abschnitte folgen der Bearbeitung. Für die Fortsetzung zuerst den letzten Eintrag „Arbeitsstand“ lesen. Neue Erkenntnisse und Korrekturen mit Verweis auf den früheren Abschnitt anhängen. Alle Formate sind Studienentwürfe. Keines darf zur Sicherung realer Bitcoins als aktiviert vorausgesetzt werden.

## 01 | Wiederaufnahme und Ausgangsbefund

**Stand bei Wiederaufnahme.** Im Projekt wurden vorgefunden und inhaltlich ausgewertet: [Forschungsbericht vom 13.12.2026](../08-Optimization/Second-Factor-Size-2026-12-13.pdf), [Ergebnistabelle](../08-Optimization/Results-Overview-2026-12-13.pdf) und [Rechenanhang](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/pruefung.py). Die Dokumente bleiben unverändert. Zwischenextrakte der PDF-Seiten sind für eine Fortsetzung entbehrlich. Die aktuelle Studie ist ein Zusatz. Die Vorrecherche zu Konsens, Vorläufern und Signaturgrößen ist abgeschlossen. Die folgenden Einträge entwickeln und prüfen die neuen Varianten. 

### Auftrag und Sicherheitsziel

U ist ein bereits beim Empfang geschützter unspent transaction output (UTXO). Bei der Ausgabe ist U durch Transaktionskennung und Outputindex bestimmt. Betrag und Sperrskript gehören zu seinem zu prüfenden Kontext. Im Ausgangsmodell bindet U einen klassischen Schlüssel und einen unabhängigen zweiten Faktor. Eine bestätigte Autorisierung A legt sich auf U, ein höhenabhängiges Geheimnis und den gesamten Zahlungsinhalt der späteren Ausgabe C fest. C legt das Geheimnis offen und trägt die klassische Signatur. C gibt keinen Output von A aus.

1. Kann jeder Full Node die erste Offenlegung im Netz ohne eigene weitere Bestätigung bestimmen?
2. Kann die Funktion von A ohne eigene Transaktion erhalten werden? Kann auch jeder individuelle frühere Kettenbeitrag entfallen?
3. Welche Kombination verhindert Umleitung nach Offenlegung und langfristig vorbereitete Freigaben, auch bei Zensur, Wiederholungen und Reorganisationen? Zielwert möglichst unter 300 bis 500 vB für den vollständigen erfolgreichen Vorgang. Rangfolge Sicherheit, Datensparsamkeit, Implementierbarkeit, Praktikabilität. Keine externen Vertrauensstellen, keine regelmäßige Halteaktivität.

Angreifer dürfen alle klassischen Schlüssel kennen und gültige klassische Signaturen beliebig erzeugen. Sie kennen den öffentlichen Verlauf, dürfen vorab Daten einstellen, Nachrichten zurückhalten und alles lernen, was aus den freigegebenen Witness-Daten ableitbar ist. Eine Fälschung ist eine akzeptierte Ausgabe von U mit einem nie vom zweiten Faktor genehmigten Zahlungsinhalt. Identische Wiederausstrahlung ist keine Umleitung. Reaktivierung einer früher tatsächlich genehmigten Zahlung, Widerruf, Verhinderung einer Bestätigung und Reorganisation einer bereits bestätigten Zahlung werden gesondert behandelt. Ein Rückfall auf einen allein klassischen Ausgabepfad würde das Ziel aufheben. Das Modell schützt neu so empfangene UTXOs. Für bereits ungeschützte Altbestände begründet es kein rückwirkendes Eigentumsrecht.

Annahmen sind ein korrekt initialisierter zweiter Faktor mit unabhängiger Entropie, ausreichend sichere Hash- und Signaturverfahren gegen beschränkte Quantenangreifer einschließlich Vorberechnung, kanonische Daten, intakte Basiskette und tatsächlich aktivierte, von validierenden Nodes durchgesetzte neue Regeln. Privater Seed und unveröffentlichte zukünftige Werte sind keine offenbarten Witness-Daten. Ein ursprünglich frei gewähltes Geheimnis vorzeitig zu verraten ist im Zeitmodell ein eigener Fehlerfall.

**Nachweisstufen.** „Folgerung“ kennzeichnet einen logischen Satz im angegebenen Modell oder exakte Arithmetik. „Bedingt“ bezeichnet eine Reduktion auf ausdrücklich genannte Annahmen. „Entwurf“ kennzeichnet eine konstruierte Regel und „offen“ eine unbewiesene Eigenschaft. Ein ausgeführter Test belegt nur die geprüften Fälle. Ein Standard für ein Einzelverfahren ist kein Beweis für seine Einbettung in Bitcoin.

### Rekonstruktion des Vorstands vom 13. Dezember

- Das alte 32-Byte-Programm verwendet einen aus 64 Byte rekonstruierten ECDSA-Schlüssel, also ein eigenes Signaturformat. Direkt ergibt SLH-DSA-SHAKE-256s mit 64 B öffentlichem Schlüssel und 29.792 B Signatur im alten Format 7.619 vB. SQIsign V mit 169 + 406 B ergibt dort 299 vB. Beide Werte gelten für einen Input und zwei 34-Byte-Ausgabeskripte.
- Das damalige Zeitmodell nummeriert ab H0 global 32.768 Epochen à 288 Blöcke mit 72 Blöcken Abstand. Die rückwärts erzeugte Kette endet in einer Reservebindung. Die Reserve wird erst nach ca. 179,4 Jahren ab H0 bei 10 min/Block aktiv. Der kurze Witness enthält 64 B klassische Signatur und 32 B Kettenglied. Eine Ortsangabe steckt in nSequence. C kostet 162 vB. Mit angehängtem 32-B-Wert oder OP_RETURN entstehen 170 bzw. 205 vB **marginal**, 316 vB mit eigener klassisch finanzierter A und Wechselgeld. Bei 8.192 Paaren à 64 B je Block und 648 Blöcken entstehen 324 MiB Rohpuffer.
- Für den alten Gruppenhash müssen alle angemeldeten Zahlungen gemeinsam und geordnet in demselben Block erscheinen. Verlust eines Teilnehmers blockiert die Gruppe. Eine verborgene Wurzel mit individuellen Mitgliedschaftsbeweisen erlaubt Einzelzahlungen. Die neue Studie prüft diesen Tausch gegen größere Witness-Daten, eine sofort verfügbare Reserve, explizite BIP-340-Schlüssel und alternative Wege ohne A.
- In der alten Fassung waren die vollständige Reduktion für viele Nutzer und adaptive Offenlegungen, die Sicherheit über Reorganisationen und die exakten Aktivierungsregeln offen. Frühere Größen werden nicht ungeprüft auf neue Formate übertragen.

## 02 | Frage 1 isoliert: Was ist beobachtbar?

**Folgerung 1 (Ununterscheidbarkeit).** Ein nachsynchronisierender Validator erhält die kanonische Historie H einschließlich aller verpflichtenden Block- und Witness-Daten. Sei D(E) der Zeitpunkt, zu dem im realen Ablauf E ein erster fremder Peer s empfängt. In E₀ wird s erstmals mit C bekannt. In E₁ hat ein Peer s vorher per unbestätigter Nachricht erhalten, diese verworfen und nichts davon in einem Block hinterlassen. Die späteren Blöcke können bytegleich sein, also H(E₀) = H(E₁), aber D(E₀) ≠ D(E₁). Für jede deterministische Funktion f gilt f(H(E₀)) = f(H(E₁)). Auch das einzelne Bit „vor A schon bekannt?“ ist damit nicht rekonstruierbar. Der Beweis benötigt weder Quantenhardware noch eine Reorganisation. Er gilt auch, wenn in beiden Welten eine identische A bestätigt wird. Die bloße Existenz einer Zusatztransaktion beweist kein vorheriges Nichtwissen.

Lokale Uhren, Mempool-Reihenfolge, Fee-Ersetzungen und Minerbeobachtungen sind keine verpflichtenden Eingangsdaten aller Prüfer. Eine signierte Empfangsquittung belegt allenfalls eine Behauptung des Signierers. Kein Teilnehmer kann beweisen, dass kein anderer früher informiert war. Ein aus der besten Kette entfernter Block kann ebenfalls unwiderruflich Wissen verbreitet haben. [Bitcoin Core, Mempool-Verhalten](https://github.com/bitcoin/bitcoin/blob/master/doc/policy/mempool-design.md) und [BIP 141, Block- und Witness-Bindung](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki) liefern den technischen Kontext.

**Kleinste semantische Lockerung.** Definiere „erste Offenlegung“ als erstes *explizit spezifiziertes* Offenlegungsobjekt auf dem gerade geprüften Zweig, lexikografisch nach Höhe, Transaktions- und Elementindex. Vollständiges Wiederabspielen der Blöcke bestimmt dieses Minimum. Die erste gültige C kann selbst das Objekt sein. Bei nur einem erfolgreichen Spend pro U ist das weitgehend identisch mit der UTXO-Regel. Ein Merkle-Inklusionsbeweis belegt allein kein früheres Nichtvorkommen. Beliebige codierte, geteilte oder verschlüsselte Darstellungen von Wissen fallen aus dem Prädikat. Für allgemeine Rückfragen braucht man Scans, einen aus den Blöcken abgeleiteten Index oder authentisierte Vollständigkeitsbeweise. Eine Reorganisation macht das kanonische Minimum rückgängig.

**Zielrelevanz.** Ein Beobachter kann s aus einer nie bestätigten C kennen. Ein bloßes Mindestalter d einer A scheitert, wenn derselbe Wert weiterhin verwendbar ist. Nach dem Leak wird eine abweichende Anmeldung in Höhe h' bestätigt, ab h'+d ist die Altersprüfung erfüllt, während C noch fehlen kann. Das gilt auch bei rollierenden Fristen, die jeder neuen Anmeldung einen eigenen Start erlauben. Die ursprüngliche Absicht muss bereits exklusiv durchgesetzt werden oder die Menge noch zulässiger Anmeldungen für genau dieses Geheimnis muss vor der Offenlegung endgültig feststehen. Alternativ darf der Witness keine übertragbare Autorisierungsfähigkeit enthalten.

**Arbeitsstand 01.** Der Netzwerkbeweis ist abgeschlossen. Zu bearbeiten sind die genaue Reichweite des Wegfalls von A, Konstruktionen und ihre Rechen- und Sicherheitsprüfung. Die Recherche identifizierte insbesondere Fawkescoin, Sundial, DropKick, BIP 115, BIP 141, BIP 360, SHRINCS, NIST FIPS 204/205 und SQIsign v3.0. Quellen und Abgrenzung folgen bei den jeweiligen Befunden.

## 03 | Frage 2 isoliert: Welche Bedeutung von A kann entfallen?

Eine eigene, bezahlte Bitcoin-Transaktion, eine von einer einzelnen Zahlung abhängige Information in einem früheren Block und ein kryptografischer Faktor sind drei verschiedene Dinge. Zur Präzisierung dienen vier Tests.

| Eigenschaft | Geforderter Beleg |
|---|---|
| I – Integrität | Kein Unbefugter kann nach Beobachtung aller Ausgabedaten eine andere Zahlung akzeptieren lassen. |
| F – Frische | Ein vollständiger Nachweis für eine ferne spätere Periode soll nicht beliebig früh vorbereitbar oder unbegrenzt aufbewahrbar sein. |
| Z – Zeitliche Vorfestlegung | Ein bestimmter früherer Teil der geprüften Kette bindet bereits an die später eingelöste Zahlungsabsicht. Der Abstand zur Ausgabe ist prüfbar. |
| O – Offenlegung | Das Netz hat den Wert tatsächlich zum ersten Mal zu einem bestimmten Zeitpunkt erfahren. |

O scheitert nach Abschnitt 02. I ist auch ohne Z möglich. F kann durch Bezug auf bereits erzeugte Blöcke und eine Ablaufregel angenähert werden. Z verlangt einen früheren bindenden Sachverhalt für die konkret gewählte Zahlung. Keine dieser Aussagen garantiert die Bestätigung einer Transaktion gegen permanente Zensur.

### Zwei bedingte Grenzen

**Folgerung 2 (übertragbares Geheimnis).** Sei S der komplette öffentliche Validierungszustand ohne vorherige Bindung an die Wahl zwischen zwei Zahlungen m und m'. Nach Offenlegung besitze der Beobachter sämtliche Eingaben, die ein ehrlicher Ersteller bei gleichem S zum Autorisieren beider noch zulässigen Zahlungen benötigt. Lässt sich die ehrliche Erzeugungsprozedur für m' mit diesen Daten effizient ausführen, gilt ihre Korrektheit auch für den Beobachter. Die Umleitung gelingt mit der Erfolgswahrscheinlichkeit der ehrlichen Prozedur, sofern m' vor m aufgenommen wird. Eine lokale Auswahl „zuerst gesehen“ ändert S nicht. Das ist eine Aussage über Reproduzierbarkeit, keine allgemeine Unmöglichkeit kurzer Signaturen. Ein nicht offengelegter Signierschlüssel, ein unveränderlicher früherer Zahlungsbezug oder eine von Anfang an beschränkte Empfängermenge entziehen dem Satz je eine Voraussetzung.

**Folgerung 3 (Zeitbeleg).** Fixiere die Historie bis t, einschließlich U. Wählt der Berechtigte m erst nach t frei und ist der Präfix vollständig unabhängig von dieser Wahl, kann ein Prädikat nur auf diesem Präfix keine bestimmte frühere Auswahl bescheinigen. Gilt dies auch für nachgereichte Beweise? Kann ein Berechtigter nach t mit unveränderten Fähigkeiten für jede von zwei Zahlungen einen akzeptierten Beweis einer Bindung bis t produzieren, so ist die behauptete exklusive Bindung widerlegt. Ein gewöhnlicher Blockhash liefert eine gemeinsame Herausforderung. Ihm fehlt die Rückrichtung von der Zahlung in den früheren Block. Ein Nachweis später in C kann eine frühere Festlegung öffnen, wenn eine solche schon besteht. Eine Sammelwurzel zählt als solche, auch wenn sie je Nutzer weniger als ein Byte beansprucht.

Die Grenze betrifft **öffentliche, kettengestützte Vorfestlegung** mit frei später wählbaren Zahlungen und ohne erzwungenen privaten Zustandsverlust. Sie ist kein Unmöglichkeitssatz für beliebige zeitabhängige Kryptografie. Beweise sequenzieller Arbeit setzen für eine Umrechnung in Bitcoin-Höhen eine Geschwindigkeits- und Blockzeitannahme voraus. Sie beweisen nicht, dass die Zahlung zu einem früheren Zeitpunkt in Bitcoin registriert war. Sichere Löschung auf einem Gerät ist für nachsynchronisierende Nodes nicht feststellbar. Ein schon in U fest gebundener Zahlungstyp ist ein Sonderfall.

### Wo eine Autorisierung tatsächlich Platz findet

| Träger | Zusätzliche Daten im Beispiel | Aussage und Kostenrisiko |
|---|---|---|
| Coinbase, hinter dem maßgeblichen BIP-141-Witness-Commitment | 4 B Kennung + 40 B Wurzel, 44 Basisbyte | Gleiche Skriptlängenpräfixbreite bei 38 auf 82 B. Kein zusätzlicher Input oder Output. Miner muss die Wurzel einfügen. Neue Konsensbedeutung erforderlich. |
| Eigener OP_RETURN-Output in einer bereits existierenden Transaktion | 8 + 1 + 1 + 1 + 4 + 40 = 55 Basisbyte | Bei unveränderter Breite des Outputzählers. Kein Zugriff auf den Finanzierungsoutput nötig. Der Träger kann auch eine Coinbase sein. |
| Anhang an einem zulässigen Witness | z.B. 40 B + Kennung, Längen und ggf. Annex-Präfix | Mit Gewichtsfaktor eins. BIP 341 erkennt einen Annex. Standard-Relay, Signaturbindung des Trägers und neue historische Auswertungsregel gesondert klären. |
| Aus expliziten Daten deterministisch berechnete Blockwurzel | Bytes aller Records + Beweise in C, kein gesondertes Wurzelfeld | Alle Blätter aus Blockdaten wiederherstellbar. Tauscht zusätzlichen Blockscan gegen kleine Historie. |
| Bestehender 32-B-Witness-Reservewert | Platz für 32 B, keine 40 B | Für künftige Konsenserweiterungen reserviert. Keine private freie Datenablage. Nur als koordinierte neue Regel mit Kompositionskonzept erwägen. |
| Merkle-Root des Blockheaders, UTXO-Set, Mempool | kein freier Datenspeicher | Header bindet schon Transaktionen. Ein UTXO-Index kann deterministisch erfasste Blockdaten zusammenfassen. Kein Index erzeugt eine fehlende Autorisierung. Mempool bleibt lokal. |
| Ausgabe von A als zusätzliches Ticket | mindestens 41 Basisbyte für den zusätzlichen nativen Input zuzüglich Witness, vorheriges Ticket und dessen Träger | Liefert eine Bestätigungshöhe, koppelt die Zahlungen und erzeugt bei Ausfällen potenziell zurückbleibende UTXOs. Für die Vorgabe entbehrlich. |

[BIP 141, Commitment structure und Extensible commitment structure](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki) bestimmt die höchste passende Outputposition, den 38-B-Präfix, den 32-B-Reservewert und die Nutzung des Zusatzraums für künftige Softforks. Der Vorschlag verwendet den Zusatzraum **erst mit einer neuen Konsensregel**. Wenn ein Block noch kein Witness-Commitment hat, gilt die marginale 44-B-Annahme nicht. Für die vorgeschlagene Trägerregel zählt nur ein Block mit gültigem BIP-141-Commitment. Ansonsten gibt es in ihm keinen Anker. [BIP 341](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki) beschreibt Annex und Taproot-Key-Path. Ein klassischer Key-Path zu U selbst wäre auch bei absichtlich unbekanntem internem Schlüssel im Bedrohungsmodell ungeeignet.

### Vorläufer und verworfene Abkürzungen

- [Bonneau und Miller, Fawkescoin, §§ 3–4](https://jbonneau.com/doc/BM14-SPW-fawkescoin.pdf) behandeln Vorfestlegung, Offenlegung, Zensur und mehrere Versuche. [Lifted FawkesCoin, § 5.2](https://eprint.iacr.org/2023/362.pdf) behandelt auch die Aggregation von Commitments. Das sind Vorläufer, kein Neuheitsanspruch.
- [Dryja, 28.05.2025](https://groups.google.com/g/bitcoindev/c/LpWOcXMcvk8/m/DjaiWnViAQAJ) trennt den ersten beliebigen Eintrag vom ersten gültigen. Eine übertragbare Variante würde offen prüfbare Kandidaten wie (Kennung, Digest, Prüfwert mit s) in Kettenreihenfolge erfassen und erst mit s die früheste gültige Wahl bestimmen. Fremde ungültige Einträge dürfen U nicht blockieren. Alle relevanten Kandidaten müssen verfügbar sein. Eine verborgene Wurzel mit einem einzelnen Pfad garantiert diese Vollständigkeit nicht. Bei dauerhaft nicht ausführbarer erster Wahl entsteht ein Bindungsproblem, das eine sichere Erneuerungsregel erfordert.
- [DropKick, Abschnitt Censorship](https://conduition.io/bitcoin/dropkick/) diskutiert ökonomische Zensurgrenzen bei einer Rettung alter Outputs. Eine Gebühr oder geschätzte Zensurdauer genügt für den hier verlangten Schutz bei nie bestätigter C nicht.
- [Sundial, Diskussionsentwurf von Yacine Alloul](https://github.com/yacinealloul/bips/blob/sundial/bip-sundial.md) ist besonders nah. Er verwendet abgeschlossene Epochen, 40-B-Records, kurze Ketten und einen zustandsbehafteten Ersatzpfad. Der Normalweg verwendet keine klassische Signatur. Die Spezifikation nennt 1.023 Epochen ohne Gebührenleiter und beschreibt eigene noch nicht unabhängig geprüfte Beweisentwürfe. Ihre Zahlen und Beweisansprüche lassen sich nicht auf die hier untersuchten Varianten übertragen.
- Eine Hashbedingung H(s) zusammen mit klassischer Signatur scheitert an Folgerung 2. H(s || m) in C ohne vorher festgelegten Sollwert ist frei neu berechenbar. Ein bloßer früherer Hash des Zahlungsinhalts ohne unabhängige Berechtigungsprüfung erlaubt Anmeldungen durch den Besitzer des kompromittierten Schlüssels. Freie Vorratsanmeldungen mit Platzhaltern oder später wählbarem SIGHASH sind auszuschließen.
- Bitcoin-spezifische Experimente mit heutigen Skriptmitteln existieren. [PQSB-Segwit, Versuch mit 105 Commitments](https://delvingbitcoin.org/t/practical-quantum-safe-bitcoin/3228) berichtet schon ohne die neue Zeitregel ca. 1.139 bis 1.140 vB ohne Nonce-Output und Einmalbeschränkungen. [BIP 360, P2MR](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki) ist ein Entwurf, der den exponierten Schlüsselpfad vermeidet. Allein garantiert er keine sichere Freigabe bei sofort kompromittierter klassischer Signatur.

**Arbeitsstand 02.** Eine eigenständige Transaktion A ist entbehrlich. Für Z bleibt die zahlungsabhängige frühere Bindung logisch notwendig. Für I und eine eingeschränkte Form von F kann sie vollständig entfallen. Nächster Schritt ist der Vergleich konkreter Witness-Formate unter identischen Annahmen.

## 04 | Gemeinsames Datenmodell für die neuen Entwürfe

**Profilwahl.** Ein neues natives Witness-Programm enthält 40 Byte. Das Skript misst 42 B, der vollständige Output 51 B. Dies nutzt die obere Programmgrenze von [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki), je Output 8 B mehr als P2TR. Es ist eine Wahl für zusätzliche Hashreserve. Eine 32-B-Sensitivität folgt separat. Als klassische Prüfung dient [BIP 340](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki) mit x-only-Schlüssel P von 32 B und 64-B-Signatur σ. Der Modus einschließlich exaktem Parametersatz wird durch einen festen Bytecode m bestimmt und in U mitgebunden. Ein Wechsel zu einem schwächeren Algorithmus durch eine bloße Witness-Auswahl ist ausgeschlossen. Keine freien Skriptzweige. Die einzige später erläuterte Ausnahme hat zwei explizit gemeinsam festgelegte Zweige.

Für den ersten Konsensprototyp gilt **genau ein Input**, natives Programm, leere scriptSig, Version 2, nSequence = 0xffffffff, nLockTime = 0. Die Zahl der Outputs ist positiv. Die Beispiele enthalten Zahlung und Wechselgeld von je 42 B Skript. Diese Einschränkung vereinfacht Prüfung und Kalkulation, begrenzt aber die Nutzung für Konsolidierungen. Ein späterer Mehrinputmodus braucht je Input einen eigenen Nachweis mit gemeinsamem Transaktionsdigest. Es gibt keine auswählbaren SIGHASH-Ausnahmen, keinen optionalen Annex in C und kein klassisches Notausgaberecht.

### Kanonische Kodierung

Die folgenden Funktionsnamen sind voneinander getrennte Domänen. Modellnotation in den Formeln: u16, u32 und u64 sind Little Endian. Ein einzelnes Byte heißt u8. J(t, …) und H(t, …) berechnen SHAKE256 mit 64 bzw. 40 B Ausgabe. Das Präfix besteht aus ASCII QD2, einem Byte Ausgabelänge, einem Byte Länge des ASCII-Tags und dem Tag. Jedes Datenargument erhält ein eigenes minimales CompactSize-Längenfeld. Ein Hashname mit mehreren Argumenten bezeichnet diese Reihenfolge. Für BIP 340 kann dieselbe Syntax mit 32 B Ausgabe und eigenem Tag benutzt werden. Ein konkretes BIP müsste die Codes und Testvektoren endgültig festschreiben.

~~~text
G     = Genesis-Blockhash in Bitcoin-Drahtreihenfolge
T     = vollständige Basisserialisierung von C ohne Marker, Flag, Witness
V     = ausgegebener TxOut (Betrag u64, CompactSize, Skript)
e     = globaler Periodenindex aus der aktuell geprüften Blockhöhe
B_e   = Hash des Vorfahren auf Höhe 128 e - 1
M     = J("intent", G, u8(m), u64(e), B_e, T, V, u32(0))
z_ec  = Hash32("classic", M)
z_pq  = J("second", M)
~~~

T enthält den Outpoint, die Reihenfolge aller Ausgaben, Beträge, Sperrskripte, Wechselgeld, Version, Sequenz und Locktime. Mit V ist die Gebühr festgelegt. V enthält die Programmfestlegung selbst. Der zusätzliche Nullindex bereitet eine ausdrückliche Inputzuordnung vor. Der Witness selbst ist aus dem Digest herausgenommen, damit keine Selbstreferenz entsteht. Veränderungen reiner Transportdaten, etwa eine andere gültige klassische Signatur über dasselbe M oder ein Pfad zu einer zweiten identischen Registrierung, erzeugen keine andere Zahlung. Die Kette bestimmt die Höhe, daher sind e und B_e keine mitzusendenden Witness-Felder. Ein optionaler Ankerort steht ausschließlich im Witness.

### Kalender, Frische und Vorrat

Die Konstanten 128 und 72 sind Rechenbeispiele ohne Empfehlung eines sicheren Bestätigungswertes. Nur ganze Perioden nach Aktivierung mit e ≥ 1 zählen. U muss spätestens in Block 128 e − 1 bestätigt sein. Dies begrenzt frühe Anmeldungen für noch nicht empfangene Outputs und erfordert gegebenenfalls das Warten bis zur nächsten Periode. Die Kalendergrenzen hängen **nicht vom veränderlichen Bestätigungsblock von U** ab.

- Direktmodus D und Reserve R. Zulässige Höhe h in [128e, 128e + 128). Die Wallet signiert unter Bezug auf B_e. Ein späterer Block derselben Periode kann dieselben Bytes aufnehmen. Ab der nächsten Periode ist eine neue Freigabe erforderlich.
- Modi mit Zeitbeleg. Anmeldeperiode [128e, b), b = 128(e+1). Dann 72 Blöcke Abstand. Auszahlung in [b+72, b+200). Bei der Prüfung e = floor((h−72)/128) − 1. Der Anker muss in **dieser** Anmeldeperiode liegen. Letzte zulässige Ankerhöhe b−1. Erste C-Höhe b+72. Die Wallet sendet eine geheime Öffnung frühestens bei selbst geprüfter Spitze b+71. Bei früherem Abfluss greift der Schutz des Zeitmodells nicht.
- Ein früherer Blockhash erschwert gewöhnliches Vorsignieren weit im Voraus, soweit der spätere kanonische Hash unbekannt ist. Miner können eigene Kandidaten früher kennen und beeinflussen. Es gibt keinen Beweis für Wanduhrzeit, menschliche Anwesenheit oder Ausschluss jeglicher Vorarbeit. Eine vom Berechtigten wirklich signierte Zahlung bleibt im vorgesehenen Fenster wirksam. [BIP 115](https://github.com/bitcoin/bips/blob/master/bip-0115.mediawiki) ist ein historischer, geschlossener Vorschlag zur Blockhashbindung. Die hier beschriebene Ablaufregel ist neu zu implementieren.

## 05 | Drei Wege und eine eingeschränkte Sonderlösung

### D – Direkt, ohne individuelle Vorgeschichte nach dem Empfang

Mit unabhängig erzeugtem PQ-Schlüsselpaar (q,Q) und klassischem Paar (p,P) gilt

~~~text
U.program = H("direct", u8(m), P, Q)
Witness   = [ u8(m) || P || σ || Q || τ ]
Verify340(P, z_ec, σ) AND VerifyPQ(Q, z_pq, τ)
~~~

Der Node prüft die exakte Länge und Kodierung, die U-Bindung, den aktuellen Kalender und beide Signaturen. Das zweite Gerät muss T und V selbst prüfen. Es gibt keinen offengelegten, zur Signatur anderer Zahlungen brauchbaren Geheimwert. Für die SLH-Referenz ist die reine Variante mit festem leerem Kontext auf z_pq gemeint. Bei anderen Verfahren sind externe Nachrichten- und Kontextformate je Modus fest zu vereinbaren.

**Bedingte Reduktion.** Akzeptiert ein Node ein nie genehmigtes m' im Sinn eines anderen Zahlungsinhalts, kann bei geänderter Schlüssel- oder Modusöffnung eine alternative Öffnung der ehrlichen U-Festlegung vorliegen. Bei unveränderten Schlüsseln muss ein anderer Inhalt denselben signierten Digest erzeugen oder es liegt eine gültige neue PQ-Signatur vor. Somit ist die Fälschungswahrscheinlichkeit höchstens die Summe der entsprechenden Ereigniswahrscheinlichkeiten, sofern Parser, Zweig und Signaturabfragen konsistent modelliert sind. Erforderlich ist Unfälschbarkeit gegen adaptive Nachrichtenwahl mit klassischem Zugang zum Signierer und quantenfähigem Angreifer. Starke Unfälschbarkeit für dieselbe Nachricht ist für das Zahlungsziel entbehrlich. Der klassische Schlüssel trägt im postulierten Schadensfall keine Sicherheit bei. Eine Reorganisation macht aus einer Signatur über M keine Signatur über M'. Sie kann dieselbe Zahlung zurücksetzen oder reaktivieren. D erfüllt I und bedingt F. D belegt kein Z.

### Z – Die Signatur selbst vorab binden

Eigenständige Kombination für das gleichzeitige Erreichen von I und Z. Die Wallet erzeugt τ wie bei D für die spätere C-Periode des Anmeldeindex e. U verwendet die Domäne "timed" und den entsprechenden Modus. Vorab wird nur L = H("signed-leaf", M, Q, τ) als Blatt an einen Blockersteller oder beliebigen Bündler weitergegeben. Der Block bindet eine Wurzel nach Abschnitt 06. C enthält den Witness von D mit zusätzlichem Ankerort und Pfad. Der Node verlangt **gleichzeitig** beide Signaturen und den früheren Einschluss von L. Eine reine Direktfreigabe desselben U ist ausgeschlossen.

Der Inhalt von L ist vorab exakt festgelegt. Die persönliche Zweitfaktorsignatur übernimmt die Rolle des später öffentlich prüfbaren, auf genau eine Zahlung beschränkten Belegs. Bei randomisierten Signaturen muss die Wallet die tatsächlich gebundene τ aufbewahren. Eine neue Signatur derselben Zahlung kann einen anderen Hash ergeben. Die Signatur selbst muss keine Geheimfunktion nach der Bestätigung erfüllen. Eine Umleitung nach Veröffentlichung erfordert weiterhin einen Bruch der Direktbedingungen. Selbst wenn ein Anker durch eine tiefe Reorganisation ausgetauscht wird, braucht eine neue Zahlung eine gültige zweite Signatur. Auf der neuen Kette ist jeweils der neue zeitliche Nachweis erforderlich. Dies garantiert keine absolute Unveränderlichkeit der ursprünglichen Registrierungszeit. Die Anmeldung bindet eine Zahlung spätestens in ihrem Block, sie beweist keine erste Kenntnis.

**Bewertung.** Eine eigenständige Transaktion A entfällt. Das frühere Blatt bleibt eine individuelle, wenn auch aggregierbare Bindung. Vollständige zeitliche Funktion im Sinn Z, ohne den offenbarten Wert als übertragbaren Schlüssel zu verwenden. Der Schutz I ist auch dann kryptografisch begründet, wenn die zeitliche Annahme ausfällt. Die neue zeitliche Pflicht kostet Wartezeit und schafft ein zusätzliches Zensurziel. Wer nur I und F braucht, erhält durch Warten keine verbesserte Reduktion gegenüber D.

### H – Wechselnde Geheimnisse, feste Fristen und kein Signaturaufwand für PQ im kurzen Pfad

Der Entwurf dieses dritten Weges folgt in Abschnitt 07. Er hält am offenbarten Geheimnis fest. Als Sicherheitspreis kommt die Annahme eines hinreichend stabilen abgeschlossenen Präfixes hinzu. Deshalb ist H keine gleichwertige Abkürzung zu D oder Z bei beliebig tiefen Reorganisationen.

### Sonderfall – Zahlung schon im Empfangsprogramm eingeschränkt

U kann einen Merkle-Baum von vorbestimmten Ausgabevorlagen und je Vorlage einen unabhängigen Hashlock binden. Bei C werden Vorlage, zugehöriges Geheimnis und Pfad gegen U geprüft. Für den später erst entstehenden Outpoint verwendet die Vorlage einen festen Platzhalter „genau dieser Input“. Ein erneutes Einsetzen in eine andere Vorlage scheitert unter der Bindungsannahme. Ohne diesen Platzhalter droht ein Zirkelschluss über die Transaktionskennung. Bei einem direkt in U gebundenen einzigen Outputplan reichen beispielhaft m, P, σ und 40 B Öffnung, wenn der Prüfer die Vorlage aus T und dem Betrag extrahiert und U ohne Selbstbezug überprüft. Bei mehreren Wahlmöglichkeiten beweist U nur die frühere Menge. Die Auswahl ist nicht früher exklusiv bestimmt. Der Verlust freier Empfänger-, Gebühren- und Wechselgeldwahl und die fehlende Frische eines einmal offenbarten Dauerplans sprechen gegen diesen Weg als allgemeine Wallet.

**Arbeitsstand 03.** Formate D und Z sowie die Kalendersemantik stehen fest. Ausstehend sind konkrete Baumregeln, der zeitgebundene H-Pfad, Kosten, Tests und abschließende Abgrenzung.

## 06 | Verbindlicher Nachtrag zum Untersuchungsrahmen, 14.12.2026

**Ab hier sind Reorganisationen auf ausdrückliche Vorgabe ausgeklammert.** Für alle weiteren Aussagen ist die bestätigte Historie monoton wachsend. Der frühe Forschungsstand bleibt zur Nachvollziehbarkeit unverändert. Alle früheren Teilbewertungen zu diesem nun ausgenommenen Fall werden für die Ergebnisentscheidung außer Betracht gelassen. Die Unterbrechung hatte die drei parallelen Vorrecherchen nach Eingang ihrer wesentlichen Befunde beendet. Die bis dahin gesicherten Erkenntnisse stehen in 01–05. Es braucht keinen erneuten Recherchestart.

**Korrektur zu Abschnitt 04.** K = 0 ersetzt für die Hauptrechnung 72. Mit P₀ = 128 Blöcken und b = 128(e+1) gilt A in [128e,b), C in [b,b+128). C bestimmt e = floor(h/128) − 1. Sobald die Wallet Block b−1 selbst vollständig validiert und den Einschluss geprüft hat, darf sie öffnen. Derselbe Block für A und C reicht nicht. D bleibt bei e = floor(h/128). Der Zeitabstand kostet keine Bytes. Bei Aufnahme von A auf der ersten bis letzten Periodenhöhe liegen 128 bis 1 Blockhöhen bis zur ersten zulässigen C dazwischen, bei Gleichverteilung im Mittel 64,5. Dies ist keine Zusage gleichverteilter oder überhaupt erfolgreicher Aufnahme. Eine reine Mindestwartefrist ohne Schlusszeit bleibt unsicher, weil Zensur weiterhin zugelassen ist.

**Erstes neues Prüfergebnis.** Der volle Baum mit 16.384 Segmenten zu 1.024 Werten wurde lokal mit öffentlichen Testdaten berechnet. Die Hash- und Pfadtests liefen durch. Die ersten 40 B Wurzel in Hex sind `289d4b089ae14b6ba91c894ac23b78ad6ecc9085efa2bd76465e2c70db28b1e298a61ac5dc861cfd`. Der gesamte Hashprüflauf einschließlich Testfällen dauerte bei diesem Durchlauf 11,669 Sekunden mit Python 3.12.16. Der Hashteil hat keine Abhängigkeit von K. Der folgende Rechenanhang verwendet für die Fristprüfung den jetzt maßgeblichen Wert null.

**Arbeitsstand 04.** Die zeitliche Sicherheitsbedingung ist nun eine rein diskrete Ordnung zwischen einer abgeschlossenen Menge früherer Einträge und dem frühesten erlaubten Abfluss des Geheimnisses. Die Wallet-Freigabe bleibt eine echte Zusatzvoraussetzung. Als neue Optimierung wird eine mit Empfang beginnende, wartungsfreie Schnellphase mit dauerhafter Reserve gegen die volle Kalenderabdeckung verglichen.

## 07 | Gemeinsames Lösungspotenzial und vollständige Baumregeln

### Blockaufnahme für H und Z

Ein Miner übernimmt eine 40-B-Wurzel. Ein Bündler ist optional und erhält nur die bereits berechneten Blattwerte. Im modellierten Format gilt ein exakt 82 B langes maßgebliches BIP-141-Commitment-Skript von 38 B Standardpräfix einschließlich Commitment, danach eine vor Aktivierung zu koordinierende 4-B-Kennung und 40 B Wurzel. Kein passendes Feld bedeutet „kein Eintrag“. Ein fehlender Eintrag macht den Block nicht ungültig. Die Wurzel selbst ist durch die Coinbase und damit den Block gebunden. Es wird kein eigenes Headerfeld eingeführt. Alle Nutzer können direkt an Blockersteller senden. Eine externe Instanz braucht weder Zeit noch Berechtigung zu bescheinigen.

Der Bündler bildet einen geordneten binären Baum der Tiefe d von 0 bis 10. Fehlende Plätze kann er mit beliebigen, zweckmäßig markierten Füllwerten ausfüllen. Die Zahl echter Blätter wird nicht behauptet. Jeder öffnet genau seinen belegten Platz. Volle Blöcke von 1.024 Nutzern sind eine Obergrenze des Beispiels. Ein Node erhält

~~~text
locator = u8(r) || u16(i) || sibling_0 || ... || sibling_(d-1)
h_A     = 128 e + r                 0 <= r < 128, 0 <= i < 2^d
v_0     = L
v_(k+1) = H("batch", u8(k), links, rechts)
W       = H("seal", u8(d), v_d)
~~~

Die Geschwister sind je 40 B lang, vom Blatt aufwärts. Bit k von i entscheidet über die Seite des eigenen Knotens, 0 steht für links. d ergibt sich aus der verbleibenden Witness-Länge, die ein Vielfaches von 40 sein muss. W muss dem Eintrag bei h_A entsprechen. Bei d = 0 sind i = 0 und keine Geschwister zulässig. Tiefenbindung, getrennte Blatt- und Knotentags sowie die Index- und Längengrenzen verhindern strukturelle Mehrdeutigkeit. Der Modus muss die Länge des Signaturteils eindeutig definieren. Für variable Signaturverfahren wäre in Z eine kanonische Selbstabgrenzung erforderlich. Die konkrete Z-Kalkulation verwendet feste SQIsign-Längen.

**Verfügbarkeit.** Vor der Preisgabe von x oder der Herausgabe von C holt die Wallet alle Geschwister, rekonstruiert W und vergleicht den tatsächlichen Blockeintrag. Der Bündler kann den Pfad verweigern und den Versuch vereiteln. Eine allein veröffentlichte Wurzel reicht nicht, um einen verlorenen Pfad zurückzugewinnen. Nach C enthält deren Witness alles für die Prüfung durch Dritte. Anders als bei einer gemeinsamen Vollständigkeitsprüfung müssen andere Zahlungen des Bündels weder erscheinen noch gleichzeitig bestätigt werden.

### H im Detail

**Erzeugung.** Drei unabhängige Quellen sind klassischer Schlüssel P, geheime 40-B-Zufallsquelle z für die Zeitwerte und ein dauerhaftes stateless Schlüsselpaar (q,Q) für SLH-DSA-SHAKE-256s. Pro U ein frischer Satz. Die volle Variante nutzt feste globale e von 1 bis 2²⁴−1. Index null bleibt ungenutzt. Das Beispiel orientiert sich an einem 31-Bit-Höhenbereich wie [Coin.nHeight in Bitcoin Core](https://github.com/bitcoin/bitcoin/blob/master/src/coins.h). Die letzte nutzbare Anmeldung muss noch ein C-Fenster innerhalb des betrachteten Höhenraums besitzen. Bei h < 2³¹ ist e für C höchstens 2²⁴−2. Das ist eine gewählte Reichweite, keine mathematische Unendlichkeit.

~~~text
j = floor(e / 1024)                 r_s = e mod 1024
x[j,1024] = H("tail", z, P, u32(j))
x[j,t-1]  = H("step", P, u32(j), u16(t), x[j,t])
leaf_j    = H("segment", P, u32(j), x[j,0])
R         = Wurzel über 2^14 solche Blätter, Tag "branch" statt "batch"
F         = H("backup", Q)
U.program = H("hybrid", P, R, F)
x         = x[j,r_s+1]
L         = H("secret-leaf", M, x)
~~~

Für R gelten dieselbe Links-Rechts-Regel und derselbe Ebenenzähler wie im Bündel, ohne abschließenden "seal"-Hash, da die Tiefe konstant ist. Der Wallet-Seed z wird nie veröffentlicht. Die Prüfer erhalten ein Element

~~~text
m || P || σ || x || F || 14 Geschwister zu R || locator
~~~

Die Prüfung leitet j und r_s aus dem Kalender ab. Sie wendet exakt r_s+1 Schritte abwärts an, berechnet das Segmentblatt, öffnet R, vergleicht U, prüft die klassische Signatur über z_ec und verifiziert den Eintrag zu L. Es gibt keinen freien Index für ältere, schon bekannte Werte. Die kurze Ausgabe benutzt keine PQ-Signatur als zeitlichen Schutz. Jeder gültige Nachweis erfordert einen in U authentisierten Wert und den passenden älteren Anker.

**Reserve.** Von Beginn an hat derselbe U einen zweiten, ebenfalls zweifachen Weg. Im Direktkalender öffnet der Witness m || P || σ || R || Q || τ die gleiche Programmgleichung mit F = H("backup", Q). Er verlangt eine frische SLH-Signatur über z_pq und die klassische Prüfung. Der Modus in M unterscheidet die beiden Pfade. R ist öffentlich berechenbar aus einer korrekten kurzen Öffnung und verrät unter den Annahmen keine zukünftigen Geheimnisse. Die Reserve legt z nicht offen und kann nicht allein klassisch benutzt werden. Sie löst Verlust eines Bündelpfads, späte Ausgabe und Trägerausfall, sofern Q, q und R bzw. dessen Rekonstruktionsdaten samt klassischem Schlüssel verfügbar sind. Der schwächste zulässige Pfad bestimmt weiterhin die Sicherheit.

**Kurze Variante H₅.** Verwende als Index a = e − (floor(h_U/128)+1) für das erste volle Anmeldefenster nach Bestätigung von U, 0 ≤ a < 65.536, und teile a durch 2.048 statt 1.024. Der globale e und B_e bleiben im Zahlungsdigest. Die Wurzel hat 32 Segmente mit Tiefe 5 und 2.048 Schritten. Eine eigene Programm-Domäne "hybrid-short" und eigene Moduscodes für beide Zweige verhindern Umdeutungen. Der Index der Reservenachricht bleibt der globale Direktindex. Der kurze Weg reicht über 8.388.608 Blockhöhen, bei zehn Minuten im Mittel rund 159,5 Jahre ab der ersten vollen Periode. Danach bleibt die von Anfang an verfügbare, größere Reserve ohne periodische Handlung. Wegen der zusätzlichen 8 B je Programm gegenüber P2TR muss auch die Empfangsseite ausgewiesen werden.

### Fallbeweis und Grenzen des H-Pfads

1. **Vor dem Abfluss.** Eine vorher angelegte fremde Anmeldung für ein nicht genehmigtes M' müsste sich später als gültige Öffnung zu einem noch unbekannten x erweisen. Hierfür werden Unvorhersagbarkeit der getaggten geheimen Eingaben unter adaptiven Offenlegungen, Zielbindung der Wurzeln und Sicherheit gegen Vorberechnung über viele Nutzer benötigt. Einwegigkeit einer beliebigen Hashfunktion allein genügt nicht. Das U-Programm muss insbesondere alternative öffentliche Schlüssel und Pfade ausschließen.
2. **Ab dem Abfluss.** Für alle zählenden Anker gilt h_A < b. Hat die Wallet b−1 vollständig geprüft, kann danach kein neuer für dieses e zugelassener Block entstehen. Kennt der Beobachter x, kann er ein anderes L' berechnen. Er braucht nun einen schon passenden, vorher festgelegten Baum oder eine alternative Öffnung einer festen Wurzel. Der Beweis setzt weder das Erscheinen von C im Mempool eines bestimmten Nodes noch eine Bestätigung von C voraus.
3. **Bei Ablauf.** Ab h = b+128 ist der alte Nachweis ungültig. Das nächste Geheimnis ist ein nicht offengelegtes Urbild oder entstammt einem neuen Segment. Das bekannte x führt nur in Richtung früherer, bereits geschlossener Anmeldefenster. Der Eigentümer muss bei einem neuen Versuch den frischen Index nutzen. Die Reserve bleibt unabhängig.
4. **Wallet-Gegenbeispiele.** Gibt ein Gerät x vor der letzten zulässigen Anmeldung heraus, gilt Schritt 2 nicht. Bewilligt es mehrere verschiedene Blätter für dasselbe U und e, sind bei Offenlegung von x alle bestätigten, bekannten Varianten ausführbar. Das gilt auch für eine zweite Gebührenvariante, die nie als C versandt wurde. Die Wallet darf pro U und e nur eine endgültige Absicht an einen Bündler geben. Bei unsicherem Backupstand eine unbenutzte spätere Periode abwarten. Durch eine spätere Offenlegung dürfen frühere Freigaben nicht mehr aktuell sein. Bei aufeinanderfolgenden, disjunkten C-Fenstern geschieht dies automatisch, sofern nicht vor der eigenen Frist geöffnet wird.
5. **Status.** Die zeitliche Mengenaussage unter dem Rahmen aus 06 ist eine Folgerung. Sicherheit der konkreten Hashverkettung einschließlich der vielen Wurzeln, frei gewählten Bündlerknoten, unbekannten Öffnungen und eines Quanten-Zufallsorakels ist eine zu beweisende Hypothese. Eine Fehlerabschätzung muss sowohl die Wahrscheinlichkeit vorbereiteter Treffer als auch alternative Öffnungen und Schlüsselverluste berücksichtigen.

**Arbeitsstand 05.** Die Konstruktionen sind spezifiziert. Die Prüfroutine für die Vollwurzel liegt vor. Es folgen der Vergleich einschließlich vollständiger Bytebilanz, Prüflasten und Modelltests sowie eine Bewertung anhand der Prioritäten.

## 08 | Ressourcenbilanz pro erfolgreicher Ausgabe

### Maßstab und Prüfverfahren

Gezählt werden zunächst **alle Daten der vollständigen C** und dann die für sie zusätzlich notwendigen früheren Blockdaten. Die ständig ohnehin erzeugte Coinbase ist keine weitere Zahlung des Eigentümers. Ihre vom Verfahren verursachte Vergrößerung wird vollständig gezählt und nur in ausdrücklich ausgewiesenen Gruppen geteilt. Ein eigener Finanzierer wird separat voll ausgewiesen. Für Erhalt von U fällt ein früherer Output an, den es auch ohne diese Schutzart gegeben hätte. Er wird zusätzlich bilanziert, ohne ihn beim späteren Ausgeben erneut als Inputdaten zu fingieren. Größen sind keine sat/vB-Gebührenangebote.

[BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki), [BIP 144](https://github.com/bitcoin/bips/blob/master/bip-0144.mediawiki) und die [Bitcoin-Transaktionsreferenz](https://developer.bitcoin.org/reference/transactions.html) ergeben für die Studienkodierung

~~~text
Basis B = 4 + 1 + (36 + 1 + 4) + 1 + 2·(8 + 1 + 42) + 4 = 153 B
Witnessanteil E = 2 Marker/Flag + 1 Elementzahl + CompactSize(p) + p
p_D = 1 + 32 + 64 + |Q| + |τ|
p_Z = p_D + 3 + 40d
p_H = 1 + 32 + 64 + 40 + 40 + 40s + 3 + 40d
p_R = 1 + 32 + 64 + 40 + 64 + 29.792
Rohbytes = B + E       WU = 4B + E       vB = ceil(WU / 4)
~~~

Hier ist s die Tiefe des Segmentbaums, d die des Bündels. Für die großen Elemente dieser Tabelle ist die Längenkodierung drei Byte breit. Es gibt je Input genau ein gepacktes Element. P2TR als Referenz hat einen 64-B-Witnessinhalt, E = 68 und bei zwei 34-B-Skripten B = 137. Gesamt 205 B, 616 WU, 154 vB. Ein P2TR-Input mit denselben zwei 42-B-Ausgaben wie die Studie kostet 170 vB. Die Differenz von 16 vB trennt den Einfluss der Zielskripte vom Autorisierungsaufwand.

### D für verschiedene Signaturalgorithmen

| Verfahren | Q + τ in B | Rohbytes C | WU | vB | Mehr-vB zu 154 |
|---|---:|---:|---:|---:|---:|
| SQIsign I | 83 + 200 | 539 | 998 | 250 | 96 |
| SQIsign III | 129 + 306 | 691 | 1.150 | 288 | 134 |
| SQIsign V | 169 + 406 | 831 | 1.290 | 323 | 169 |
| SHRINCS Minimum | 48 + 548 | 852 | 1.311 | 328 | 174 |
| SHRINCS BXMSS Tiefe 8 | 48 + 660 | 964 | 1.423 | 356 | 202 |
| SHRINCS BXMSS Tiefe 16 | 48 + 789 | 1.093 | 1.552 | 388 | 234 |
| SHRINCS Zustand, Maximum | 48 + 4.619 | 4.923 | 5.382 | 1.346 | 1.192 |
| SHRINCS ohne Zustand | 48 + 5.777 | 6.081 | 6.540 | 1.635 | 1.481 |
| ML-DSA-44 | 1.312 + 2.420 | 3.988 | 4.447 | 1.112 | 958 |
| SLH-DSA-SHAKE-128s | 32 + 7.856 | 8.144 | 8.603 | 2.151 | 1.997 |
| SLH-DSA-SHAKE-256s | 64 + 29.792 | 30.112 | 30.571 | 7.643 | 7.489 |
| H-Reserve mit R und SLH-256s | 64 + 29.792 sowie R | 30.152 | 30.611 | 7.653 | 7.499 |

Unterschied zur 299-vB-Schätzung des Vorgängerberichts bei SQIsign V: +16 Basisbytes für größere Zielprogramme und +33 Witnessbytes für Schlüssel und Modus ergeben +97 WU. Aus 1.193 WU würde sich 299 vB ergeben, tatsächlich ist der alte Wert aus 137·4 + 64 + 169 + 406 + 6 = 1.193 WU hergeleitet. Neu 1.290 WU und 323 vB. Die bei D auf 32 B verkürzten Zielprogramme ergäben 307 vB. Bei der einzelnen festen Vorlage aus 05 sind 137 Inhaltsbytes und 141 Witnessbytes ausreichend, rechnerisch 189 vB. Ihre erheblich eingeschränkte Zahlungswahl macht sie zu einem Sonderfall.

### Verfahren mit früherem Eintrag

Werte für eine schon bestehende BIP-141-Coinbase mit 44 B zusätzlichem Feld, d = 0. Die letzten Spalten zählen den **gesamten zusätzlichen Eintrag**. Werte je erfolgreicher Ausgabe mit genau einem solchen Eintrag, ohne anderweitige Sondergebühr.

| Modell | C in B | C in WU | C in vB | gesamt B | gesamt WU | gesamt vB | Mehr-vB zu 154 |
|---|---:|---:|---:|---:|---:|---:|---:|
| H₅ | 539 | 998 | 250 | 583 | 1.174 | **294** | 140 |
| H₁₄ | 899 | 1.358 | 340 | 943 | 1.534 | **384** | 230 |
| Z mit SQIsign I | 542 | 1.001 | 251 | 586 | 1.177 | **295** | 141 |
| Z mit SQIsign III | 694 | 1.153 | 289 | 738 | 1.329 | **333** | 179 |
| Z mit SQIsign V | 834 | 1.293 | 324 | 878 | 1.469 | **368** | 214 |

**Korrektur aus der Modellprüfung.** Eine erste Gegenrechnung hatte 341 und 251 vB nur für C bei H₁₄ und H₅ angenommen. Die endgültige Kodierung benutzt ein Byte für den Blockoffset und zwei für den Platz, insgesamt drei. Der frühere Größenansatz mit voller Vier-Byte-Höhe plus zwei Byte Platz war drei Byte länger. Die explizite Serialisierung und zweite Handrechnung ergeben 340 und 250 vB. Im Prüfprogramm sind die vollständigen Tupel fixiert. Der alte Projektbericht enthält diese neuen Varianten nicht.

**Programm und Eingangsbilanz.** Der geschützte Output U belegt 51 B oder 204 WU anstelle von 43 B oder 172 WU. Gegen P2TR entstehen +8 B dauerhafter logischer Skriptdaten je offenem U, bei einer Million 8 MB, ohne DB-Overhead. Bei H₅ betragen C plus Einzelanker plus der gesamte frühere U-Output 345 vB, beziehungsweise 302 vB, wenn dem 294-vB-Ausgabevorgang nur die Mehrkosten des Empfangs zugerechnet werden. Der vollständige Senderteil der Empfangstransaktion hängt von ihren sonstigen Inputs und Outputs ab. Ein Output weniger bei C spart im hier gezählten Schema 51 vB. Ein vollständiges 32-B-Profil mit kleineren Knoten, kleineren Zielen und 36-B-Anker ergäbe H₅ 256 vB, H₁₄ 328 vB und Z-V 344 vB. Es hat eine andere Hashreserve.

**Wird erst ein Coinbase-Witness-Commitment benötigt**, ergibt der 82-B-Skriptoutput 8 + 1 + 82 = 91 Basisbyte. Bei bislang witnessloser Coinbase kommen Marker und Flag sowie ein Stack mit einem 32-B-Element hinzu, also 36 Witnessbytes. Unter gleichbleibender Zählerbreite sind das 400 WU oder 100 vB für die neu geschaffene Infrastruktur statt 44. H₅ läge dann bei 350 vB. Alternativ kann ein neu definierter separater OP_RETURN-Output in dieser Coinbase 55 vB zusätzlich beanspruchen. Das ist eine eigene Trägerregel. Jede Änderung über eine CompactSize-Schwelle ist gesondert zu zählen.

**Fremde Finanzierung.** Ein bereits bestehender nicht zur Coinbase gehörender Träger mit zusätzlichem markiertem 40-B-Output kostet bei unveränderter Zählerbreite 55 vB zusätzlich. Für mehrere mögliche Outputs pro Block müsste der Ort erweitert oder genau ein kanonischer Treffer definiert werden. Im Zahlenbeispiel zählt nur der erste markierte Output. Das schafft Verdrängungsrisiko. Bei einer nur dafür erstellten P2TR-Transaktion mit einem Wechselgeldoutput und dem markierten Output fallen 217 B, 664 WU, 166 vB an. Zusammen mit H₅ sind das 416 vB. Dieser Gebühreninput selbst ist bei kompromittierter Klassik nicht geschützt. Mit eigener D-V-Finanzierung und einem 42-B-Wechselgeldskript sind es 835 B, 1.306 WU, 327 vB plus 250 vB, insgesamt 577 vB. Ein D-V-Träger ändert den Kostenvorteil wesentlich. Keine dieser Varianten setzt voraus, dass C den Träger ausgibt.

## 09 | Bündelung, Durchsatz und Langzeitkosten

Pro zusätzlicher Pfadstufe wachsen die Witness-Daten um 40 B, also 10 vB. Bei n erfolgreich eingelösten Blättern aus einer Wurzel gilt für H₅ als Umlage mit üblicher Einzelrundung von C

~~~text
vB pro Zahlung = 250 + 10d + 44/n        1 <= n <= 2^d
~~~

| Tiefe d | Plätze | C allein | pro Nutzer bei voller Einlösung | nur eine Einlösung |
|---:|---:|---:|---:|---:|
| 0 | 1 | 250 | 294 | 294 |
| 1 | 2 | 260 | 282 | 304 |
| 2 | 4 | 270 | **281** | 314 |
| 3 | 8 | 280 | 285,5 | 324 |
| 6 | 64 | 310 | 310,6875 | 354 |
| 10 | 1.024 | 350 | 350,043 | 394 |

Der Schritt von d auf d+1 kostet bei vollem Baum zusätzlich 10 − 22/2^d vB. Ab d = 2 ist er positiv. Bei diesem Format sind Vierergruppen für die Bytezahl optimal. Ein großer Baum steigert den Durchsatz des Aufnahmefeldes, kann aber die Kosten pro Einlösung erhöhen. H₁₄ hat jeweils +90 vB, Z-V +74 vB. Bei d = 10 und voller Zuordnung der 44 B zu einer einzelnen Zahlung resultieren 484 bzw. 468 vB. Aus einer einzigen Wurzel mit d = 0 sind im Mittel höchstens 1 Anmeldung pro Block und mit d = 10 höchstens 1.024 möglich. Diese Durchsatzgrenze ist vom Platz für C zu unterscheiden.

### Erweiterung mit mehreren kleinen Wurzeln

Als zusätzliche Hypothese kann der Träger 1 bis 128 Wurzeln enthalten. Ein anderer 4-B-Tag signalisiert das Format. Die Anzahl l folgt aus der exakten Skriptlänge 42 + 40l. Der Locator bekommt ein weiteres Byte für die Wurzelposition, zu prüfen gegen l. Das vergrößert H₅-C um 1 WU, ohne in diesem Beispiel die vB-Rundung zu ändern. Ab l = 6 kostet die Skriptlängenkodierung zwei weitere Basisbytes. Bei 128 Wurzeln mit Vierergruppen sind es 512 Plätze und 5.126 Basisbyte je bestücktem Block. C kostet 620 B, 1.079 WU und 270 vB. Pro erfolgreicher Zahlung sind es bei Vollauslastung 270 + 5.126/512 = **280,01171875 vB** nach Einzelrundung. Das ist kein garantierter Preis für einen einzelnen Nutzer. Bei Addition der ungerundeten Gewichte ergeben sich 279,76171875 Gewichtsvierteile je Zahlung. Eine Begrenzung der Summe aller Plätze pro Block ist anzuraten. Viele registrierte Blätter können schon wegen der Kosten von C nicht alle ausgegeben werden.

### Zensur, Betrieb und Speicher

- Bei fehlender Bestätigung des Ankers nie öffnen. Bei bestätigtem Anker ohne Pfad ebenso. Bei offen gelegter, dauerhaft unbestätigter C darf nur dieselbe Zahlung im laufenden Fenster erneut verbreitet werden. Für eine neue Zahlung in einer späteren Periode neue Bindung und neue Freigabe erstellen. Die frühere Wahl darf bis zu ihrem Ablauf noch eintreten. Eine Anmeldung für die nächste Periode kann schon vor Ablauf der aktuellen entstehen. Wer die frühere Zahlung unbedingt ausschließen muss, wartet den Ablauf vor einer neuen verbindlichen Anweisung ab.
- Eigene Gebührenerhöhungen verändern M. Eine Kindtransaktion zur Gebührenanhebung benötigt eine ausgebbare Ausgabe und zusätzliche Bytes. Ihre Verfügbarkeit ist keine Modellannahme. Ohne Bestätigung werden für verworfene C keine Blockchainbytes verbraucht. Übertragungs-, Speicherkosten und bereits bestätigte Registrierungen fallen dennoch an. Für n bestätigte Einzelanker und nur eine bestätigte H₅-C entstehen 250 + 44n vB, z.B. 338 für n = 2 und 514 für n = 6. Die Grenze 500 gilt damit nicht über beliebig viele Versuche. Kein Verfahren erzwingt Aufnahme unter unbegrenzter Zensur.
- Der optionale Bündler sieht den Anmeldezeitpunkt und potenziell Netzmetadaten. Bei C ist die Verbindung zum früheren Eintrag öffentlich. Die Blätter vorab preiszugeben erfordert keinen vertrauenswürdigen Zeitdienst. Ein gebührenfreier Anker ist keine zugesicherte Dienstleistung. Ein eigener Bitcoin-intrinsischer Anreiz für fremde Miner ohne zusätzliche Zahlung oder Paket ist offen. Freiwillige Teilnahme genügt für Sicherheit, für Verfügbarkeit muss ein Miner die Daten tatsächlich aufnehmen.
- Für Z/H reicht ein nach Höhe adressierter Ring mit 256 × 40 = 10.240 B Nutzdaten für eine Wurzel pro Block plus Präsenzinformation, Zähler und Verwaltungsdaten. Beim Vektor maximal 1.310.720 B Nutzdaten. Dieselben Daten sind bei vollständiger Validierung aus den letzten beiden Perioden rekonstruierbar. Der Node extrahiert die Einträge bei der Blockverarbeitung, bevor er Blockdaten verwirft. Ein Snapshot müsste den Puffer nachvollziehbar rekonstruieren oder durch Hintergrundvalidierung absichern. Ein Index aller alten Anmeldungen, eine Mempool-Historie und ein Nachweis über fehlende frühere Blätter entfallen. Im Hauptmodell mit festem Kettenverlauf sind keine älteren Einträge zur Ausgabeprüfung nötig.
- D benötigt keinen solchen Ring. Für alle Verfahren ist B_e aus dem geprüften Headerverlauf verfügbar. Bei 52.596 Blöcken pro Modelljahr und durchgehend einem Anker pro Block kommen für die Anker 2.314.224 B im Archiv hinzu. C wächst zusätzlich gemäß Tabellen. Für unberührte Guthaben entsteht kein periodischer Dateneintrag.

**Arbeitsstand 06.** Die Größen- und Fenstertests sind erfolgreich gelaufen. Die Berechnungen trennen den Vollpreis eines Eintrags von seinen Gruppenanteilen. Noch offen im Arbeitsablauf sind Nachweisgrenzen der konkreten Verfahren, Implementierungskosten und die zusammengeführte Entscheidung.

## 10 | Kryptografische und operative Bewertung

### Was die Ziffern zur Sicherheit aussagen

- **SLH-DSA.** [NIST FIPS 205, Tabelle 2 sowie Algorithmen 22 und 24](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.205.pdf) liefert die Größen und die reine Signaturprüfung. SLH-DSA-SHAKE-256s ist die zustandslose, hashbasierte Referenz dieser Studie. Standardisierung erleichtert unabhängige Prüfung und Implementierungsvergleich. Sie garantiert weder einen Bitcoin-Konsens noch einen bestimmten Gesamtsicherheitswert des umgebenden 40-B-Programms. [NIST FIPS 204, Tabelle 2](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf) liefert den Vergleich für ML-DSA. Die standardisierten Beispiele überschreiten hier alle den Zielkorridor.
- **SQIsign.** Die [Autorenangaben zu Version 3.0 vom 01.09.2026](https://sqisign.org/) liefern die drei Größenpaare und die veröffentlichten Zykluszahlen. [NIST IR 8610](https://csrc.nist.gov/pubs/ir/8610/final) führt SQIsign als Kandidat der dritten Evaluierungsrunde. Die kleinen Werte beruhen auf einer eigenen Isogenieannahme. Ein mathematischer Bruch oder Implementierungsfehler dieser Annahme ließe bei D und kompromittierter Klassik keinen weiteren Schutz. Ein größerer Parametersatz behebt keinen grundlegenden Verfahrensbruch. Die Wahl V als kompakte Vergleichsvariante ist eine Forschungsentscheidung, keine Sicherheitsfreigabe.
- **SHRINCS.** [Spezifikation, Performance und Signaturformat](https://github.com/SHRINCS/shrincs-bip/blob/main/SHRINCS.md), [Einreichung als Entwurf](https://github.com/bitcoin/bips/pull/2407) und [laufende Analyse](https://github.com/SHRINCS/Security-Analysis) sind getrennt zu bewerten. Der Entwurf nennt als Ziel Kategorie 1 und die eigene Einordnung 128 klassische bzw. 64 Quantenbits. Die zustandsabhängige Länge für Blatttiefe t ist 531 + 16t + ceil(min(t,64)/8) B. Der Grundteil umfasst 1 Modus-/Höhenbyte, 16 B Randomizer und 514 B WOTS+C. Ein balancierter Baum mit Tiefe 8 bzw. 16 bietet 256 bzw. 65.536 Blätter. Der zustandslose Teil benutzt eigene Parameter außerhalb der standardisierten FIPS-205-Sätze.
- **Zustand.** Ein UTXO kann viele Male *signiert* werden, obwohl nur eine Ausgabe dauerhaft erfolgreich ist. Einmalblätter müssen vor Herausgabe atomar reserviert werden, auch bei verworfenen Nachrichten, Geräteabsturz, Konkurrenz zweier Geräte und Gebührenänderung. Bei unklarem Wiederherstellungsstand nur die zustandslose Komponente verwenden. Ein bereits mehrfach benutztes Blatt kann dadurch nicht rückwirkend abgesichert werden. Ein rein zustandsabhängiger Einmalpfad ohne Reserve erfüllt die Wiederholungsanforderung nicht zuverlässig.
- **Hashannahmen.** Der [SHAKE-Standard FIPS 202](https://csrc.nist.gov/pubs/fips/202/final) definiert die Funktion. Für ein idealisiertes n-Bit-Ziel liegt die generische Quantensuche in der Größenordnung 2^(n/2), für beliebige Kollisionen zufälliger Funktionen bei 2^(n/3), siehe [Zalka](https://arxiv.org/abs/quant-ph/9711070) und [Zhandry](https://arxiv.org/abs/1312.1027). Bei 320 Bit ergeben sich als illustrative Exponenten 160 und ca. 106,7. Für 256 Bit sind es 128 und ca. 85,3. Dies sind Abfragegrößen unter Idealannahmen. Der Fund einer beliebigen Kollision bedeutet keinen erfolgreichen Austausch einer vorgegebenen U-Wurzel. Eine generische freie 128-Bit-Quantenkollisionsreserve erfordert im selben Modell 384 Bit. Sie wird hier für den äußeren Hash nicht behauptet. Viele Ziele, Speicher, die konkrete Funktion, iterative Ketten, die Block- und Transaktionsbindung von Bitcoin und die Zahl der Signaturen müssen separat analysiert werden.

### Validierung und Speicherarbeit

H₅ erzeugt pro Adresse 65.536 Kettenschritte + 32 Endwerte + 32 Blätter + 31 Innenknoten, zusammen 65.631 Hashaufrufe vor F und U. H₁₄ benötigt 16.777.216 + 16.384 + 16.384 + 16.383 = 16.826.367 Aufrufe. Die Erstellung kann mit logarithmischem Zwischenstapel erfolgen. Wer alle Baumknoten für schnelle Pfade speichert, braucht für H₅ 63·40 = 2.520 B, für H₁₄ 32.767·40 = 1.310.680 B. Ableitung aus dem Backup ist möglich. Der Backup-Aufwand muss auch klassische Schlüssel, z, Reserve und exakten Modus abdecken.

Für eine H-Prüfung fallen zusätzlich zu Transaktionsdigest, klassischem Digest und Schnorrprüfung pro Input t Kettenschritte, 1 Segmenthash, s innere Segmentknoten, 1 U-Bindung, 1 Geheimnisblatt, d Bündelknoten und 1 Abschluss an. Die Obergrenzen sind 2.048 + 5 + d + 4 bzw. 1.024 + 14 + d + 4 SHAKE-Aufrufe, höchstens 2.067 bzw. 1.052 bei d = 10. Das sind keine gleich teuren CPU-Operationen. Bei H₅ mit d = 0 liegt die grobe Gewichtsgrenze bei 4.008 Zwei-Output-C pro Block, vor Coinbase und sonstigen Daten. Ein solcher Rechenansatz allein überschätzt die tatsächlich verfügbaren passenden Anker. Im Einzelwurzelformat mit d = 0 gibt es für eine bestimmte C-Periode nur 128 zugehörige Einzelanker. Tiefere Bäume und der Vektor verändern die Grenze. Das Blockbudget muss stets auch Ein-Output-C, andere Modi und ungültige Einlieferungen berücksichtigen.

Bei D-V erlaubt das Gewicht des gerechneten Zwei-Output-Profils rein rechnerisch 3.100 Prüfungen je 4 Mio. WU. Die SQIsign-Autoren nennen für eine optimierte Raptor-Lake-Implementierung 12,1 / 31,5 / 77,6 Mio. Zyklen für I / III / V. Multipliziert mit den Gewichtsobergrenzen des jeweiligen Profils ergeben sich 48,5 / 109,6 / 240,6 Milliarden Zyklen. Für V entspräche das idealisiert ungefähr 80 CPU-Sekunden auf einem einzelnen 3-GHz-Kern, ohne die restliche Blockprüfung. Auf Cortex-A76 nennt die Quelle für V 337,5 Mio. Zyklen pro Verifikation. Reale Laufzeiten, Parallelisierung und ungünstige ungültige Eingaben sind damit nicht gemessen. Der SHRINCS-Entwurf nennt bei 32-B-Nachricht und leerem Kontext 255 bis 509 SHA-256-Kompressionsaufrufe mit Zustand bzw. 467 bis 2.792 ohne. Unsere Signaturnachricht ist 64 B lang. Die Quellenzahlen sind Vergleichswerte, kein Messwert für dieses Profil. Für die SLH-Reserve liegt die reine Größenobergrenze im Modell bei 130 Zahlungen je Block.

**Protokolländerungen.**

1. Nach gemeinsamem Aktivierungsverfahren eine noch zuzuteilende native Witness-Version und Programmlänge definieren. Eine restriktivere Prüfung bisher uninterpretierter Witness-Programme ist grundsätzlich als Softfork entwerfbar. Bestehende Nodes ohne Upgrade setzen die neue Schutzregel nicht durch. Keine Verwendung vor Aktivierung. [BIP 350](https://github.com/bitcoin/bips/blob/master/bip-0350.mediawiki) beschreibt Bech32m, [Bitcoin Core Interpreter](https://github.com/bitcoin/bitcoin/blob/master/src/script/interpreter.cpp) die Behandlung unbekannter Witness-Versionen. Die neuen großen Einzelelemente sind durch den neuen Typ direkt zu parsen. Sie lassen sich nicht mit beliebigen heutigen Script-Push-Regeln voraussetzen.
2. Modus, exakte Längen, Algorithmusparameter, Punkt-/Schlüsselprüfung, Domänen, Serialisierung, Aktivierungsgrenzen, ausgenommene Altprogramme und Überlaufverhalten festlegen. Jede erlaubte Kombination eigenständig prüfen. Kein „unbekannter Algorithmus gilt als Erfolg“ für einen aktiven Modus. Ungeschützte Hüllen wie alternative P2SH-Pfade sind auszuschließen.
3. D benötigt den Vorfahren für die Frischeprüfung und eine Ablaufregel. Z/H brauchen zusätzlich die Coinbase-Auswertung, Ringpuffer und Merkle-Beweise. Das Programm hat im Studienschema keinen frei programmierten Skriptpfad. Dadurch bleiben die Ausgaben einer Transaktion ohne Bezug auf Witness-ID oder eigenen Blockhash signierbar. Der Node verwendet die bereits vorliegenden Vorfahren des jeweiligen Kandidatenblocks.
4. Eine positive Cacheentscheidung nur nach wtxid darf den Periodenwechsel nicht überleben. Prüfer müssen die Zeit- und Einschlussbedingung separat je Block kontrollieren und den impliziten Digestkontext im Cache berücksichtigen. Mempool-Aufnahme gegen die nächste Höhe prüfen, abgelaufene Einträge und abhängige Pakete aktualisieren. Die [Core-Standardness-Policy](https://github.com/bitcoin/bitcoin/blob/master/src/policy/policy.cpp) behandelt etwa Taproot-Annexe derzeit gesondert als nicht standardmäßig weiterleitbar. Konsensänderung, Relay und Mining-Software sind getrennte Arbeiten.
5. Gewicht allein ist kein ausreichendes CPU-Limit. Vor aufwendiger Verifikation Längen, Indizes, Zeitfenster und Kostenbudget prüfen. Pro Algorithmus deterministische, konservative Prüfeinheiten und Maxima pro Block festlegen. Ungültige Mempool-Nachrichten separat begrenzen. Eine konkrete Zahl ohne Messungen auf Referenzhardware wäre unbegründet. Zusätzlich nötig sind Wallet-/Hardware-Unterstützung, Adressformate, PSBT-Daten, Übergabe der Geschwister und ein offenes Protokoll zum Einreichen der Blattwerte.

## 11 | Prüfprotokoll und Reproduzierbarkeit

Die [neue Prüfroutine](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_folgepruefung.py) und der [gespeicherte vollständige Lauf](../../02-Technical-Research/10-Benchmarks/Results/Followup-Results-2026-12-14.txt) sind getrennt von den Vorarbeiten. In einer POSIX-Shell aus dem Projektordner genügt Python ab 3.9 mit Standardbibliothek und aktivierten Assertions.

~~~sh
python3 output/qday_folgepruefung.py --voll
~~~

Ohne Option ersetzt der schnelle Lauf unbenutzte H₁₄-Blätter durch Testwerte. Dadurch unterscheiden sich R, U, M, L und W10 vom vollständigen Lauf. Die folgende Übersicht bezieht sich auf den abgeschlossenen Volltest. Synthetische Kennungen, ein Null-Genesisfeld und Platzhalter für die Signaturen sind bewusst keine Bitcoin-Testnetztransaktionen.

| Geprüft | Ergebnis und Aussagebereich |
|---|---|
| Anker- und Ausgabefenster | 268.320 Kombinationen aus acht ausgewählten Perioden einschließlich der Grenzen und jeweils benachbarter Höhen. Kein akzeptierter Anker nach Schluss. |
| Konkretes Gegenbeispiel | e = 7.813, U in 1.000.000. A in 1.000.064 bis 1.000.191. C in 1.000.192 bis 1.000.319. Nach dem Leak wäre ein Eintrag in 1.000.192 bei Mindestalter sechs ab 1.000.198 reif. Der feste Kalender lehnt ihn für e ab. Bei vorzeitigem Leak vor Block 1.000.191 wäre noch ein gültiger Platz offen. |
| Kurzer Lebenszyklus | Alle 65.536 Indizes für vier Beispiel-Empfangshöhen inklusive letztem gültigem C-Block, erstem ungültigem Index und weiter verfügbarem Direktkalender. Kurze Segmentgrenzen und Domänentrennung geprüft. |
| Voller Baum | 16.384 Segmente und 1.024 Schritte je Segment berechnet. Prüfung ausgewählter Positionen, geänderter Geheimnisse, falscher Segmente, falscher Pfade und Ableitung eines älteren Werts. |
| Zahlungsbindung | Testweise Mutation jedes einzelnen Bytes in T und V, andere Outputreihenfolge, anderer Modus, Blockhash und Zeitraum. In diesen Fällen änderte sich der Digest. Das ist kein Kollisionsbeweis. |
| Bündel | Tiefen 0 bis 10, falscher Index, ungültige Länge, verändertes Geschwister und geänderte Nachricht. Auch der Hash eines veränderten Signaturplatzhalters änderte sich. |
| Größen | Vollständige Basis- und Witness-Serialisierung mit Platzhalterinhalt. CompactSize-Grenzen, Ankererweiterung, Sponsoren, Gewichte, Wiederholungen und Wurzelvektor. |

SHA-256 der Prüfroutine bei diesem Lauf: `f2df4b76d73bdea3bdafd3c28f12cca9bca8336775ddec5b0a4e4780ab952028`. H₅-Wurzel: `52bfa909e5cd2bc31d81964023fcc4b057e1aeb0723b656b72f3a30629ae935f850a81bd8f9cfe09`. Der Kontrollwert von H₁₄ stimmt mit Abschnitt 06 überein. Volltest des großen Hashteils 11,642 s, kurzer Teil einschließlich der Indexgrenzen 0,172 s auf der lokalen Python-Laufzeit. Zeiten schwanken. Keine Ausführung von Bitcoin Core, EC-, PQ-, Signatur-, Mining- oder vollständigen Konsensprüfungen. Kein kryptografisches Audit. Die Quelltexte und veröffentlichten Größen der externen Verfahren ersetzen keine lokale Verifikation der betreffenden Bibliotheken.

**Arbeitsstand 07.** Die angeforderten Forschungsfragen sind im Modell beantwortet und die Modellgrößen geprüft. Als nächster Teil der Dokumentation folgen die endgültige Entscheidung, die minimal nötigen Lockerungen und eine priorisierte Liste offener Arbeiten.

## 12 | Schlussbewertung im Rahmen von Abschnitt 06

### Antworten im verlangten Prüfaufbau

**Frage 1.** Für eine erstmalige Bekanntgabe im Peer-Netzwerk lautet die Antwort nein. Die zwei Abläufe aus Abschnitt 02 sind für sämtliche nachträglichen Prüfer ununterscheidbar. Das kleinste brauchbare Ersatzereignis ist die erste kanonische Aufnahme einer genau definierten Datenform, die in C selbst liegen kann. Diese Änderung beantwortet keine Frage über einen zuvor zensierten Leak. Für die Zahlungssicherheit lässt sich der Nachweis ganz weglassen, wenn die zulässigen Anker vor dem Abfluss feststehen oder die Ausgabedaten keine neue Zahlungsbefugnis vermitteln.

**Frage 2.** Für den Wegfall der *eigenständigen Transaktion* lautet die Antwort ja, unter neuen Konsensregeln. Eine in die ohnehin benötigte Coinbase aufgenommene Wurzel genügt. Die Möglichkeit, einen früheren Eintrag zu öffnen, ist die verbleibende Funktion von A. Für den Wegfall *jeder vorherigen individuellen Bindung nach dem Empfang* lautet die Antwort bei freier Zahlungswahl und striktem Beweis einer früheren Zahlungsfestlegung nein. Für den Schutz vor Umleitung und die zeitliche Eingrenzung der Verwendung lautet sie bedingt ja. D erfordert nur U, eine allgemeine Blockreferenz und die Signaturen in C. Der private zweite Signierschlüssel bleibt geheim. Wer zugleich fordert, dass nach Veröffentlichung auch die letzte zur freien Autorisierung taugliche Information vollständig öffentlich vorliegt, fällt unter Folgerung 2.

**Gemeinsame Antwort.** Verlangt der Auftrag kryptografische Integrität und einen prüfbaren zeitlichen Vorsprung für *jeden* Ausgabepfad, ist Z die klarste Referenz. Die frühere Wurzel bindet bereits an die konkrete zweite Signatur. Z ist selbst bei nicht veröffentlichter C gegen neue Zahlungsinhalte durch die unabhängige Signatur geschützt. Mit SQIsign V kommt die Studie auf 368 vB einschließlich vollständigem Einzelanker. Mit SLH-256s folgt aus 30.571 + 3 + 176 = 30.750 WU ein Wert von 7.688 vB. Die Signaturannahmen unterscheiden sich erheblich. Für ein möglichst kurzes Verfahren, das der ursprünglichen Geheimnisvorlage entspricht, ist H₅ der interessante weitere Prüfgegenstand.

### Was für alle Pfade gelten soll

| Modell | Frühere Bindung nach U | Nicht übertragbare Freigabe | Zeitnachweis auf jedem Pfad | Normalfall, 1→2 | Wesentliche verbleibende Grenze |
|---|---|---|---|---:|---|
| D mit SLH-256s | entfällt | ja, bedingt | nein | 7.643 vB | Größe |
| D mit SQIsign V | entfällt | ja, bedingt | nein | 323 vB | Kandidat und CPU-Kosten |
| Z mit SQIsign V | gebündelt möglich | ja, bedingt | ja | 368 vB | Kandidat, CPU und Mineraufnahme |
| H₅ mit direkter Reserve | nur im kurzen Pfad | nach Fristschluss bedingt | **nein** | 294 vB | sichere Öffnung, Reserve 7.653 vB |
| H₅ mit zeitgebundener Reserve | beide Pfade | nach Fristschluss bedingt | ja | 294 vB | Reserve 7.698 vB, Mineraufnahme |
| H₁₄ mit direkter Reserve | nur im kurzen Pfad | nach Fristschluss bedingt | nein | 384 vB | teurere Adresserzeugung, große Reserve |

**Ergänzung H₅ mit zeitgebundener Reserve.** Die Domäne der gemeinsamen U-Festlegung muss ab Empfang von der Variante mit direkter Reserve getrennt sein, z.B. "hybrid-short-timed". Ausschließlich die Reservenachricht erhält einen eigenen Z-Modus, ein Blatt H("signed-leaf", M, Q, τ), denselben Kalender wie die Anmeldung und zusätzlich den Locator. Der R-Wert bleibt im Witness, wie in 07. Die feste Einzelreserve kostet 30.611 + 3 + 176 = 30.790 WU bzw. 7.698 vB. Rechnerische Erweiterung ohne separaten Konsenstest. Ein Verzicht auf den Direktnotweg erhöht die Abhängigkeit von der Aufnahme früherer Anker. Die Sperre auf U macht die Wahl vorab verbindlich. Eine spätere Wallet-Einstellung allein kann sie nicht erzwingen.

**Der Aufwand ist keine prinzipielle Untergrenze.** Wer auch die Reserve kurz halten möchte, kann in einem eigenen, bereits beim Empfang festgelegten Modus eine Z-V-Reserve mit zusätzlichem 40-B-R-Wert wählen. Dann wären es 368 + 10 = 378 vB beim Einzelanker und 478 vB bei d = 10 und voller Zuordnung aller 44 B. Das fügt dem gesamten U die zusätzliche Isogenieannahme als möglichen Schwachpunkt hinzu. Bei prioritärer Sicherheit wäre das allein zum Einhalten des Richtwerts keine vertretbare automatische Herabstufung. Wird diese Annahme ohnehin akzeptiert, ist reines Z-V ohne zwei konkurrierende Pfade einfacher zu prüfen.

### Weitere Konsequenz der geänderten Zeitannahme

Die Länge 128 ist keine kryptografische Mindestdauer. Setzt man die Periodenlänge in einer eigenen, vorab fest gebundenen Variante auf 1, ist Block e der einzige Ankerblock, der freigegebene Wert gilt für C ausschließlich in e+1. Nach vollständig geprüftem Block e kann sofort geöffnet werden. Vor Ankerblock e ist der Bezug auf den Block e−1 nötig. Ein nicht erreichter nächster Block erzwingt einen neuen Versuch. H₅ würde bei 65.536 solchen Perioden nur rund 1,25 Jahre schnellen Zugriff bieten. Die Ersparnis des nun konstanten r beträgt allenfalls ein Witnessbyte. Zwischen Fensterlänge, Einlösbarkeit und Lebensdauer besteht daher ein echter Zielkonflikt. In der 128er-Variante ist frühe Einreichung und gesicherte Einlösung für Nutzer praktikabler, am Periodenende kann die Blockdifferenz ebenfalls nur eins betragen.

### Minimale Lockerungen und Empfehlung nach Priorität

1. **Sicherheit.** Den nicht beobachtbaren Netzwerkzeitpunkt als Voraussetzung streichen. Bei strengem zeitlichem Nachweis eine frühere, aggregierbare Bindung akzeptieren. Als Referenz zwei unabhängige Signaturen plus verpflichtenden Einschluss der zweiten Signatur in eine frühere Wurzel untersuchen. Ohne Anforderung Z vereinfacht sich das Verfahren zu D. Weder ein neuer Konsensvorschlag noch ein kompakter Signaturkandidat sollte ohne Prüfung zur Verwahrung eingesetzt werden.
2. **Datensparsamkeit.** H₅ erreicht im vollen erfolgreichen Einzelversuch 294 vB. Bei strenger Zeitpflicht die Reserve nach obigem Zusatz binden. Die Varianten mit vier Blättern oder mehreren Wurzeln verdienen Lasttests. Es ist kein allgemeiner Satz bewiesen, der 300 oder 500 vB als unmöglich ausweist. Keine hier geprüfte Lösung vereint Standardverfahren auf allen Wegen, höchstens 500 vB in jedem Fall, freie Zahlungswahl und den vollständigen früheren Zeitbeleg ohne jede frühere individuelle Information.
3. **Implementierbarkeit.** D mit fester, zustandsloser PQ-Prüfung ist die kleinste der beschriebenen Konsensänderungen. Für Z kommt ein kleiner historischer Puffer hinzu. H verlangt zusätzlich Ketten-, Baum- und Reserveprüfungen sowie eine sichere Wallet-Freigaberegel. Z mit früh gebundener Signatur ist für ein erstes experimentelles Konsensmodell klarer abzugrenzen als der kombinierte H-Entwurf.
4. **Praktikabilität.** Keine periodische Haltepflicht. Ausgabe setzt Zugriff auf die Schlüssel, lieferbare Beweise, hinreichende Gebühren und irgendwann Blockaufnahme voraus. Dauerhafte technische Ausgabeberechtigung ist erreichbar. Garantierte Ausführung unter unbeschränkter Zensur ist unmöglich, weil ein gültiger Block die Zahlung auslassen kann. Transaktionskosten über unbeschränkt viele fehlgeschlagene Versuche können nicht durch ein festes erfolgreiches Einzelbudget begrenzt werden.

### Anschlussarbeiten in sinnvoller Reihenfolge

1. **Sicherheitsbeweis H₅.** Spiel mit adaptiven Zahlungen, vielen ehrlichen U, beliebigen vorherigen Wurzeln und Quantenabfragen formulieren. Ziel ist eine konkrete obere Schranke für alternative Öffnungen und vorher passende Blätter. Insbesondere Kettenzusammenläufe, böswillige Geschwister, wiederverwendete Adressen, gezielte Mehrnutzerwahl und vorzeitig sichtbare Teilbeiträge behandeln. Solange diese Schranke fehlt, ist die Hashkonstruktion eine Hypothese.
2. **Unabhängige Referenzprüfung D/Z.** Bytecodes und vollständige Übergänge festschreiben, zweite Implementierung mit echten PQ- und BIP-340-Prüfungen entwickeln und anhand gemeinsamer positiver und negativer Vektoren vergleichen. Noch keine verbindlichen Versionszuweisungen. Eine FIPS-Referenz und ein kompakter Kandidat sollten getrennt verglichen werden.
3. **Validierung und Wallet.** Auf isolierter Testkette Aktivierung, Nachsynchronisation, Ablauf, Cache, Abbruch am Hardwaregerät, verlorene Pfade sowie konsistente Gebührenänderung prüfen. Haltekosten und die Kosten eines nie eingelösten Bündels getrennt erfassen. Mehrinputzahlungen sind noch nicht spezifiziert.
4. **Kapazität.** Prozessorzeit einschließlich schlechtester Signaturprüfungen, Speicher und Verifikation ungültiger Belege auf mehreren Architekturen messen. Erst danach Konsensbudget, Höchstzahl der Wurzeln, ökonomischen Anreiz und Relay-Regeln wählen. Eine unabhängige Begutachtung der Hash- und Signaturannahmen bleibt Voraussetzung für eine belastbare Verwendung.

**Arbeitsstand 08.** Inhaltlicher Abschluss des Forschungsauftrags im geänderten Rahmen. Das Journal ist die führende Fassung. Der PDF-Nachtrag fasst die Entscheidungsgrundlagen zusammen. Weitere Abschnitte sollen neue Erkenntnisse und Korrekturen samt ihrem Bezug zu diesem Stand ergänzen.

## 13 | Sicherheitsnachtrag zur Wiederverwendung einer Empfangsadresse

**Dieser Eintrag präzisiert die Empfehlung H₅ aus 12.** Bei der abschließenden Gegenprüfung wurde die in 07 verlangte Einmaligkeit der Schlüssel je U bewusst aufgehoben. Die genaue Ursache ist eine Zeitverschiebung zwischen zwei gleich adressierten UTXOs. Eine Wallet kann Dritten das erneute Senden an ein bekanntes Programm nicht grundsätzlich verbieten. Deshalb ist ein Format vorzuziehen, dessen Zeitregel diesen Fall selbst abdeckt.

### Gegenbeispiel und minimale Korrektur

Für zwei verschiedene U mit demselben H₅-Programm und Bestätigung in den Höhen 12.800 und 12.928 gilt der erste relative Slot jeweils in einer anderen Periode. Beim ersten Output endet die Anmeldung auf Höhe 13.055. Nach diesem Block darf die Wallet den Wert des ersten Slots preisgeben. Für den zweiten Output liegt das Anmeldefenster desselben Slots jedoch in 13.056 bis 13.183. Die zweite Auszahlung könnte ab 13.184 erfolgen. Obwohl der Zahlungsdigest den jeweiligen Outpoint enthält, ist die Fähigkeit zur Berechnung eines Blatts für den zweiten Output dann schon öffentlich. Die Fristgarantie des relativen Entwurfs braucht also tatsächlich die einmalige Verwendung. Dies ist ein Modellgegenbeispiel zur Sicherheitsannahme, kein Fund an einer aktivierten Bitcoin-Funktion.

**Vorzugsvariante für weitere Forschung.** Bei Adresserstellung einen festen globalen Startindex e₀ als u32 wählen und an *alle* Zweige des Programms binden. H₅ mit festem Start verwendet

~~~text
U.program = H("absolute", P, u32(e₀), R, F)
a = e − e₀                         0 <= a < 65536
(j,r_s) = divmod(a,2048)             h_U < 128e
~~~

Für eine zeitgebundene Reserve wird eine getrennte Domäne wie "absolute-timed" bereits im Programm benötigt. In beiden Witness-Arten steht e₀ in vier zusätzlichen Bytes nach P. Alle übrigen kurzen Kalender- und Öffnungsregeln bleiben bestehen. Die Bindung an e₀ wird mit dem Programmvergleich geprüft. Die Wahl der aktuellen oder nächsten vollen Periode als Start ist eine Wallet-Entscheidung. Eine viel später verwendete alte Adresse hat entsprechend weniger restliche Kurzperioden, nach dem Horizont bleibt die Reserve. Die Reserve verlangt ihrerseits einen neuen, periodengebundenen Berechtigungsnachweis. Ein direkter Reservepfad hebt weiterhin eine universelle Zeitpflicht auf.

**Folgerung.** Zwei identische Programme mit gleicher gültiger Öffnung stimmen in e₀ überein. Für einen Index a ist e = e₀ + a eindeutig, folglich sind alle seine zulässigen Anker zum selben Zeitpunkt geschlossen. Eine später entstandene UTXO kann frühere Fristen nicht neu öffnen. Zudem sind aus x ableitbare kleinere Indizes schon abgelaufen. Das beseitigt die konkrete Verschiebung unter derselben Hashannahme. Es erlaubt nicht, denselben Seed z und P absichtlich in *verschiedenen* Programmen mit abweichenden Startindizes oder anderen Kettenschemata zu recyceln. Für eine Produktionsspezifikation sollten auch Modus, e₀ und Adresskontext in die Ableitung der Segmentenden eingehen. Keine doppelte Ableitung über inkompatible Formate. Adresswiederverwendung bleibt aus Datenschutzgründen unerwünscht.

### Größen der korrigierten Variante

| Vorgang | Rohbytes C | WU von C | C in vB | frühere Daten in vB | gesamt vB |
|---|---:|---:|---:|---:|---:|
| Fester Start, Einzelanker | 543 | 1.002 | 251 | 44 | **295** |
| Fester Start, Vierergruppe voll | 623 | 1.082 | 271 | 11 anteilig | **282** |
| Direkte SLH-Reserve | 30.156 | 30.615 | 7.654 | 0 | 7.654 |
| Verpflichtender Zeitbeleg, SLH-Reserve | 30.159 | 30.618 | 7.655 | 44 | **7.699** |
| Verpflichtender Zeitbeleg, SQIsign-V-Reserve | 878 | 1.337 | 335 | 44 | 379 |

Der einzelne Vorgang im korrigierten kurzen Profil benötigt 543 + 44 = 587 B, 1.002 + 176 = 1.178 WU oder 295 vB. Sechs bestätigte Einzelanker plus nur eine erfolgreiche C kosten 515 vB. Für den Eingang von U gelten weiter 51 B. Inklusive der Mehrkosten beim Eingang gemessen an einem 43-B-Output ergeben sich 303 vB, inklusive des kompletten früheren Outputs 346 vB. Wenn alle 44 B des Ankers vollständig einer Zahlung zugerechnet werden, kostet der tiefe Pfad d = 10 noch 395 vB. Die zeitgebundene SQIsign-V-Reserve mit d = 10 würde 479 vB benötigen. Hiermit ist allein die Größenfrage für diese Alternative beantwortet. Ihre Sicherheit hängt von der zusätzlichen Signaturannahme ab.

**Erweiterte Prüfung.** [Zusatzprogramm](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_kalenderpruefung.py) mit [Laufprotokoll](../../02-Technical-Research/10-Benchmarks/Results/Calendar-Results-2026-12-14.txt). Aufruf `python3 -B output/qday_kalenderpruefung.py` aus dem Projektordner. Die vorherige Prüfroutine wird als Bibliothek verwendet. Ihre abgeschlossenen Tests werden dabei nicht erneut ausgeführt. Der Zusatztest reproduziert die Slotüberschneidung, prüft die Indexregeln über alle 65.536 Kurzperioden bei zwei Eingangshöhen, die Grenze zum Ablauf, die Bindung eines veränderten e₀ und die Größen der Reservevarianten. Alle Assertions sind durchgelaufen. Dies ist ein Zeit- und Kodierungstest mit synthetischen Daten.

**Arbeitsstand 09.** Maßgeblich für die Kurzvariante ist H₅ mit festem Start, bei universeller Zeitpflicht mit ebenfalls zeitgebundener Reserve. Die ältere 294-vB-Rechnung bleibt für ausdrücklich einzigartige Programme nachvollziehbar. Eine sichere Freigabe erfordert weiterhin die vollständig geschlossene Periode und das Ausbleiben vorzeitiger Preisgabe. Die direkte Variante D und die Signaturbindung Z bleiben unverändert.

## 14 | Arbeitsstand 10 · Abschluss und Übergabe

Der [vierseitige Nachtrag](../07-Timestamping-Model/Independent-Registration-2026-12-14.pdf) verwendet den korrigierten festen Start und wurde visuell sowie gegen neun Gewichtswerte geprüft. Die ursprünglichen PDFs und das frühere Prüfprogramm sind unverändert erhalten. Die beiden neuen Prüfprogramme und zwei Laufprotokolle sind in 11 und 13 verlinkt. Das Journal enthält sämtliche für die Fortsetzung notwendigen Definitionen. Der generische H₅-Test in 11 bleibt bewusst die ursprüngliche relative Variante, die Zusatzprüfung in 13 behandelt die Festlegung des Kalenders. Keine Quelldatei der Vorarbeit wird von den neuen Tests benötigt.

**Nächster sinnvoller Forschungsstand.** Die offene Arbeit beginnt bei den Sicherheitsreduktionen aus 12 mit der in 13 korrigierten Variante. Besonders zu prüfen ist eine über alle Ableitungsdomänen eindeutig getrennte Schlüsselerzeugung unter Mehrnutzerbedingungen. Anschließend die echte zweite Signatur in D und Z einschließlich negativer Testvektoren, Ressourcenlimit und Konsensintegration umsetzen. Derzeit sind weder ein aktivierbarer BIP noch ein geprüfter Wallet- oder Bitcoin-Core-Patch vorhanden. Sämtliche modellierten Antworten, Kosten und Einschränkungen gelten im Rahmen aus 06.

## 15 | Ergänzungsauftrag SHRINCS vom 15. Dezember 2026

**Arbeitsstand 11 · Abgrenzung.** Fortsetzung von 01–14. Ab hier hat das Modell mit einem Wechsel alle **drei Blöcke**, historischer OP_RETURN-Bindung und eigenständiger A als Ausweichträger Vorrang. Die Zeitannahme aus 06 bleibt bestehen. Die frühere 128-Block-Kalkulation mit Coinbase-Eintrag ist Vergleich, keine Vorgabe für die neue Rechnung. Zu prüfen sind ein Mindesthorizont von 100 Jahren, volle reguläre Ausgabe inklusive A bis 500 vB, unabhängige Geräte und Wiederherstellung sowie ein jederzeit verfügbarer, eigenständig quantenresistenter Reservepfad. Die eigenständige A und der Reservepfad sind unterschiedliche Ausweichmöglichkeiten. Die 500-vB-Ausnahme gilt nur für den Reservepfad.

Die früheren Berichte und die Ergebnisse aus 13 bleiben erhalten. Besonders relevant ist ein einheitlicher, vorab gebundener Kalenderbeginn für jede wiederverwendbare Adresse. Bei der Modellzeit von 600 Sekunden je Block ergibt ein Jahr mit 365,25 Tagen 52.596 Blöcke, also 17.532 Drei-Block-Perioden. 100 Jahre entsprechen 1.753.200 Perioden. 2²¹ Perioden wären 6.291.456 Blöcke bzw. rund 119,62 Modelljahre. Dieses Zeitmaß ist keine Garantie für eine Anzahl realer Kalendertage. Die weiteren Rechnungen unterscheiden Daten auf der Blockchain, Zustand beim Benutzer, Arbeitsaufwand des Prüfers und kryptografische Annahmen.

**Auftragsreihenfolge.** Zuerst wird der übergebene Referenzentwurf identifiziert. Danach folgen Primärquellenkontrolle zu SHRINCS, Vergleich der Baumformen und ihrer Sicherheitsniveaus, Wiederherstellungsmodell, Reserve und reproduzierbare Rechenprüfung. Eigenständige Vorschläge werden getrennt markiert.

## 16 | Quellen- und Übergabeprüfung, 15.12.2026

**Arbeitsstand 12.** Der Auftrag wurde mit den Quellen des 13. und 14. Dezember in diesem Journal und der Übergabe im zugehörigen Gespräch [Grundkonzept auswerten](https://chatgpt.com/c/6b20d40d-81fc-83ed-97e5-495caf29cb58) abgeglichen. Der dort verlinkte Export BIP-Q-Day_Forschungsuebergabe_2026-12-15.md war nicht als separate lokale Datei verfügbar. Die Übergabezusammenfassung und die zugrunde liegenden Gesprächsteile zu OP_RETURN, Dauer, Wiederherstellung und Größenannahmen wurden gelesen. Die dortige 373-vB-Schätzung mit 32-B-Knoten ist unvollständig. Die hier zu prüfende Variante übernimmt den festen Start und die 40-B-Werte des 14. Dezember und rechnet die vollständige Serialisierung neu. Ein OP_RETURN in einer ohnehin stattfindenden Transaktion erfordert Zustimmung des Erstellers, jedoch keinen Vertrauensdienst. Witness-Anhang und Coinbase sind nicht der Hauptentwurf.

**Aktualität.** Am 15. Dezember wurde dem SHRINCS-Vorschlag in [bitcoin/bips #2407](https://github.com/bitcoin/bips/pull/2407) die Nummer 363 zugeteilt. Dies ist ein Entwurf, keine aktivierte Bitcoin-Regel. Der [eingereichte Stand](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md) und die [Arbeitsfassung 0.2.0](https://github.com/SHRINCS/shrincs-bip/blob/main/SHRINCS.md) unterscheiden zwischen dem Zustandszähler, einer flexiblen Baumform und einem zustandslosen Ersatz. [Sicherheitsanalyse](https://github.com/SHRINCS/Security-Analysis) und [Zustandsleitfaden](https://github.com/SHRINCS/shrincs-bip/blob/main/docs/state.md) sind getrennt zu behandeln. Die neue [Diskussion über Unterkonten nach Restore](https://delvingbitcoin.org/t/shrincs-subaccounts-for-stateful-signatures-after-a-seed-restore/3666) adressiert vor allem künftige Empfangsadressen.

**Erste Entscheidungen.** Den Baum als Platzverteilung zwischen normalen und seltenen Öffnungen untersuchen, ohne die 16-B-Knoten für unser Sicherheitsprofil zu übernehmen. Zwei neue Prüffragen sind die gleichzeitige Erkennbarkeit konkurrierender Anmeldungen durch mehrere Wallets und die Erreichbarkeit der Reserve ohne Zugriff auf den eigentlichen Kalender. Zur Fortsetzung dient die [eigenständige SHRINCS-Forschungsakte](../../02-Technical-Research/11-Related-Work/SHRINCS-Comparison-2026-12-15.md). Die Hauptakte erhält die abschließenden Resultate und Verweise.

## 17 | Direkter Abgleich mit der Originalübergabe und Fortschritt

**Arbeitsstand 13.** Nach der Bereitstellung des Dateipfads wurde die [Originalübergabe vom 15.12.](../07-Timestamping-Model/Timestamping-Research-Notes-2026-12-15.md) vollständig gelesen (SHA-256 `b6c2aaac11782df2ccf4bec86cecf8150bf633903eb96e7545539ada2ea23883`). Der frühere Hinweis in Abschnitt 16 betrifft allein die erste Suchphase. Der Abgleich bestätigt den OP_RETURN-Vorrang, die Trennung von A und C, drei Blöcke, mindestens 100 Jahre, die Ausnahme nur für die Reserve und die bisherige Sicherheitsabgrenzung. Die Akte unterscheidet jetzt ausdrücklich zwischen 500 vB als regulärer Obergrenze und 300 vB als zusätzlichem Optimierungsziel. Für den vollständig geschützten Gebühreninput einer eigenständigen A ist eine eigene Bilanz erforderlich. Der Stand vom 14.12. kann das nicht belegen.

**Bisheriges Ergebnis.** Bei fester Baumtiefe 10 und 1.023 Segmenten à 2.048 Werten verbleibt ein Blatt für die Reserve. Die neue Anordnung spart 40 Witnessbytes gegenüber dem parallelen Reservehash. Alle 2.095.104 Zeitindizes und 1.024 Pfade wurden im Modell geprüft. Die Arbeitsfassung für mehrere Geräte verwendet einen zusätzlichen Prüfwert, damit konkurrierende Absichten auch bei mehreren UTXOs desselben Programms erkannt werden. Die [Detailakte](../../02-Technical-Research/11-Related-Work/SHRINCS-Comparison-2026-12-15.md) enthält Spezifikation und Gegenbeispiele. Die bislang errechneten 498 vB gelten nur bei klassischem Finanzierungsinput, einem geschützten Wechselgeldoutput und einer vollständigen C. Die Sicherheit dieser Gebührenquelle ist eine gesonderte Grenze.

## 18 | Stand der Prüfungen und Ergebnis zur Reserve

**Arbeitsstand 14.** Das alte einfache Größenmodell wurde um reproduzierbare Signaturprüfungen erweitert. Die [Modellwerte](../../02-Technical-Research/10-Benchmarks/Results/SHRINCS-Results-2026-12-15.txt) und das [Signaturprotokoll](../../02-Technical-Research/10-Benchmarks/Results/Reserve-Results-2026-12-15.txt) betreffen zwei verschiedene synthetische U-Programme. Im zweiten Versuch wurde BIP-340-Testvektor 0 reproduziert. Eine geänderte Zahlung mit eigener korrekt neu berechneter klassischer Signatur und fehlendem historischem Sollanker wurde zurückgewiesen. Die drei zulässigen Blockhöhen, angrenzende Zeitgrenzen und geänderte Felder wurden geprüft.

Für die Reserve wurde mit OpenSSL 4.1.0 ein SLH-DSA-SHAKE-256s-Testschlüssel aus festen öffentlichen Testwerten zweimal erzeugt. Nach Entfernen des Kalendersamens aus dem Testablauf ließ sich die Reserve mit dem statischen Startwert, dem 400-B-Geschwisterpfad und den beiden Signaturschlüsseln wieder öffnen. Die nachgestellte Auszahlung nach Ablauf benötigte 30.516 B, 30.975 WU oder 7.744 vB. Geänderte Outputreihenfolge und mutierte SLH-Signatur wurden abgelehnt. Kein Bitcoin-Core- oder Produktivtest, keine Schlüssel echter Nutzer, kein Nachweis postquantenfester Sicherheit für die Gesamtkonstruktion.

Der Mehrgeräte-Prüfwert ist an das gemeinsame Programm und den Zeitwert gebunden. Eine zuerst erwogene Prüfung nur je U wurde verworfen, denn die Öffnung eines anderen U derselben Adresse würde dasselbe Geheimnis verraten. Ein gültiger früherer Datensatz muss daher Adresse, Periode, konkrete U und Inhalt binden, während alle konkurrierenden Datensätze zu diesem Geheimnis erkennbar bleiben.

## 19 | Aktualisierte Priorität und OpenTimestamps, 15.12.2026

**Arbeitsstand 15.** Die nachgereichte Priorisierung ist maßgeblich. Eine fremde oder ohnehin stattfindende Transaktion ist der Normalfall. Nur der zusätzliche OP_RETURN-Aufwand wird Q-Day zugerechnet. Die unabhängige eigene A ist eine Ausweichmöglichkeit. Keine PQ-Signatur des Trägers ist Gültigkeitsbedingung. Die früheren Vergleiche zur Sicherheit des eigenen Gebühreninputs und zum vollen fremden Träger waren Sensitivitätsrechnungen. Sie sind kein Pflichtkostenansatz. Die zeitunabhängige Berechtigung über die SLH-Reserve bleibt unverändert. Die frühere Auswertung wird durch die [Vertiefung zum Timestamping](../../02-Technical-Research/05-Timestamping/OP-RETURN-Timestamping-2026-12-15.md) ergänzt.

**Neuer Befund.** Bestehende Datenträger und existierende Beweisformate müssen getrennt betrachtet werden. Die [OpenTimestamps-Referenz](https://github.com/opentimestamps/opentimestamps-server/blob/master/otsd#L75-L81) sieht standardmäßig sechs Bestätigungen vor, bevor der Kalender den vollständigen Beweis bereitstellt. Ein am Anfang des Drei-Block-Fensters bestätigter Eintrag erreicht sechs Bestätigungen erst am Ende des dritten zulässigen C-Blocks. Ohne früher bereitgestellten Pfad ist C zu spät. Das ist eine Latenz der Implementierung, keine zusätzliche Bitcoin-Sicherheitsannahme. Die Beweiskette bis zum OP_RETURN ist kryptografisch auswertbar. Der Rest bis zum Bitcoin-Header ist für einen validierenden Full Node mit lokaler Bestätigungsinformation redundant. Geprüft werden jetzt direkte Einträge, sichtbare Listen, verborgene Wurzeln und ein begrenztes Adapterformat einschließlich ihrer Auswirkungen auf die Mehrgerätekoordination.

## 20 | Messstand für die Trägerwahl und die Belege

**Arbeitsstand 16.** Die Preistests, der synthetische Viererbaum und der öffentliche [OTS-Beweis aus dem IETF-Entwurf, Anhang D.5](https://datatracker.ietf.org/doc/html/draft-fassbender-scitt-time-anchor-08#appendix-D.5) wurden nachgerechnet. Das [Prüfprotokoll](../../02-Technical-Research/10-Benchmarks/Results/Timestamping-Results-2026-12-15.txt) und das [Programm](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_timestamping_20261215.py) sind im Projekt hinterlegt. In diesem einen Beweis lassen sich von 1.877 B insgesamt 532 B Argumente bis zur Wurzel im OP_RETURN abgrenzen. Die Vorlage enthält weitere Operationen neben dem einfachen Clientfall. Mit fünf Steuerbytes in einem eigenen Format und einem zusätzlichen Ortsbyte ergäben sich 425 vB C. Das ersetzt keine Messung der gesamten Dienstlandschaft. Der Vektor ist ein Nachweis für die Rechenbarkeit dieses Pfads. Er beweist weder rechtzeitige Zustellung noch die Vollständigkeit des Walletscans.

**Entscheidung zur Vereinheitlichung.** Einfachste Trägerform ist eine sichtbare Liste V mit n = 1 bis 64 festen Paaren. n = 1 entspricht dem bisherigen Direktanker. Bei n > 1 enthält C ein zusätzliches Positionsbyte, keine Geschwister. Das Byte liegt im Rundungsspielraum der geprüften C. Eine Viererliste benötigt 307 B, pro Eintrag also 76,75 vB. Bei C = 291 vB kostet ein erfolgreich eingelöster Vorgang anteilig 367,75 vB. Eine verdeckte Viererwurzel M mit sichtbaren, positionsgebundenen Prüfwerten ergibt 311 + 46 = 357 vB. Die Einsparung von 10,75 vB gegenüber V verlangt eine zweite Interaktion und die sichere Zustellung des Pfads vor Freigabe. Ein undurchsichtiger Dienstanker ohne Erkennungswerte darf die Sichtbarkeitsregel des gleichen U-Programms nicht umgehen.

**Neue Rechenprobe.** Ein vorab festgelegter ungleichmäßiger Baum mit einem sehr kurzen ersten Pfad hat den synthetischen Test bestanden. Erste 4.096 Perioden ab festem Start, danach 511 Segmente mit je 4.096 Perioden. C = 200 vB früh und 291 vB danach. Die 200 gelten nur für diesen Teil der Adresslaufzeit. Der Aufwand der längsten Kette verdoppelt sich. Vor einer Empfehlung sind Alternativen mit unveränderter Prüfgrenze, die Kosten der Blockvalidierung und die Bindung der verkürzten Pfade zu bewerten. Der Reservepfad muss eigenständig bleiben.


## 21 | Präzisierungen nach den Kodierungs- und Lasttests

**Arbeitsstand 17.** Die [ergänzende Modellprüfung](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_traeger_20261215.py) erzeugt und liest die vollständigen synthetischen TxOut-Bytes für V(1…64) und M(2…64). Geprüft wurden alle 4.159 gültigen Positionen einschließlich nicht vollständiger Zweierpotenzen, Orts- und Längenfehler, veränderte Nachweise, doppelte Einträge, gemischte Typen und die Zurückweisung nicht zugelassener Größen. Eine Vierergruppe minimiert in diesem Bereich die Summe bei M. Bei V fallen die Stückkosten bis zur Formatgrenze von 64 weiter. Das ist eine Folge der konkret gerechneten Hash- und Kennungsbreiten, keine universelle optimale Gruppengröße. [Ergebnisdatei](../../02-Technical-Research/10-Benchmarks/Results/Carrier-Results-2026-12-15.txt).

**Weiterer Kalender.** Den ersten Segmentkopf an das kurze Präfix 000 setzen, den bisherigen Bereich 128 bis 1.022 für 895 weitere Segmente und 1.023 für die Reserve verwenden. Das ergibt 104,67 Modelljahre, höchstens 2.048 Kettenschritte je C und 221 vB in den ersten 2.048 Perioden. Danach bleiben 291 vB. Alle 897 Pfade wurden nachgerechnet. Eine neue Grenze wird sichtbar, wenn man statt der Arbeit pro C einen Block mit vielen kurzen C betrachtet. Ein Zwei-Output-Block könnte im Gewichtsmodell bis zu 9.297.920 statt 7.055.360 Kettenschritte erfordern. Beim kürzesten untersuchten direkten Pfad mit 4.096 Schritten je C läge die Obergrenze bei 20.504.576. Das spricht für den ausgewogenen Baum als Referenz und getrennte Tests der Kurzpfade. Eine Kostenbremse pro Block oder eine niedrigere erste Kettenlänge sind mögliche Gegenmaßnahmen.

Die zugehörige [Timestamping-Akte](../../02-Technical-Research/05-Timestamping/OP-RETURN-Timestamping-2026-12-15.md) enthält die Bedingungen für die frühzeitige Zustellung, das einheitliche Format, die Sicherheitsabgrenzung und die Kosten. Für Reproduktion ohne Webzugriff liegt der unveränderte [D.5-Prüfvektor](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/ietf-draft-08-D5-vector1.ots) im Projekt. Die vorherigen Rohzahlen werden beibehalten.


## 22 | Arbeitsstand 18 und Übergabe vom 15. Dezember 2026

**Ergebnis für das bestehende Konzept.** Die zeitliche Funktion von A bleibt als vorherige bestätigte Zahlungsbindung erhalten. Ihr eigener Finanzierungsinput kann entfallen. Die stärkste Empfehlung für die nächste Implementierung ist **Profil 01 mit einer sichtbaren OP_RETURN-Liste V**. Eintrag und Liste verwenden dieselbe Ausgaberegel. Der Träger darf eine ohnehin stattfindende eigene oder fremde Transaktion sein. Jede Eigen-A ist nur ein weiterer Ersteller von V(1). Das Verfahren benötigt keine PQ-Signatur des Trägers. Allein eine Signatur des Gebührenspenders kann U unter keinen Umständen im vorgeschlagenen Regelsatz öffnen.

**Ablauf ohne Chatkontext.** Ein bei Empfang festgelegtes 40-B-Programm bindet den klassischen Schlüssel, den festen Kalenderbeginn, 1.023 rückwärts erzeugte Segmente mit je 2.048 Drei-Block-Geheimnissen und ein unabhängiges Reserveblatt. In 3e bis 3e+2 wird ein 40-B-Wert a für Programm, U, x und die vollständige Zahlung mit einem 32-B-Prüfwert t für alle Geräte verankert. Die Wallet sendet beide Werte an den Träger. Das Geheimnis x bleibt bis nach vollständiger Prüfung des letzten Anmeldeblocks lokal. Es darf nur genau eine bekannte passende Absicht für dasselbe x über alle Eingänge dieser Adresse vorliegen. C enthält dann die klassische Signatur, das Geheimnis, zehn Kalendergeschwister, den festen Start, den öffentlichen Schlüssel, die Zweigkennung und einen kurzen Ort. Gültig ist C in 3e+3 bis 3e+5. Jeder Full Node mit den vorgeschlagenen Regeln prüft die historische Aufnahme, den ermittelten Zeitwert, die Zahlung und die Signatur unabhängig vom jeweiligen Träger. Eine zeitlich frühere Kenntnis im Netzwerk bleibt unbeobachtbar. Bei Nichtaufnahme verfällt die einzelne Öffnung. Fachliche Details und Gegenbeispiele enthalten die beiden verknüpften Akten.

| Eine erfolgreiche Einlösung | C allein | zusätzlicher Anteil Timestamping | C plus Anteil | eigenständige A + C als Alternative |
|---|---:|---:|---:|---:|
| Direkter V(1) | 291 | 88 | 379 | 498 |
| Sichtbare V(4) | 291 | 76,75 | 367,75 | für Einzelzahlung V(1) |
| Merkle-Gruppe M(4) mit Markern | 311 | 46 | 357 | für Einzelzahlung V(1) |
| Kurzer Anfang 07 mit V(1) | 221 | 88 | 309 | 428 |
| Kurzer Anfang 07 mit V(4) | 221 | 76,75 | 297,75 | für Einzelzahlung V(1) |
| Kürzester Anfang 05 mit V(1) | 200 | 88 | 288 | 407 |

Alle Werte in vB, ein Input und zwei 42-B-Ziele in C, jeder Gruppenplatz erfolgreich genutzt. A = 207 vB einschließlich V(1) und geschütztem Wechselgeld, klassischer P2TR-Gebühreninput. Diese Finanzierung gefährdet bei vollständiger klassischer Kompromittierung ihren eigenen Betrag. Das ist von der unabhängigen Autorisierung für U zu trennen. Der übliche Vergleich mit einem Taproot-Input und zwei 34-B-Zielen ergibt 154 vB, mit zwei gleich langen 42-B-Zielen 170 vB. Die 190 vB durch Verlagerung der Geschwister in den Träger kosten insgesamt 681 vB und werden verworfen. Bei mehreren bestätigten Anmeldungen, mehr Inputs oder nicht eingelösten Gruppen sind 500 vB keine feste Zusage.

**Präzisierung zu 21.** Ein viertes Profil 07 verkürzt das erste Segment am Präfix 000 auf 1.280 Werte. Es liefert für rechnerisch 26,67 Tage ab festem Start 221 vB und danach regulär 291 vB. Insgesamt 1.834.240 Werte, 104,62 Modelljahre ab Start. Die maximale Kettenarbeit pro Gewichtseinheit beim frühen Pfad liegt unter der des regulären, weil 1.280/2.048 < 509/789. Die niedrigste Basis im Eininputvergleich beträgt 60 B. Das ergibt frühe 509 WU gegenüber langen 789 WU. Die reale Verifikationszeit einschließlich Signaturen bleibt zu messen. Die [Ergänzungsprüfung](../../02-Technical-Research/10-Benchmarks/Results/Short-Path-1280-2026-12-15.txt) deckt alle 897 Pfade und erste und letzte Zeitwerte ab. Bei 05 gilt der 200-vB-Vorteil rechnerisch etwa 85,33 Tage ab festem Start. Seine maximale Kettenarbeit je Ausgabe ist doppelt so hoch. Keiner der Kurzpfade garantiert einem lange ruhenden U einen günstigen ersten Verbrauch. Bei einem festen Start muss die Restlaufzeit auch bei verspätetem Empfang gesondert beurteilt werden.

**Was ein bestehender Dienst leisten müsste.** [OpenTimestamps](https://opentimestamps.org/) belegt, dass ein privater Hash über eine fremde Transaktion verankert werden kann. Seine gewöhnliche undurchsichtige 32-B-Wurzel verdeckt mögliche weitere Aufträge. Der [Referenzserver](https://github.com/opentimestamps/opentimestamps-server/blob/master/otsd#L75-L81) wartet standardmäßig zu lange auf die vollständige Bestätigung. Kooperation für sichtbare V-Einträge ist die einfachste Lösung. Für einen Merkle-Dienst wären ein vor oder unmittelbar bei der Verbreitung gelieferter Pfad und ein sichtbarer, an Position und Wurzel gebundener Prüfwert nötig. Ein universeller OTS-Interpreter im Konsens und ein frei wählbarer schwächerer Zweig unter demselben U werden nicht empfohlen. V(4) braucht nur ein zusätzliches Positionsbyte. M(4) braucht ein Positionsbyte und zwei 40-B-Geschwister. Das nachgerechnete externe OTS-Beispiel würde 537 Belegbytes und ein zusätzliches Ortsbyte benötigen. Es ist kein Gleichwertigkeitsnachweis.

**Ergebnis zu SHRINCS.** Die Übernahme der Idee einer festen ungleichen Blattanordnung spart im Referenzfall gegenüber einer separaten Reservebindung 10 vB in C. Die Vorarbeit zur Segmentierung bleibt davon getrennt. Der Höhenkalender entlastet den Q-Day-Entwurf vom Signaturzähler. Die Blockchain kann nicht feststellen, ob zwei echte Einmalsignaturen vor Bestätigung schon privat erzeugt wurden. Die [Zustandsregeln von SHRINCS](https://github.com/SHRINCS/shrincs-bip/blob/main/docs/state.md) bleiben daher für das Originalverfahren notwendig. Die Reserve von U bleibt jederzeit und nach Ablauf als unabhängige BIP-340- und SLH-DSA-SHAKE-256s-Ausgabe für 7.744 vB verfügbar. 404 öffentliche Hilfsbytes plus getrennte Schlüsselquellen und Formatinformationen erlaubten im Modell die Wiederherstellung ohne Kalendersamen. Kein Ablauf einer Geheimnisliste zwingt zur Rückkehr auf die klassische Signatur allein.

**Lesereihenfolge und nächste offene Arbeit**

1. [Träger, Zeitfenster, exakte Berechnung, Quellbelege und Reproduktion](../../02-Technical-Research/05-Timestamping/OP-RETURN-Timestamping-2026-12-15.md), insbesondere Abschnitte 2 bis 7. [OTS-Prüfung](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_timestamping_20261215.py) und [Träger- und Kurzpfadtests](../../02-Technical-Research/10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_traeger_20261215.py) sind mit Python ohne externe Module ausführbar. Die vorhandenen Protokolle enthalten bereits die Ergebnisse.
2. [Kryptografische Konstruktion, Originalübergabe und Reserve](../../02-Technical-Research/11-Related-Work/SHRINCS-Comparison-2026-12-15.md), insbesondere Abschnitte 3, 4, 6 und 9. Die Verfahren S1/S2 in Abschnitt 7 sind Hypothesen für eine eigenständige SHRINCS-Fortsetzung. Die tatsächlich geprüfte Reserve verwendet FIPS 205.
3. In einer zweiten Implementierung vollständige Blockverarbeitung mit Profil 01 und V sowie die Ressourcen von 07 vergleichen. Kritische Fälle sind ein zweites U desselben Programms, verzögerte Bestätigung, unvollständiger Scan nach Gerätewiederherstellung und Verfügbarkeit des historischen Puffers bei Neustart. Die vorgeschlagene Regel zählt nur die passenden Ausgaben der jüngsten Fenster, in der einfachen Implementierung weniger als 6 MiB serialisierte Daten und Offsets vor Verwaltung.
4. Eine quantitative Sicherheitsanalyse der komponierten Hashfunktionen, verschiedener Geräte und vieler Nutzer steht aus. Die Messung realer Dienstlatenz und ein Bitcoin-Core- oder Testnetzversuch sind ebenfalls offen. Es wurde kein Anbieter beauftragt. Die bisherigen Ergebnisse rechtfertigen einen Prototyp, keine Verwahrung realer Bitcoins. Der Forschungsrahmen bleibt eine fest fortgeschriebene bestätigte Historie.


**Dokumentationskontrolle.** Alle 52 lokalen Querverweise in den drei Markdown-Dateien wurden beim Abschluss auf vorhandene Ziele geprüft. Die SHA-256-Werte der neuen Prüfprogramme und des öffentlichen OTS-Vektors stimmen mit den Angaben in den Akten überein. Für die ältere Kalenderprüfung des 14.12. wurde als zusätzlicher Bezug der am 15.12. gelesene Kontrollwert `fea82a5d37b3cf6c5de396268ee6d803c0163dc3d28a906ff72f855a8e4852f1` von output/qday_kalenderpruefung.py erfasst. Der alte Code und die damaligen Ergebnisse sind unverändert erhalten.
