# 1 · Eine Ausgabetransaktion C

## Alice zahlt Bob

Alice erhält 1 BTC auf einen geschützten Output. Dessen ScriptPubKey enthält einen öffentlichen Hash. Der Hash bindet ihren gewöhnlichen Bitcoin-Public-Key und den öffentlichen Verifikationsschlüssel für die zweite Bedingung. Alice hält den zugehörigen zweiten Signierschlüssel privat. Sie muss bei Eingang des Geldes weder Bob kennen noch eine spätere Zahlung vorbereiten.

Später entscheidet Alice, Bob 0,60000000 BTC zu zahlen. Die Ausgabetransaktion C gibt 0,39990000 BTC an einen von Alice kontrollierten geschützten Wechselgeld-Output zurück. 0,00010000 BTC verbleiben als Gebühr. Alice erstellt für C die gewöhnliche Bitcoin-Signatur und einen unabhängigen Nachweis für dieselben Ausgabedaten. Beide Nachweise und die zugehörigen öffentlichen Schlüssel liegen im Witness von C.

Eve sieht C im Mempool und kann eine gültige gewöhnliche Signatur für eine andere Transaktion erzeugen. Ersetzt sie Bobs Ausgabescript, ändert sich der vom Node berechnete Digest. Alices kopierter zweiter Nachweis passt nur zu dem von ihr freigegebenen Digest. Dasselbe gilt, wenn Eve das Wechselgeld umleitet oder seinen Betrag zugunsten einer höheren Gebühr senkt. Eve kann C selbst weiterleiten. Dann erhält Bob genau die von Alice genehmigte Zahlung. Nach einem Reorg kann C erneut gültig werden, falls dieselben Inputs wieder verfügbar sind. Der veröffentlichte Nachweis erlaubt dabei weiterhin nur C oder einen Spend mit demselben gebundenen Inhalt.

## Minimal notwendige Bedingung

Sei U der geschützte UTXO. Alice darf bei Einrichtung von U das spätere Ziel offenlassen. Bei ihrer späteren Entscheidung erzeugt sie eine Freigabe für die konkrete Ausgabe. Ein gültiger Spend von U muss diese Freigabe in einer Form enthalten, die ein Vollnode lokal überprüfen kann.

Der **öffentliche Anker** ist das unveränderliche Commitment im ScriptPubKey von U zusammen mit dem tatsächlichen Outpoint, über den Bitcoin den Input zuordnet. Der **unabhängige Faktor** ist die Fähigkeit, für den an U gebundenen zweiten Verifikationsschlüssel einen Nachweis zu erzeugen. Die öffentliche Transaktion, der Outpoint, der Digest, das Commitment und der veröffentlichte Nachweis sind sämtlich kopierbar. Der Signierschlüssel des zweiten Faktors bleibt privat. Der Node prüft die öffentlich überprüfbare Ausgabe dieser privaten Fähigkeit.

Eine rein öffentliche Konstruktion reicht für nachträglich frei wählbare Zahlungen im Modell nicht aus. Könnte Alice jede zulässige Nachricht allein mit öffentlichen Daten und der klassischen Signatur erzeugen, könnte Eve dasselbe Verfahren für eine von ihr gewählte Nachricht ausführen. Öffentliche Zeit, Bestätigungstiefe und Arbeit können zulässige Fälle begrenzen, unterscheiden dabei noch keine Alice-Freigabe von einer Eve-Freigabe. Ein bei Einrichtung öffentlich verbindlich festgelegter Empfänger würde Eves Auswahl begrenzen, aber auch Alices spätere freie Wahl aufgeben.

Ein **weiteres neu gespeichertes Passwort oder ein wörtlich zu offenbarendes Geheimnis** ist nicht erforderlich. Ein schon vorhandener geheimer Berechtigungsnachweis kann ausreichen, falls seine Erzeugungsfähigkeit trotz Kenntnis des gewöhnlichen Spend-Schlüssels und vorhandener öffentlicher Wallet-Daten unabhängig bleibt. Beispiele sind ein unabhängig geschützter Signierschlüssel oder ein für diesen UTXO tauglicher Wissensbeweis über einen bereits vorhandenen privaten Wallet-Wert. Bei einem Hardware-Schlüssel bleibt die autorisierende Fähigkeit durch das Gerät geschützt. Wird ein Seed zugleich zur Erzeugung beider Faktoren verwendet, muss das Bedrohungsmodell die beiden Fälle unterscheiden. Die Kenntnis eines abgeleiteten Spend-Schlüssels ist etwas anderes als die Kompromittierung des gemeinsamen Seeds oder des Signiergeräts. Die Referenz verwendet unabhängige Entropie und einen einzigen zusätzlichen Signierschlüssel. [Phase 1, Output-Commitments und Wallet-Ableitung](../../02-Technical-Research/03-UTXO-Commitments/Anchor-Catalog-2026-12-11.md), [BIP 32](https://bips.dev/32/).

## Formale Referenzregel

### Umfang des Digests

Wähle für den Forschungsvorschlag eine beim Deployment noch nicht belegte native Witness-Programmform mit einer Witness-Version v und exakt 32 Byte Programmdaten. Die Zahl v wird hier nicht zugeteilt. Verwende BIP 340 unverändert und ausschließlich die normale 64-Byte-Schnorr-Signatur mit implizitem SIGHASH_DEFAULT. Der Digest ist die unveränderte BIP-341-Berechnung mit Erweiterungsflag 0 und ohne Annex. Damit bleiben sowohl die Signaturarithmetik als auch das bestehende Digest-Format unverändert. Neu ist die Verwendung dieser Berechnung für den geschützten Output-Typ.

Für Transaktion C, geprüften Input i und die tatsächlich aus der UTXO-Sicht gewonnenen Prevouts sei:

```text
D_i = TaggedHash("TapSighash", 0x00 || SigMsg(C, i, Prevouts;
                                       hash_type=0, ext_flag=0,
                                       annex_present=false))
```

Der Digest bindet Version, Locktime, alle Prevouts, deren Beträge und ScriptPubKeys, alle Sequenzen, alle Outputs samt Beträgen und Reihenfolge sowie den Inputindex i. Damit bindet er den ausgegebenen UTXO, Empfänger, Wechselgeld, Input-Finanzierung und die resultierende Gebühr. Witness und ScriptSig selbst gehören bei dieser Berechnung nicht zum gebundenen Zahlungseffekt. Änderungen an Beweisen anderer Inputs können unter deren eigenen Regeln die TXID oder WTXID und die Relay-Eigenschaften verändern, ohne einen der hier gebundenen Zahlungswerte zu ändern. Die Regel verspricht keine Byte-Identität aller möglichen Encodings mit demselben Effekt. Soll ein Wallet Beträge oder Inputs für einen Fee Bump ändern, muss es neu autorisieren. [BIP 341, SigMsg und Prüfvorschrift](https://bips.dev/341/#common-signature-message), [Core v32.1, SignatureHashSchnorr](https://github.com/bitcoin/bitcoin/blob/v32.1/src/script/interpreter.cpp#L1379-L1455).

### Output, Witness und Akzeptanzprädikat

P ist Alices gewöhnlicher 32-Byte-BIP-340-Public-Key. V ist der 32-Byte-Verifikationsschlüssel der hashbasierten Referenz. Beide werden vor Finanzierung festgelegt. G sind die 32 Bytes des Genesis-Blockhashs des lokalen Konsensnetzes in Bitcoin-Wire-Reihenfolge. G trennt Netze mit unterschiedlichem Genesis-Block. Es ist öffentlich und fügt keinen dritten Faktor hinzu. TaggedHash folgt der SHA-256-Domänentrennung aus BIP 340. Die Tag-Zeichenfolgen unten sind ASCII und trennen die beiden neuen Objekte.

```text
R          = TaggedHash("BIP-Q-Day/output", P || V)
ScriptPubKey = OP_v PUSH32 R

Witness_i  = [P, V, sig_K, proof]
M_i        = G || D_i

Accept(C, i) genau dann, wenn
  die gewöhnlichen Transaktions- und UTXO-Regeln erfüllt sind,
  ScriptSig für dieses native Witness-Programm leer ist,
  Witness_i exakt vier Elemente der vorgeschriebenen Längen hat,
  TaggedHash("BIP-Q-Day/output", P || V) == R,
  BIP340.Verify(P, D_i, sig_K) == true,
  Auth.Verify(V, M_i, proof) == true.
```

In der Referenz ist Auth die **pure SLH-DSA-SHA2-128s-Verifikation nach FIPS 205**, mit festem ASCII-Kontext BIP-Q-Day/authorization. Eingabe ist die 64-Byte-Nachricht M_i. Dabei wird der bereits aus Bitcoin-Kontext berechnete Digest verwendet. Die Schnittstelle selbst ist die pure Variante, keine HashSLH-DSA-Schnittstelle. P, V und sig_K haben 32, 32 und 64 Byte. proof hat gemäß Tabelle 2 von FIPS 205 genau 7.856 Byte. Das feste Profil kennt keinen Algorithmusbezeichner, Annex, alternativ gültigen Spend-Pfad oder vom Witness wählbaren Digest. Die vier Elemente und die Längen fixieren nur die Verifikationsschnittstelle. Die Wahl der Referenzparameter ist keine Aussage über Gewicht oder den geeigneten Sicherheitsparameter für ein Deployment. [BIP 340, Tagged Hashes und Verify](https://bips.dev/340/), [FIPS 205, Algorithmus 24, §§ 11 und 11.2.1](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.205.pdf#page=51).

Jeder geschützte Input verlangt beide Nachweise für seinen eigenen D_i. Für die Regel ist weder eine eigene TXID von C noch eine WTXID als Signiernachricht nötig. Das Commitment R wird vor Finanzierung allein aus den Schlüsseln gebildet. Der Digest bindet nach Finanzierung den entstandenen Outpoint. Deshalb entsteht keine Selbstreferenz über den Funding-TXID oder den Spend-Witness. Die Wallet kann P und V bei der nächsten regulären Einzahlung ändern. Eine Rotation am noch ungenutzten UTXO setzt eine gültig autorisierte Ausgabe voraus.

### Warum dieses Nachweisprofil

Der logische Kern ist die Konjunktion im Akzeptanzprädikat. Jede Methode, die bei vorher gebundenem Verifikationswert dieselbe Fälschungssicherheit für die tatsächlich geprüfte Nachricht bietet, kann den unabhängigen Nachweis instanziieren. SLH-DSA verwendet in der gewählten Variante SHA-256-basierte Funktionen und ist zustandslos. Seine internen Hashbäume sind Teil des standardisierten Nachweises. Bitcoin braucht dafür weder einen zusätzlichen Policy-Merkle-Baum noch einen Historienpfad. Die vorhandene SHA-256-Primitive ersetzt nicht die Arbeit, einen neuen Konsensverifier zu spezifizieren und zu prüfen.

Ein SHA-256-basiertes **Lamport-Einmalverfahren** wäre auf Ebene der Hashoperationen konzeptionell einfacher. Für jedes Nachrichtenbit wird genau eine von zwei vorab gebundenen Öffnungen bekannt. Es genügt unter der Einmalannahme selbst bei Reorgs für dieselbe einmal freigegebene Nachricht. Gebührenänderungen, paralleles Signieren und Wiederherstellung aus Backup können jedoch mehrere unterschiedliche Nachrichten unter demselben Verifikationswert offenlegen, bevor Bitcoin einen Spend endgültig ausgewählt hat. Dann können Kombinationen der offenbarten Werte eine weitere Nachricht zulassen. Der UTXO-Verbrauch verhindert diese Offenlegungen nicht. Die zustandslose Referenz vermeidet diese zusätzliche Wallet-Sicherheitsbedingung und bleibt bei einem Faktor. [Lamport, Originalbericht](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/Constructing-Digital-Signatures-from-a-One-Way-Function.pdf), [FIPS 205, §§ 9–11](https://csrc.nist.gov/pubs/fips/205/final).

Heutiges Script kennt bereits indirekte Transaktionsbindung. Binohash, QSB, PQB und PQSB bleiben sinnvolle Vergleichsverfahren. Die vorhandenen Studien allein zeigen für die hier geforderte separat zwingende gewöhnliche Signatur, das festgelegte Feldprofil und die Behandlung mehrerer Freigaben keine einfachere, gleichwertig geprüfte Konstruktion. Die direkte Regel ist ein Ergebnis über minimale **Autorisierungssemantik**. Sie beweist keine Untergrenze für die Änderungszahl im Bitcoin-Core-Quellcode. [Phase 1, bestehende Script-Verfahren](../../02-Technical-Research/12-References/Primary-Sources-2026-12-11.md#f3--transaktionsbindung-mit-heutigem-script), [PQSB, Sicherheitsgrenzen und Spend-Varianten](https://delvingbitcoin.org/t/practical-quantum-safe-bitcoin/3228).

## Sicherheitsargument

**Spiel.** Der Angreifer sieht U und alle öffentlichen Bitcoin- und Witness-Daten. Er darf beliebige gültige klassische Signaturen erzeugen, Zahlungen und Blöcke innerhalb des Modells beeinflussen und Freigaben für legitime gewählte Zahlungen beobachten. Für den vollständig gebundenen Zahlungseffekt führen wir gedanklich die Menge der tatsächlich von Alice freigegebenen Nachrichten. Das ist eine Definition für die Analyse und kein Register im Konsens. Der Angreifer gewinnt, wenn ein unter der aktiven Schutzregel gültiger Spend von U die unabhängige Freigabe für einen neuen Zahlungseffekt umgeht.

**Fall 1.** Akzeptiert ein Node ein anderes Schlüsselpaar als das von Alice gewählte, muss es dasselbe R treffen. Das verletzt die Bindung des festen Commitments. Bei ehrlicher Einrichtung geht es um einen zweiten Urbildkandidaten für ein festes Ziel. Ein für die Erzeugung von Adressen bereits kompromittierter Wallet-Prozess fällt nicht in dieses Spiel.

**Fall 2.** Bei identischem Schlüsselpaar und einer neuen M_i wäre ein gültiger proof eine Fälschung gegen Auth unter dem ehrlichen, vorab gebundenen Verifikationsschlüssel. Die Annahme umfasst bereits beobachtete und adaptiv angeforderte legitime Freigaben, im Quantenmodell mit den für das gewählte Profil geltenden Angreiferannahmen. Damit ist auch eine nachträglich kopierte und umgedeutete Freigabe erfasst.

**Fall 3.** Bei einer bereits autorisierten M_i, aber anderem gebundenen Zahlungseffekt, müsste der Angreifer die Bindung des BIP-341-Digests oder einer seiner Teilhashes verletzen. Wenn der Angreifer vorab beide Kandidaten bestimmen und Alice zur Genehmigung eines davon bewegen kann, muss die Analyse Kollisionssuche berücksichtigen. Bei einer einzigen schon fixierten Zahlung ist die zweite Urbildsuche die relevante generische Frage. Die beiden Fälle haben unterschiedliche Sicherheitsmargen.

Das Sicherheitsargument reduziert die erfolgreiche Umleitung somit auf Commitment-Bindung, Digest-Bindung oder Nachweisfälschung. Es verwendet keine Unfälschbarkeit der gewöhnlichen Signatur. Es setzt eine ehrliche Schlüsselbindung voraus. Die weitergehende Eigenschaft, dass selbst ein böswilliger Schlüsselersteller keine Signatur für zwei verschiedene Nachrichten konstruieren kann, ist ein eigenes Sicherheitsziel. FIPS 205 behandelt dieses Ziel und seine Grenzen separat. Die Gewinntests und Mehrziel-Betrachtung sind für eine produktive Parameterauswahl zu vertiefen. [FIPS 205, § 11](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.205.pdf#page=54).

## Konsens und Bitcoin Core

| Bereich | Erforderliche Änderung oder Abgrenzung |
| --- | --- |
| Output-Typ und Aktivierung | Einen freien nativen Witness-Erweiterungspunkt auswählen und nach Aktivierung einengen. Ältere Nodes führen für diese zuvor uninterpretierte Form die Zusatzprüfungen nicht aus. „Soft Fork“ bezeichnet diese Teilmengenbeziehung. Sie setzt tatsächliche Aktivierung sowie eine kompatible Versionszuweisung voraus. Keine Finanzierung im Vertrauen auf unausgeübte Regeln. Das bestehende P2TR und seine Key-Path-Regel bleiben außerhalb dieser Form. [BIP 141, Witness program](https://bips.dev/141/#witness-program), [BIP 360](https://bips.dev/360/) |
| Script-/Witness-Prüfung | Den neuen Typ im Pfad von VerifyWitnessProgram erkennen, Struktur und Längen prüfen und beide Verifier ausführen. Der gewöhnliche BIP-340-Verifier bleibt unverändert. Das Signatur-Digest-Frontend muss BIP-341-Precomputation für den neuen Input-Typ anfordern und ohne Annex oder Script-Extension ausführen. Alle Prevouts kommen aus dem bereits für den Spend authentifizierten UTXO-Kontext. G kommt aus den gewählten Netzparametern. [Core-Interpreter, Witness-Dispatch](https://github.com/bitcoin/bitcoin/blob/v32.1/src/script/interpreter.cpp#L1774-L1864), [Core, CheckInputScripts](https://github.com/bitcoin/bitcoin/blob/v32.1/src/validation.cpp#L1884-L1940) |
| Neue Kryptografie im Konsens | Deterministischen FIPS-205-Verifier für exakt eine Parameterwahl und einen festen Kontext übernehmen oder implementieren. Eingabegrenzen gelten vor der Kryptografie. Eigene Witness-Elemente werden direkt geparst. Die heutige allgemeine 520-Byte-Stackgrenze in Tapscript muss dafür nicht verändert werden. Der feste Verifier hat endlichen Aufwand. Ob Blockgewicht den kumulierten Aufwand ausreichend begrenzt, ist vor einem Deployment zu messen. Ein zusätzliches Blockprüfbudget ist nur bei belegtem Bedarf erforderlich. [BIP 342, Resource limits](https://bips.dev/342/#resource-limits), [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) |
| Chainstate, Relay und Wallet | Der geschützte Output nutzt den normalen UTXO-Eintrag. Der Spend enthält den Nachweis, Dauerregister, Header-Referenz und Historienindex sind entbehrlich. Für normale Nutzung braucht es getrennte Relay-/Mempool-Policy, Wallet- und Descriptor-Unterstützung, Adressanzeige, sichere Signier- und Backup-Pfade sowie passende Testvektoren. Der Konsens entscheidet über Blöcke unabhängig von lokaler Relay-Policy. Caches müssen beide Verifikationsresultate nur im passenden Schlüssel-, Nachrichten- und Regelkontext wiederverwenden. [Core, Coin](https://github.com/bitcoin/bitcoin/blob/v32.1/src/coins.h#L35-L94), [BIP 350](https://bips.dev/350/) |

Der Präzedenzfall BIP 360 untersucht eine Script-Hülle ohne elliptischen Key Path. Ein auf P2MR vorgeschlagener PQ-Leaf könnte die Konjunktion ebenfalls ausdrücken, sofern der Leaf beide Prüfungen erzwingt und kein alternativer Pfad schwächer ist. Für das hier untersuchte Einzelprädikat wäre ein Script-Baum ein zusätzlicher Bestandteil. Der Forschungsvorschlag bleibt bei einem direkten Witness-Programm. [BIP 360](https://bips.dev/360/), [P2MR/PQ-Leaf-Vorschlag in PR #2395](https://github.com/bitcoin/bips/pull/2395).

Ein isolierter Digest-Abgleich hat für Input 4 des veröffentlichten BIP-341-Wallet-Testvektors SigMsg und den SIGHASH_DEFAULT-Digest reproduziert. Neun separate Prüfmutationen an Ausgabescript, Betrag, Outpoint, Prevout-Script, Prevout-Betrag, Inputindex, Version, Sequenz und Locktime ergaben jeweils einen anderen Digest. Geprüft wurde die Digest-Bindung an die betreffenden Daten im Testfall. Die Prüfung umfasst weder die neue Witness-Regel noch SLH-DSA innerhalb von Core. [BIP-341-Wallet-Testvektoren](https://github.com/bitcoin/bips/blob/master/bip-0341/wallet-test-vectors.json).

## Verbleibende Annahmen und offene Probleme

- **Kryptografie und Parameter.** Offen sind ein auf alle tatsächlich veränderbaren Zahlungsfelder angewendetes Bindungsargument einschließlich gezielter Vorarbeit über viele UTXOs, quantitative Margen für das gewählte Profil und eine unabhängige Prüfung der konsensgeeigneten FIPS-205-Implementierung. Die Referenz verlangt SHA-256-Bindung und Fälschungssicherheit des Zweitnachweises. Die NIST-Kategorie eines Parametersatzes ist keine Sicherheitszahl für die gesamte Bitcoin-Komposition.
- **Wallet und Wiederherstellung.** Der Wallet-Prozess muss beide Schlüssel richtig binden und den tatsächlichen Zahlungseffekt vor der Autorisierung verlässlich anzeigen. Verlust des zweiten Schlüssels kann den Output dauerhaft sperren. Kompromittierung des Zweitfaktors oder eines Geräts, das beide Faktoren ausüben kann, hebt die Sicherheitsasymmetrie auf. Zustandslose Signaturen verhindern Lamport-Wiederverwendung, ersetzen aber kein Backup. Sicherer Restore, Geräteschutz und Signieroberfläche bleiben zu entwerfen und zu prüfen.
- **Gebühren und Freigabepolitik.** Eine neu erstellte RBF-Variante braucht neue Freigaben. Sobald Alice zwei Konflikte unabhängig freigegeben hat, entscheidet der normale Konsens, welcher gültige Spend zuerst bestätigt wird. Die spätere Freigabe widerruft den früheren Nachweis nicht. Sichere Sponsoring- oder Fee-Bump-Ausnahmen würden eine eigene Analyse des dann erlaubten Zahlungsraums verlangen.
- **Reorg, Aktivierung und Grenzen der Zusage.** Reorgs innerhalb aktiver Regeln ändern UTXO-Verfügbarkeit und Bestätigung. Sie ermöglichen die erneute Bestätigung derselben erlaubten Zahlung, falls der Input wieder verfügbar wird. Eine Kette, auf der die Schutzregel nie aktiviert wurde oder nicht mehr gilt, ist nicht von deren Sicherheitsargument erfasst. Netze mit identischem Genesis-Block und identischer Regel können dieselbe Freigabe akzeptieren, wenn sie den identischen UTXO und die benötigten Prevouts haben. Fork-spezifische Replay-Trennung würde zusätzliche Domäneninformation verlangen. Die Regel sichert weder Aufnahme noch Unwiderruflichkeit der Bestätigung.
- **Implementierungsnachweis.** Offen bleiben Aktivierungsdesign, Prüfung des Verifikationsaufwands pro Block, unabhängige Implementierungstests für Digest und FIPS-205-Prüfung sowie Core-Regtest mit Mischinputs, negativen Witness-Fällen, standardkonformer Weiterleitung und einem Zweigwechsel mit aktivem bzw. inaktivem Schutz. Die Architekturänderung betrifft freiwillig in dieser Form eingerichtete UTXOs. Eine Rettung alter Outputs würde eine eigene Eigentümerbindung erfordern.
