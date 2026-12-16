# BIP Q-Day | Direkte und gebündelte OP_RETURN-Zeitstempel

> **Entscheidung in Kürze**  
> Die bevorzugte Trägerregel ist eine sichtbare Liste mit einem oder mehreren Einträgen. Der Dienst muss das Format und die drei Aufnahmeblöcke einhalten. Bei einem Eintrag ergeben sich 291 vB für C und 88 vB für die Mitnahme. Vier sichtbare Einträge senken den Anteil auf 76,75 vB bei gleich großer C. Alternativ kostet die eigene A zusammen mit C 498 vB. Die normale OpenTimestamps-Verarbeitung genügt dem kurzen Zeitfenster nicht verlässlich. Die Abschnitte 2, 4 und 5 behandeln den öffentlichen Beweis, die vollständigen Kosten und die nur zeitweise verfügbaren 221- und 200-vB-Varianten.

**Fortsetzung am 15. Dezember 2026.** Dieser Teil vertieft die [SHRINCS-Forschungsakte](../11-Related-Work/SHRINCS-Comparison-2026-12-15.md) und die [kumulative Forschungsdokumentation](../../03-Development-History/11-Research-Journal/Research-Journal-2026-12-14.md). Maßgeblich ist die jüngste Priorisierung. Die Transaktion eines ohnehin aktiven Trägers wird nicht als Ganzes berechnet. Betrachtet werden C, die vom Timestamping verursachten zusätzlichen On-Chain-Daten und getrennt eine tatsächlich selbst finanzierte A. Keine externe Signatur und keine Post-Quanten-Signatur des Trägers ist vorgeschrieben. Die SLH-Reserve einschließlich ihres Pfades bleibt unverändert.

## 1. Was ein Dienst leisten muss

U bindet einen klassischen Schlüssel, die 1.023 Segmentköpfe eines geheimen Kalenders mit 2.048 Drei-Block-Werten pro Segment und ein Reserveblatt. Die offene C legt einen exakt für die Zielhöhe erlaubten geheimen Wert x vor. Die ursprüngliche Zahlungsabsicht M enthält den U-Outpoint, den vorherigen Betrag und das Sperrskript, vollständige Basisdaten einschließlich aller Zielausgaben und Wechselgeld sowie Netz, Modus, Periode und den Vorfahrenhash von Höhe 3e−1. Es gelten die Kodierungen der Abschnitte 3 und 4 der SHRINCS-Akte. Der Dienst erhält einen Hashwert, niemals x. Eine früher bereits im Block verankerte bindende Ableitung dieses Hashwerts ist entscheidend. Datum und digitale Unterschrift eines Zeitdienstes sind keine konsensfähige Alternative.

Für die Registrierung stehen h₀ = 3e bis h₀+2 zur Verfügung. Die Wallet darf x erst nach vollständiger Prüfung des Blocks h₀+2 und des konkreten Ankers freigeben. Die Einlösung ist nur in h₀+3 bis h₀+5 erlaubt. Ein nicht erscheinender Träger kann den Vorgang verzögern. Ein Träger, der die Wurzel austauscht oder den benötigten Pfad zurückhält, darf keine Freigabe auslösen. Ein Dienst kann kopierte identische Einträge bestätigen. Doppelte Einträge derselben Absicht begründen keine zweite Zahlungsberechtigung. Der konkrete Zahlungsinhalt bleibt während der ganzen Registrierung unverändert.

| Art des Dienstes | Kompatibilität | Zusätzlich zur vollständigen C nötig |
|---|---|---|
| Kooperierender Zahlungsersteller mit frei vereinbartem OP_RETURN | Direkt, wenn exakte Kodierung und Frist stimmen | Kein externer Dienstbeleg. Der Node findet den Datensatz in den Blöcken. |
| Dienst, der mehrere Kundenwerte vollständig in einem Output publiziert | Direkt mit vereinbartem Listenformat | Keine Merkle-Geschwister. Die einzelnen Werte stehen bereits im Block. |
| Merkle-Bündler mit nachprüfbarer Definition, der den Pfad früh liefert | Bedingt | Position oder Richtungsbits, Geschwister und ggf. weitere feste Eingabebytes. Die Wurzel allein genügt der Wallet nicht. |
| Üblicher OpenTimestamps-Workflow | Beweisprinzip verwendbar, zeitlich und im Format keine automatische Kompatibilität | Passender Teilpfad, Ableitung der Nonces, Behandlung des 32-B-Endwerts, rechtzeitige Auslieferung und gesonderte Mehrgerätesicherheit. |
| Webquittung, bloße Kalenderzusage, signierter Zeitwert oder andere Blockchain | Ungeeignet | Ohne verpflichtend erkennbare Bitcoin-Aufnahme fehlt die Konsensgrundlage. |

Der Validierungsknoten prüft die tatsächliche historische Aufnahme. Eine neue Zahlungsberechtigung entsteht nicht durch die Kontrolle über eine fremde Gebührenquelle. Dieselbe Regel gilt, wenn der Träger gar keine PQ-Kryptografie verwendet. Das Risiko der Gebührenquelle muss ihr Besitzer bewerten. Eine Eigen-A darf daher klassisch finanziert sein, ohne die Zahlungsbindung von U selbst an eine klassisch allein gültige Freigabe zu koppeln.

## 2. OpenTimestamps konkret

### Was der Referenzdienst macht

[OpenTimestamps](https://opentimestamps.org/) ist ein Beweisformat mit mehreren möglichen Clients und Kalendern. Es gibt keine Garantie für eine einheitliche Baumform oder eine feste Antwortzeit aller Instanzen. Für einen konkreten Vergleich wurden der [Python-Client](https://github.com/opentimestamps/opentimestamps-client/blob/master/otsclient/cmds.py#L140-L175), die [Kalendersoftware](https://github.com/opentimestamps/opentimestamps-server/blob/master/otsserver/calendar.py#L215-L284), die [Nonces](https://github.com/opentimestamps/python-opentimestamps/blob/master/opentimestamps/timestamp.py#L16-L20), die [Merkle-Funktion](https://github.com/opentimestamps/python-opentimestamps/blob/master/opentimestamps/core/timestamp.py#L343-L387) und die [Bitcoin-Aufnahme](https://github.com/opentimestamps/opentimestamps-server/blob/master/otsserver/stamper.py#L218-L262) betrachtet.

Beim einzelnen normalen Datei-Workflow beginnt der Beweis mit dem SHA-256-Dateidigest. Das einzureichende Objekt wäre hier eine kanonische, **verdeckte Q-Day-Festlegung**, keine Zahlungsdatei mit x. Der Client hängt 16 frische Bytes an und hasht erneut. Der Kalender kann weitere 16 Bytes anhängen und hashen. Dann folgen binäre SHA-256-Verknüpfungen mit Geschwistern. Ein vier Byte langer Index im Big-Endian-Format wird vorangestellt und ein acht Byte langer Wert des Dienstes angehängt. Ein weiterer SHA-256-Schritt und eine zweite Folge von Baumoperationen erzeugen den 32-B-Endwert für ein Skript der Form 6a20 || W. Eine Bestätigung des Tagesdatums durch das Dienstfeld wird in Bitcoin nicht benötigt. Der Node reproduziert dessen Bytes als Hash-Eingabe. Er benötigt keinen geheimen Dienstschlüssel.

**Zwei verschiedene Beweise.** Die zehn Kalendergeschwister belegen die Berechtigung von x gegenüber U. Die Geschwister eines Timestamping-Dienstes beweisen die Aufnahme des individuellen Zahlungscommitments in W. Sie ersetzen die Kalendergeschwister nicht. Der Dienst verkleinert die pro Kunde veröffentlichte Wurzel, kann C aber vergrößern. Der Nachweis von W über die Transaktion bis zum Bitcoin-Header entfällt für C, sofern der Node die zulässigen OP_RETURN-Werte aus vollständig validierten Blöcken bereits kennt. Die komplette Trägertransaktion, ihre txid, der Bitcoin-Transaktionsmerklepfad, der Header, Kalender-URLs und unbestätigte Zusagen sind dann in C überflüssig.

### Die drei Blockhöhen reichen dem üblichen Dienst nicht zuverlässig

[Der Referenzdaemon](https://github.com/opentimestamps/opentimestamps-server/blob/master/otsd#L75-L81) setzt in der aufgerufenen Konfiguration standardmäßig sechs Bestätigungen und ein Mindestintervall von sechs Stunden. Der [Stamper](https://github.com/opentimestamps/opentimestamps-server/blob/master/otsserver/stamper.py#L281-L355) gibt den vollständigen Beweis nach Erreichen der konfigurierten Bestätigungstiefe an den Kalender und plant die nächste neue Transaktion nach Bestätigung mit einem Faktor zwischen eins und zwei auf das Intervall. Das sind konfigurierbare Werte und keine universelle Eigenschaft aller Dienste. Auch die [Client-Anleitung](https://github.com/opentimestamps/opentimestamps-client/blob/master/README.md) beschreibt eine typischerweise mehrstündige Bestätigung. Eine einzelne Wochenstatistik eines Servers ist keine Verfügbarkeitsgarantie.

**Höhenbeweis.** Bei erster Aufnahme h₀ und m Bestätigungen kann der Client nach Block h₀+m−1 einen dann freigegebenen Pfad erhalten. Früheste C ist h₀+m. Bei m=6 ist das h₀+6, also schon der erste ungültige Block. Bei Aufnahme an h₀+r, r ∈ {0,1,2}, lautet die früheste theoretische Höhe max(h₀+3,h₀+r+m). Erforderlich ist r+m ≤ 5. Für alle drei Aufnahmeorte wären höchstens drei Bestätigungen vor Beweisauslieferung tragbar. Netzlaufzeit, Gebühren, Verfügbarkeit und tatsächliche Blockaufnahme können später weitere Zeit kosten. Diese Rechnung ist selbst bei der vorgegebenen festen Kettenhistorie relevant.

**Kleinste praktische Anpassung.** Wurzel und Pfad dem Kunden vor oder unmittelbar bei der Verbreitung des Trägers bereitstellen. Die Wallet überprüft später eigenständig genau den bestätigten Wert und den Fensterschluss. Nur die txid oder eine PendingAttestation beweist bei unbekannten Geschwisterwerten keine Mitgliedschaft. Bei fehlendem Beweis rechtzeitig auf einen direkten Träger wechseln oder im nächsten Zeitfenster neu anmelden. Eine spätere Standard-OTS-Antwort darf ein abgelaufenes Fenster nicht wieder aktivieren. Ein früheres Anmeldefenster mit größerem Vorlauf wäre eine weitere Modelländerung. Es erfordert einen neuen Frischebezug, mehr historischen Zustand und eine eindeutige Zuordnung zum Zielindex. Es gehört nicht zum hier bevorzugten Modell.

### Beweisgröße des OTS-Teils

Für einen **engen, selbst definierten Adapter** zur oben beschriebenen Einzeldatei sind 16 + 16 + 4 + 8 = 44 B Konstanten nötig. Hinzu kommen zwei Ein-Byte-Pfadlängen für die beiden Abschnitte, d Geschwister zu 32 B und ceil(d/8) Richtungsbytes. Der Node leitet den Ausgangsdigest selbst her. p = 46 + 32d + ceil(d/8) B. Das ist eine eigene komprimierte Kodierung. Sie ist kein universeller Parser für .ots-Dateien. Der Adapter würde nur eine definierte Folge von SHA-256-, Präfix- und Suffixoperationen mit exakten Grenzen akzeptieren. Ein Dienst mit mehreren angebotenen Zweigen braucht nur einen gültigen Pfad. Fehlende Bytes dürfen nicht durch eine Dienstanfrage während der Validierung ergänzt werden.

Ein unmarkierter 32-B-OP_RETURN kostet 43 Basisbyte. Im Gegenfall ohne weitere Daten sind allein nach Gewicht bis zu 3·floor(1.000.000/43) = 69.765 Kandidaten in drei Blöcken möglich. Die bisherige u16-Position allein reicht dafür nicht zuverlässig. Die Vergleichsrechnung nutzt einen Drei-Byte-Ort aus Blockoffset und u16-Ausgabeordinal innerhalb des Blocks. Gegenüber der 291-vB-C ist das ein zusätzliches Byte neben p. Das Modusbyte unterscheidet das Profil. Mit lokaler Wurzelmengensuche wäre ein anderes Ortsformat möglich.

| d beider Dienstpfade zusammen | reine Adapterbytes p | C mit bisherigem Kalender | zusätzlich pro eingelöster Anmeldung bei n Teilnehmern |
|---:|---:|---:|---:|
| 0 | 46 | 302 vB | 43/n vB |
| 4 | 175 | 335 vB | 43/n vB |
| 10 | 368 | 383 vB | 43/n vB |
| 16 | 560 | 431 vB | 43/n vB |
| 20 | 689 | 463 vB | 43/n vB |
| 24 | 817 | 495 vB | 43/n vB |
| 25 | 850 | 503 vB | 43/n vB |

Für die Zahlen gilt ceil((1.161+1+p)/4). n ist von der Pfadtiefe zu unterscheiden. Ein unausgeglichener Baum oder zusätzliche OTS-Operationen erlauben keine Bestimmung von n allein aus d. Der rechnerische Anteil 43/n dient der Zurechnung des gesamten Datenträgeroutputs. Wenn ein Dienst seine Wurzel ohnehin veröffentlicht, kann die streng kausale Blockvergrößerung eines weiteren Blatts null sein. Sie kann dennoch mehr Geschwister in C verursachen. Die 32-B-Verkettung ist kein nachgewiesen gleichwertiger Ersatz für die 40-B-Bindung des Hauptentwurfs.

### Nachgerechneter öffentlich dokumentierter Beweis

Als unabhängiger Test dient [Internet-Draft draft-fassbender-scitt-time-anchor-08, Anhang D.1–D.5, Vektor 1](https://datatracker.ietf.org/doc/html/draft-fassbender-scitt-time-anchor-08#appendix-D.5). Es handelt sich um einen veröffentlichten Datenvektor eines Entwurfs, keine normative Bitcoin- oder OpenTimestamps-Vorschrift. Die 1.877 B lange Datei mit SHA-256 `2c1ec4cbe4779d8d598b0f9b951d8d2b351b85ab1d9ad4fe0f897f0b8dd7fd97` wurde lokal dekodiert. Alle 82 Operationen des Bitcoin-Zweiges wurden bis zu der vom Dokument genannten Header-Merkle-Wurzel für Höhe 957.289 nachgerechnet. Das ist eine Reproduktion des Vektors, keine eigene Synchronisation der Mainchain.

- Nach Operation 39 liegt der 32-B-Wert `878ee9c822747574b60f547a26d7e68f6fe1eb095a7776dbb3ffa53eb6ef8ee0` vor. Die folgenden Daten des Beweises enthalten ihn unmittelbar hinter 6a20. Der übrige Weg bis zum Header entfällt im Modell mit lokaler Eintragsprüfung.
- Der Weg vom Dateidigest enthält 15 Geschwister an drei Stellen des Beweises, also 480 B. Dazu kommen 16 B Clientnonce, 8 B zusätzlicher Suffix, 16 B Servernonce, 4 B Präfix und 8 B Kalenderwert. Das sind **532 B Argumentbytes**. Mit drei Längen und zwei Richtungsbytes ergeben sich 537 B im eigenen Beispielformat, zusätzlich ein Ortsbyte gegenüber der Basis. Die C steigt von 291 auf **425 vB**. Der vollständige 43-B-Output würde der einzelnen Zahlung höchstens 468 vB Gesamtgröße zurechnen. Seine tatsächliche Gruppengröße ist aus dem Teilpfad nicht sicher abzuleiten.
- Bei Start ab der bereits fertigen lokalen Viererwurzel entfallen die ersten 80 Argumentbytes. Die verbleibenden 452 Argumentbytes plus vier Steuerbytes wären 456 B, also 405 vB C einschließlich zusätzlichem Ortsbyte. Diese kleinere Rechnung ist nur zulässig, wenn der Prüfer die lokale Viererwurzel **anderweitig aus dem autorisierten Blatt bestimmen kann**. Ein bloßes Übergeben der Viererwurzel würde die Bindung an die individuelle Zahlung verlieren.

Dieser reale Sonderpfad zeigt, warum die einfache CLI-Formel nicht für alle Anbieter gilt. Eine vollständige .ots-Datei mit variablen Programmen und Netzadressen als neues Bitcoin-Skript zu interpretieren wäre unnötig komplex. Die obigen OTS-Zahlen sind Kompatibilitätsrechnungen, keine Empfehlung zur Aktivierung. Die zusätzliche Voraussetzung für mehrere Geräte folgt unten.

## 3. Gemeinsame Regel für direkte und gebündelte Anker

### V als bevorzugtes Format

Ein **sichtbarer Sammeloutput** ist eine besonders einfache Art der Bündelung. Jeder Eintrag bleibt in der Blockchain nachprüfbar. Damit kann der Zeitdienst beliebig viele Kunden bis zur Formatgrenze zusammenfassen, ohne einen nachträglichen Beweis an jeden Einzelnen liefern zu müssen. Ein solcher Dienst hat nach Bestätigung keine weitere Rolle. Die Wallet kann ihren Datensatz selbst finden.

In den Formeln sind H und H32 domänengetrenntes SHAKE256 mit 40 bzw. 32 B Ausgabelänge. Kodierung wie in Abschnitt 3 der [SHRINCS-Akte](../11-Related-Work/SHRINCS-Comparison-2026-12-15.md), mit Längenpräfixen für Argumente. D bindet Programmprofil, Netz, festen Kalenderstart und klassischen öffentlichen Schlüssel. M bindet die vollständige Zahlung mit einem 64-B-Digest. Der Operator || bezeichnet Verkettung. Die folgenden Tags haben vier Bytes. Es sind lokale Kennungen, keine Zuteilungen.

~~~text
a       = H("auth", D, u64(e), Outpoint(U), x, M)
t       = H32("scan", D, u64(e), x, a)
V(n)    = tagV || (a₀ || t₀) || … || (aₙ₋₁ || tₙ₋₁)       1 ≤ n ≤ 64
TxOut   = Betrag 0, OP_RETURN, genau ein minimaler Datenpush von V(n)
Ort     = u16(Ausgabeordinal) || [u8(Platz) nur bei n > 1]
~~~

1. Nur exakt passende Nicht-Coinbase-Outputs der drei abgeschlossenen Blöcke zählen. Das Skriptende muss mit dem Datenende übereinstimmen. Aus der Länge wird n abgeleitet. Unpassende Outputs sind für Q-Day unsichtbar und bleiben gewöhnliche Bitcoin-Daten. Die Trägertransaktion darf durch fremde Inputs finanziert sein. Es gibt keine neue Regel über deren Unterschrift.
2. Sortiere nach Blockhöhe, Transaktionsposition und Ausgangsposition, Index ab null. Zähle alle syntaktischen Kandidaten einschließlich Duplikaten. Ein Ausgabeslot zählt einmal, selbst wenn darin 64 Paare stehen. Beim optionalen gemeinsamen V/M-Decoder zählt dieselbe Ordnung über beide Typen. Die zugelassene Typmenge ist bei Protokollfestlegung unveränderlich zu definieren. Ein nachträgliches Hinzufügen eines Typs darf bestehende Ordinale nicht umnummerieren.
3. Der kleinste zulässige Output kostet 88 B. Bei höchstens 4.000.000 WU je Block passen in drei Blöcken höchstens 3·floor(1.000.000/88) = 34.089 solcher Outputs. Ein u16 genügt. Innerhalb des Outputs muss der Slot kleiner als n sein. Bei n = 1 ist er implizit null. Ohne Wurzeltyp könnte man auch alle sichtbaren Einzelpaare durchnummerieren. Die zweistufige Ortsangabe hält die Regel offen für M.
4. Der Full Node bestimmt e aus der Höhe von C, fordert eine Bestätigung von U vor 3e und prüft das zugehörige Zeitglied gegen das bei Empfang festgelegte Programm. Danach prüft er den vollständigen Zahlungsdigest, die klassische Signatur und am Ort genau das aus dieser C reproduzierte Paar (a,t). Das Ausgabeskript und das Fenster sind Konsensregeln. Lokale Mempool-Zeiten, Anbietername, Quittung und URI sind bedeutungslos. Eine eigenständige A erzeugt denselben V(1)-Output. Keine neue Ausgabe von A wird von C verbraucht.
5. Die Wallet mit dem zweiten Faktor erfasst **sämtliche** syntaktisch zulässigen Einträge vor Öffnung. Sie testet für jedes a den mit D, e und x errechneten Prüfwert t. Die Menge der erkannten a muss genau den selbst geprüften Sollwert enthalten. Identische Kopien zählen einmal. Die Zuordnung läuft über das gemeinsame Geheimnis aller Eingänge derselben Adresse. Bei unvollständiger Ansicht, unbekanntem Auftrag oder einem zweiten Treffer bleibt x verborgen.

**Vertrauensgrenze.** Der Dienst kann den Ausgang weglassen, unbestätigt lassen oder falsch schreiben. Das führt bei korrekt prüfender Wallet zur Nichtfreigabe. Ein Dienst kann keine zugelassene Regel für einen anderen Zahlungsempfänger wählen. Das setzt Geheimhaltung bis zum Schluss und kryptografische Bindung voraus. Das reine Nachsehen des eigenen Eintrags reicht zur Koordination mehrerer Geräte nicht. Ein Full Node kann die Gültigkeit einer einzelnen C ohne solche Wallet-Entscheidungen deterministisch prüfen. Das Einmaligkeitsversprechen für mehrere Geräte ist an korrekt handelnde Geräte gebunden.

### M als optionale Verdichtung mit sichtbaren Prüfwerten

Eine reine Kundenwurzel macht parallele Aufträge der anderen Geräte für eine wiederhergestellte Wallet unsichtbar. Ein Dienst könnte auch den Beleg für den zweiten Auftrag zurückhalten. Deshalb soll in einer Variante **M(n)** jeder einzelne Prüfwert sichtbar bleiben. M(n) bezeichnet hier den Outputtyp, M ohne Argument weiterhin den Zahlungsdigest. Die Baumtiefe d ist ceil(log₂ n), die Position i ist nullbasiert. Die folgende feste Ergänzung mit leeren Blättern vermeidet eine mehrdeutige Duplikatregel.

~~~text
Lᵢ    = H("bl", u8(i), aᵢ)                 i < n
Lᵢ    = H("pad", u8(n), u8(i))             n ≤ i < 2^d
Nₖ    = H("bn", u8(k), links, rechts)      k = 0 direkt über L
W     = H("seal", u8(n), Baumwurzel)
tᵢ    = H32("ms", Dᵢ, u64(e), xᵢ, W, u8(n), u8(i))
M(n)  = tagM || W || t₀ || … || tₙ₋₁         2 ≤ n ≤ 64
~~~

Die Teilnehmer können unterschiedliche D und x haben. Der einheitliche Einzelanker ist V(1). Slot und d legen die Richtungen und die Länge des Pfads fest. Der Node bildet aus a der konkreten C das Blatt und berechnet aus genau d 40-B-Geschwistern W. Er vergleicht W und den am Platz i eingetragenen tᵢ. Der Einzelnachweis verifiziert nur den Pfad des zugelassenen Platzes. Er bescheinigt weder Gültigkeit noch Belegung aller fremden Blätter. Für fremde, nicht einzeln geöffnete Teilbäume ist die Füllregel eine Erzeugervorgabe. Für die eigene Berechtigung sind der gebundene Wert n und i < n entscheidend.

**Zwei Interaktionen sind erforderlich.** Zunächst sendet die Wallet nur a. Der Bündler liefert n, i, W und den Pfad zurück. Der zweite Faktor prüft vor der Erzeugung von tᵢ, dass der eigene exakt genehmigte Wert an dieser Position zu W führt. Danach gibt er tᵢ für genau dieses W, n und i heraus. Erst damit kann der Anbieter den vollständigen OP_RETURN bilden. Vor der Öffnung muss die Wallet den Pfad besitzen und nach Bestätigung den exakten Output erneut prüfen. Liefert der Dienst eine beliebige Wurzel, darf kein Gerät sie blind mit einem Prüfwert versehen.

**Gemeinsamer Scan.** Bei Zulassung beider Typen bildet die Wallet eine einzige Menge. Für V ist der Treffer die Identität (V,a), für M die Identität (M,W,n,i). Exakte Wiederholungen derselben Identität werden zusammengefasst. Verschiedene Positionen, Wurzeln oder Typen gelten vorsorglich als Konflikt, selbst wenn zwei Anbieter denselben Auftrag eingearbeitet haben. Eine M-Freigabe verlangt die einzige passende Identität und den zuvor selbst geprüften Öffnungspfad. Auch wenn ein Gerät den anderen Auftrag nicht kennt oder kein Pfad mehr vorliegt, erkennt es dessen Marker. Beim Wechsel von einer schon markierten M-Gruppe auf V kann eine verspätete Doppelbestätigung daher die gesamte Periode sperren. Im Zweifel nächstes Zeitglied verwenden. Ein mehrfacher V-Auftrag mit exakt gleichem a hat diesen Nachteil nicht.

**Bedingtes Sicherheitsargument.** Für jede konsensgültige Ersteinlösung muss vor Freigabe in der festen Historie eine erkennbare Identität gestanden haben. Zwei abweichende Einlösungen desselben Geheimnisses erfordern entweder zwei erkennbare Identitäten oder eine alternative Öffnung derselben Identität. Im ersten Fall unterbleibt die Herausgabe durch jedes regelkonforme Gerät mit vollständiger Sicht. Im zweiten muss mindestens eine Bindung von Zahlung, Programm oder Baum versagen, sofern vor Schluss niemand x kannte und die zweite Berechtigung korrekt implementiert ist. Nach Schluss gibt es für dieses x keinen neuen zulässigen Aufnahmeblock. Daraus folgt keine allgemeine quantenkryptografische Reduktion. Eine absichtlich zu früh öffnende Wallet, falsche Schlüsselerzeugung oder ein kompromittierter zweiter Faktor fallen außerhalb der Aussage.

### Warum ein gewöhnlicher OTS-Zweig die gemeinsame Regel nicht stillschweigend erweitern darf

Ein potenziell gültiger Blattwert hinter einer unmarkierten Wurzel ist beim Scan unbekannt. Ein Inklusionsbeleg für die eigene Anmeldung schließt weitere Blätter zum gleichen x nicht aus. Werden aus demselben Backup zwei verschiedene Aufträge registriert, kann die spätere Freigabe von x beide früheren Aufträge verwendbar machen, falls die jeweiligen Beweisdaten vorliegen. Eine neue, nie angemeldete Zahlung würde auch dann die Bindung überwinden müssen. Die Anforderung an unabhängige Geräte ist jedoch stärker. Die Wallet kann aus einem intransparenten OTS-Anker allein keine vollständige Liste ableiten.

- **Bevorzugt** ist ein Anbieter mit demselben V-Ausgabeformat wie die Eigen-A. Für ihn genügt die normale Bitcoin-Erstellung. Ein OTS-Betreiber könnte diese Funktion zusätzlich anbieten. Sie ist keine Eigenschaft heutiger generischer Kalender.
- **Bedingt möglich** wäre ein Dienst, der früh einen prüfbaren Pfad zurückgibt und eine sichtbare positionsgebundene Identität im selben Aufnahmefenster trägt. Das erfordert eine Kooperation ähnlich M. Die zusätzliche Veröffentlichung und der längere Pfad müssen eingepreist werden. Ein Verweis auf eine spätere Webseite reicht nicht.
- **Eigenes abweichendes Sicherheitsprofil** für eine intransparente Wurzel müsste schon im Programm von U getrennt gebunden werden. Ein zweites verdecktes, pro Auftrag aus einem unabhängigen Schlüssel abgeleitetes 40-B-Öffnungsgeheimnis im Commitment würde etwa 10 vB in C kosten. Die Preisgabe eines Auftrags könnte dann einen anderen nicht allein über x öffnen. Zwei unabhängig autorisierende Geräte könnten aber immer noch beide Absichten selbst freigeben. Dieses Profil erfüllt die volle Koordinationsvorgabe nicht und wird zurückgestellt.

Eine bloße freie Wahl der schwächeren Prüfung mittels Witness-Byte unter demselben U würde die Zusage über alle erlaubten Wege aufheben. Das gilt auch bei Einbau eines technisch korrekten SHA-256-Parsers. Die im Abschnitt 2 bezifferten OTS-Beispiele sind deshalb ausschließlich Rechnungen zur Beleggröße und Interoperabilität.


## 4. Tatsächliche Kosten je Zahlung

### Zurechnung und Serialisierung

Ein Input verbraucht U, zwei Ausgänge bezahlen Empfänger und Wechselgeld. Beide 42-B-Sperrskripte bieten Platz für ein 40-B-Programm. Bei der Referenz mit zwei 34-B-Sperrskripten und einem normalen Taproot-Key-Path-Input mit 64-B-Signatur sind es **154 vB**. Ein solcher Input mit denselben zwei langen Zielen wie Q-Day ergäbe **170 vB**. Das trennt die Differenz der Ausgaben von der Differenz des Eingangs. Für die Zählung gelten [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki), [BIP 144](https://github.com/bitcoin/bips/blob/master/bip-0144.mediawiki) und [BIP 341](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki). Die Kryptografie und die Prüfung eines historischen Ankers sind vorgeschlagene neue Regeln.

~~~text
C Basis                               4 + 1 + 41 + 1 + 2·51 + 4 = 153 B
ein gepacktes Element                 Modus 1 + P 32 + σ 64 + Start 4 + x 40
                                      + 40·s + Ort 2 + Zusatz z = p B
p                                     143 + 40·s + z
Zusatz gegenüber der Basis            2 + 1 + Länge(CompactSize(p)) + p
Gewicht                               4·153 + 3 + Länge(CompactSize(p)) + p
C in vB                               ceil(Gewicht/4)

s = Zahl der Kalendergeschwister
z = 0 für V(1), 1 für V(n>1), 1 + 40·ceil(log₂ n) für M(n)
~~~

Der Ort ersetzt einen txid-Beleg, weil die Nodes eine jüngste, kanonisch sortierte Liste validierter Outputs führen. Die Liste ist ein zusätzlicher lokaler Konsenskontext. Die drei Blöcke können alternativ bei Bedarf ausgewertet werden. Das Ersparnis in C wäre ohne irgendeinen Zugriff auf diese Daten nicht begründet. Ein vB ist die gerundete virtuelle Transaktionsgröße. Einzelne OP_RETURN-Ausgaben sind Basisbytes und daher unvergünstigt. Bei Verteilung eines ganzen Outputs auf n verschiedene Aufträge entstehen Bruchteile in der Zurechnung. Eine Transaktion selbst hat ganzzahlige vB.

| Trägerformat | Output gesamt, B | C allein, vB | Anteil je Auftrag, vB | C + Anteil, vB |
|---|---:|---:|---:|---:|
| V(1), direkte Mitnahme | 88 | **291** | **88** | **379** |
| V(2) | 160 | 291 | 80 | 371 |
| V(4) | 307 | **291** | **76,75** | **367,75** |
| V(8) | 595 | 291 | 74,375 | 365,375 |
| V(64) | 4.627 | 291 | 72,297 | 363,297 |
| M(2) | 120 | 301 | 60 | 361 |
| M(3) | 152 | 311 | 50,667 | 361,667 |
| M(4) | 184 | **311** | **46** | **357** |
| M(8) | 315 | 321 | 39,375 | 360,375 |
| M(16) | 571 | 331 | 35,688 | 366,688 |
| M(64) | 2.107 | 351 | 32,922 | 383,922 |

Die Tabelle gilt für den bisherigen Kalender mit s = 10. C misst bei V(1) 702 Rohbytes und 1.161 WU, bei V(4) 703 B und 1.162 WU, bei M(4) 783 B und 1.242 WU. Dadurch bleibt die V-Position im Rundungsspielraum. Für V(1) sind es 76 B Payload, 79 B Skript und 88 B TxOut. V(4) hat 292 B Payload, 296 B Skript und einen dreibytebreiten CompactSize-Wert der Skriptlänge. M(4) hat 172 B Payload, 175 B Skript und einen einbytebreiten Längenwert. Allgemein sind es acht Byte Betrag, CompactSize der Skriptlänge, OP_RETURN, ein bis drei Byte Pushkodierung und die Nutzdaten. Die Tabelle enthält alle diese Felder.

**Wichtig für die Abrechnung.** Der Verursacher bezahlt hier rechnerisch nur die zusätzliche Datenlast. Für einen zusätzlichen Output ist ein möglicher Sprung des Outputzählers von 252 auf 253 mit weiteren zwei Basisbytes separat anzusetzen. Hatte der Dienst ohnehin denselben Output und fügt nur einen Datensatz hinzu, zählt für die streng marginale Rechnung die Differenz der Vorher- und Nachhergrößen. Von V(3) zu V(4) sind das 307−232 = 75 B. Von M(3) zu M(4) sind es 32 B. Der Durchschnitt pro Kunde ist eine andere sinnvolle Abrechnung. Bei einem schon finanzierten gleich langen OTS-Wurzeloutput kann die Differenz null sein. Ein zusätzliches Blatt kann dennoch die Pfade mehrerer Teilnehmer verlängern. Servicepreis und Gebührenpolitik werden in keiner Tabelle geschätzt.

**Erfolg und Ausfall.** Die Umlage setzt die Nutzung aller n Plätze voraus. Werden Kosten eines Sammeloutputs nur auf m tatsächliche Einlösungen verteilt, lautet der Anteil Ausgabegröße/m. Zwei tatsächlich bestätigte direkte Mitnahmen in verschiedenen Fenstern vor einer erfolgreichen C kosten im Referenzfall 291 + 176 = 467 vB. Ein dritter bezahlter Eintrag erhöht die Summe auf 555 vB. Eine unbestätigt bleibende C erzeugt keine Blockbytes. Eine schon aufgenommene Registrierung bleibt auch ohne C bezahlt. Parallel ausgesandte Träger können doppelt Kosten verursachen.

### Eigenständige A als getrennter Ausweichfall

Für A mit einem klassischen Taproot-Input, einem geschützten 42-B-Wechselgeldskript und V(1) gilt Basis = 51 + 51 + 88 = 190 B. Mit 68 Zusatzbytes sind es 258 B, 828 WU und **207 vB für die vollständige A**. Die 88 sind darin enthalten. Sie werden bei Addition von C kein zweites Mal berechnet. Das 34-B-Wechselgeldbeispiel hat A = 199 vB. Die stärkere Wechselgeldbindung im Hauptbeispiel ist ab der korrekten Aufnahme hilfreich. Ein kompromittierter klassischer Input gefährdet weiterhin das eigene Finanzierungsguthaben, die Bestätigung und das noch nicht bestätigte Rückgeld. Für die Ausgabe von U gewährt seine Signatur keinerlei Ersatzberechtigung.

| Kalenderfall | C allein | Fremder V(1) zusätzlich | C + V(1) | Eigen-A komplett | Eigen-A + C |
|---|---:|---:|---:|---:|---:|
| Referenz oder spätes Zeitglied | 291 | 88 | **379** | 207 | **498** |
| Frühes Zeitglied mit drei Geschwistern | 221 | 88 | **309** | 207 | **428** |
| Frühes Zeitglied mit einem Geschwister | 200 | 88 | **288** | 207 | **407** |

Alle Zahlen in vB mit exakt einem bezahlten Anker. Mit dem kürzeren Rückgeldskript in A sinken die letzten Werte auf 490, 420 und 399. Alternativ kann ein Beteiligter seine eigene ohnehin geplante Zahlung als Träger verwenden. Dann gilt wieder die Spalte des zusätzlichen V(1)-Outputs. Eine freie Wahl der Finanzierung des Trägers ist mit der Ausgaberegel von U vereinbar. Der reguläre Referenzfall mit Eigen-A hat nur zwei vB Reserve bis 500. Weitere Inputs oder Versuche können das Ziel überschreiten. Bei einer Eigen-A, die erst nach einem fehlgeschlagenen Eintrag in derselben Periode gestartet wird, bleibt für ihre tatsächliche Bestätigung unter Umständen zu wenig Zeit.

### Entscheidung zur Größe der Gruppen

In der geprüften Menge n ≤ 64 erreicht M den günstigsten Gesamtwert bei **vier**. Die technische Ursache ist der Sprung der Pfadlänge bei jedem Überschreiten einer Zweierpotenz. Für M(4) spart der Träger 30,75 vB je Kunde gegenüber V(4). Der zusätzliche Pfad in C kostet 20 vB im Hauptprofil, also netto 10,75 vB Einsparung. Bei den frühen 200-vB-C kostet er wegen des CompactSize-Sprungs 21 vB, also netto 9,75 vB Einsparung. V(4) bleibt die einfachere Wahl, wenn mehrere Teilnehmer bereits feststehen. Bei sehr engen Fristen ist V(1) ohne Warten auf weitere Teilnehmer sinnvoll. Die größte Gruppe minimiert bei V die Stückkosten innerhalb dieser Auswahl. Es gibt keinen Grund, auf 64 Teilnehmer zu warten, um gegenüber V(4) noch rund 4,45 vB pro Auftrag zu sparen.

Für beide Formate gilt der Unterschied zwischen Konsens und Relay. [Bitcoin Core 30.0](https://bitcoincore.org/en/releases/30.0/) erhöhte den voreingestellten Datenträgerumfang und gestattet mehrere OP_RETURN-Ausgaben. Einzelne Betreiber können andere Grenzen verwenden. V(1) bleibt unter 83 Skriptbytes, größere Listen und M überschreiten die frühere verbreitete Einstellung. Die 64 Plätze sind ein lokaler Studienparameter. Die Berechnung erfordert keine Zusicherung über die Aufnahme durch bestimmte Miner.


## 5. Wie nahe C an eine gewöhnliche Bitcoin-Transaktion kommt

### Was ein externer Dienst am Nachweis ändern kann

Die Mitnahme in einer anderen Transaktion spart vor allem die eigene Gebührenfinanzierung. Gegenüber der vollständigen Eigen-A werden bei V(1) die 119 vB für die Finanzierung und das Rückgeld entbehrlich. Der Kalenderbeweis von U bleibt zunächst gleich. Bei den hier festgelegten Feldern kann man die Daten einer vollständigen C wie folgt trennen.

| C mit zwei langen Zielen | Rohbytes | WU | vB | Aufpreis gegenüber 170 vB mit gleichen Zielen |
|---|---:|---:|---:|---:|
| Taproot-Key-Path-Input, zwei kurze Ziele | 205 | 616 | 154 | andere Ziele |
| Taproot-Key-Path-Input, zwei lange Ziele | 221 | 680 | 170 | 0 |
| Regulär, zehn Geschwister | 702 | 1.161 | **291** | +121 |
| Früh, drei Geschwister | 422 | 881 | **221** | +51 |
| Früh, ein Geschwister | 340 | 799 | **200** | +30 |
| Alle Geschwister bereits im Datenträger | 300 | 759 | 190 | +20, Verlagerung |

Bei zwei 34-B-Zielskripten sinken die Q-Day-Werte um je 16 vB, also etwa von 200 auf 184 vB. Dann fehlt diesen Ausgaben die hier gerechnete 40-B-Programmbindung. Eine Transaktion mit nur einem 42-B-Ziel würde im Vergleich der Q-Day-Reihen 51 vB einsparen. Für das Urteil über den Schutz von Zahlung und Rückgeld ist die Rechnung mit zwei langen Zielen maßgeblich.

### Eigener Entwurf mit kurzen Pfaden zu Beginn des Kalenders

Die nützliche Anregung aus [SHRINCS und der Diskussion der Baumformen](https://github.com/SHRINCS/shrincs-bip/blob/main/SHRINCS.md) ist eine vorgegebene ungleiche Weglänge. Die folgenden Parameter und Ketten sind **eigene** Studienvarianten. Die kurzen Öffnungen werden nach Zeit und unbekümmert um die Anzahl bisheriger Zahlungen verbraucht. Ein Guthaben, das lange ruht, hat bei seiner ersten Ausgabe regelmäßig den langen Pfad. Die Form ist schon in U festgelegt. Die Wallet kann nicht beim Ausgeben einen günstigen Weg aussuchen.

| Profil | Zahl der Zeitwerte | Modelljahre ab Start | Früher Abschnitt ab Start | frühe C | spätere C | Schritte maximal früh / spät |
|---|---:|---:|---:|---:|---:|---:|
| 01, gleichmäßig | 2.095.104 | 119,50 | kein Sonderfall | 291 | 291 | 2.048 / 2.048 |
| 05, linkes Blatt | 2.097.152 | 119,62 | 12.288 Blöcke, ca. 85,33 Tage | **200** | 291 | 4.096 / 4.096 |
| 06, Präfix 000 | 1.835.008 | 104,67 | 6.144 Blöcke, ca. 42,67 Tage | **221** | 291 | 2.048 / 2.048 |
| 07, kürzeres erstes Segment | 1.834.240 | 104,62 | 3.840 Blöcke, ca. 26,67 Tage | **221** | 291 | 1.280 / 2.048 |

Alle Zeiten setzen rechnerisch 600 Sekunden je Block voraus. Die drei Blöcke der Anmeldung gehen der Einlösung voraus. Die Tageszahlen bezeichnen die Zahl der zugewiesenen Perioden mal drei Blockintervalle. Die Werte sind keine Garantie ab einem beliebig späten Geldeingang. Maßgeblich ist für jedes Profil der fest einprogrammierte Start e₀. Das frühere grobe Starterraster aus der SHRINCS-Akte wäre für die Kurzpfade unzweckmäßig. Für 06 und 07 kann es sogar den Resthorizont unter 100 Jahre drücken. Das Ausgabeprogramm ist vor dem Empfang festzulegen, etwa mit dem nächsten vollständigen Fenster bei der Adresserzeugung. e₀ wird mit dem Adressindex gesichert. Für volle 100 verbleibende Modelljahre muss der erste praktisch nutzbare Index spätestens bei 341.904, 343.952, 81.808 bzw. 81.040 liegen. Der Start darf bei erneuter Zahlung an dasselbe Programm nicht verschoben werden.

**Profil 05.** D wie bisher mit Profilbyte 05. Das linke Kind der Wurzel ist direkt der Segmentkopf j = 0. Das rechte ist ein vollständiger Baum mit neun Ebenen, Positionen 0 bis 510 für j = 1 bis 511, Position 511 für das Reserveblatt. Jedes Segment hat 4.096 rückwärts erzeugte Glieder. Die inneren Knoten des rechten Baums heißen im Modell H("fast-node",D,u8(k),u16(i),links,rechts), die Wurzel H("fast-root",D,links,rechts). Bei j = 0 wird nur der rechte Hash als Geschwister übertragen. Bei späteren j und in der Reserve sind es neun Geschwister und das linke Blatt. Das Modell prüft beide Übergangsseiten sowie alle rechten Pfade. Die neue Form verdoppelt die längste Kette. Pro früher C entfallen gegenüber 01 neun Geschwister und zwei Längenbytes, daher 362 WU weniger. Bei V(4) beträgt der marginale Gesamtaufwand 276,75 vB, bei M(4) 221 + 46 = 267 vB. Die kleinste C und der kleinste Gesamtwert gehören damit zu verschiedenen Trägerformen.

**Profil 06.** D erhält den Wert 06 als Profilkennung. Das Präfix 000 vom Wurzelknoten an ist Blatt für Segment 0. Die nicht mehr benötigten 128 Vollbaumplätze werden dadurch ersetzt. Auf den Positionen 128 bis 1.022 liegen die Segmente j = 1 bis 895, also Position j+127. Auf 1.023 liegt dasselbe Reservekonzept wie im Profil 01. Für das kurze Blatt beginnen die Verknüpfungen mit k = 7 und verwenden k = 7, 8, 9. Der vollständige Rest beginnt mit k = 0. Alle Segmente haben 2.048 Werte. Das erste Blatt beansprucht 128 von 1.024 gleich tief gedachten Plätzen. Ein noch kürzeres Blatt auf Tiefe zwei belegte 256 Plätze. Dann blieben nur 768 lange Plätze einschließlich der Reserve, zusammen maximal 768 Zeitsegmente. Für 100 Jahre sind bei 2.048 Werten mindestens 857 Segmente erforderlich. **Drei Geschwister sind daher das Minimum für das erste Blatt in dieser speziellen Klasse** mit maximaler Tiefe zehn, separatem Reserveblatt und höchstens 2.048 Werten je Segment. Diese Grenze gilt weder für andere Kryptografie noch für beliebige Vorabdaten.

**Profil 07.** Gleiche Gestalt wie 06 mit Profilbyte 07, aber nur 1.280 Zeitgliedern im ersten Segment. Für a = e−e₀ < 1.280 gilt j = 0, r = a, sofern a ≥ 0. Danach j = 1 + floor((a−1.280)/2.048) und r = (a−1.280) mod 2.048, mit j ≤ 895. Der Kettenendwert von Segment 0 hat Index 1.280. Die Verkürzung soll die Arbeit eines maximal gefüllten Blocks begrenzen. Sie reduziert keine Hashbreite. Mit direktem Eintrag ergeben sich 309 vB, mit V(4) **297,75 vB** und mit M(4) 241 + 46 = 287 vB während der frühen Phase. Alle 897 Pfade und die Übergänge wurden im Modell geprüft.

In allen drei Versuchen wird die Programmkennung in D gebunden und die Gestalt folgt aus dem Profil und dem Zeitindex. Bei einer Realisierung müssen die Kennungen und die Zuordnung der Ausgabezweige verbindlich im Programmkontext getrennt werden. Die Kennungen 01, 05, 06 und 07 sind keine reservierten Bitcoin-Versionen. Die Reserve verlangt unverändert den klassischen und den unabhängigen SLH-Nachweis, hat zehn Geschwister, kostet 7.744 vB und erfordert weder x noch einen Träger. Ihr Verifikationspfad zur jeweiligen Programmwurzel folgt der vorab gewählten Baumform. Das ist keine nachträgliche Änderung einer vorhandenen Adresse. Das echte Signaturpaar wurde bei der Referenz 01 getestet, bei 05–07 die Hashpfade mit Testwerten.

### Die Gewichtsersparnis und die Prüfarbeit gehören zusammen

Eine Obergrenze für vollständige Zwei-Output-C ist floor(4.000.000/Gewicht). Diese isolierte Rechnung vernachlässigt Blockrahmen, Coinbase und fremde Transaktionen. Sie vergleicht dieselben Zahlungsformen und ist kein Zeitbenchmark. Die Anmeldungen stammen aus früheren Blöcken.

| Fall | C je Block höchstens | maximale Kettenschritte in diesem Vergleich |
|---|---:|---:|
| 01 | 3.445 | 7.055.360 |
| 05 früh | 5.006 | 20.504.576 |
| 05 spät | 3.445 | 14.110.720 |
| 06 früh | 4.540 | 9.297.920 |
| 07 früh | 4.540 | 5.811.200 |

**Herleitung für 07.** Bei 1 Input und mindestens 1 Output ist selbst mit leerem Zielskript die Basisgröße B ≥ 60 B. Das kurze Profil benötigt 4B + 269 WU, das lange 4B + 549 WU. Ihr Quotient steigt mit B und beträgt wenigstens 509/789. Identische Zusatzbytes für Bündelung erhöhen den Quotienten weiter. Da 1.280/2.048 = 0,625 < 509/789, gilt für alle diese Größen 1.280/(4B+269) < 2.048/(4B+549). Das belegt eine niedrigere maximale **Kettenschrittzahl pro WU** des frühen Abschnitts als beim langen Pfad. Die absolute Zahl der Signaturen, einzelner Digests, Listenabfragen und weiterer Prüfungen pro Block kann dennoch wachsen. Dieses Ergebnis ist kein Beweis gleicher Gesamtkomplexität oder Laufzeit. 07 ist deshalb ein Kandidat für die nächste Implementierungsprüfung, 01 bleibt Referenz.

### Was durch bloße Verlagerung möglich wäre

Legt man k der zehn 40-B-Geschwister direkt zum Eintrag in OP_RETURN, kann ein Full Node sie dort statt in C lesen. Die Modellrechnung setzt eine je Profil feste Auswahl und Reihenfolge voraus. Dieselben Hashwerte kosten dort viermal so viel Gewicht. Mit den jeweiligen Push- und Längengrenzen ergeben sich für einen sonst ohnehin verfügbaren Einzelträger

| Verlagerte Geschwister | C in vB | Zusätzlicher Output in vB | Gesamt in vB |
|---:|---:|---:|---:|
| 0 | 291 | 88 | 379 |
| 1 | 281 | 128 | 409 |
| 4 | 251 | 248 | 499 |
| 5 | 241 | 291 | 532 |
| 9 | 200 | 451 | 651 |
| 10 | 190 | 491 | 681 |

Damit ist eine 190-vB-C als reine Rechengröße darstellbar. Der Händler oder Dienst muss wesentlich mehr veröffentlichen, die Daten werden früher sichtbar und verknüpfbar, und der Gesamtaufwand überschreitet das Ziel. Die Alternative wird verworfen. Auch das Auslagern eines Pfads in eine nicht konsensgebundene Datei scheidet aus. Die Größen hier sind konstruktive Beispiele und bedingte Untergrenzen für bestimmte Formate, keine mathematische Mindestaussage über alle möglichen Bitcoin-Protokolle.


## 6. Konsensänderung, Ressourcen und Ausfälle

**Bestehender Teil.** Der Träger kann eine gewöhnliche Bitcoin-Transaktion mit einem Datenträgeroutput sein. Im geprüften Stand von Bitcoin Core 30.0 klassifiziert [Solver](https://github.com/bitcoin/bitcoin/blob/v30.0/src/script/solver.cpp#L167-L172) OP_RETURN mit nachfolgendem Push-only-Teil als NULL_DATA. Die [Policy-Prüfung](https://github.com/bitcoin/bitcoin/blob/v30.0/src/policy/policy.cpp#L125-L138) rechnet die Skriptgrößen auf das lokale Datenträgerbudget an. Eine neue Bedeutung gibt es erst bei der späteren Ausgabe eines entsprechend eingerichteten U. Die Grundfunktionen des Trägers benötigen keine Freischaltung von SHRINCS und keine Änderung des Blockheaders, der Coinbase oder des Gebührenmodells.

**Neuer Teil.** Für U ist ein Softfork-Entwurf mit neuem nativem Witness-Programm und expliziter Ausgaberegel erforderlich. Das heutige Bitcoin-Skript stellt den hier beschriebenen historischen Lookup nicht bereit. Festzulegen sind Programmkennung, Hashkodierung, die beiden Ausgabezweige einschließlich SLH-Prüfung, maximale Rechenarbeit, Betrags- und Zahlungsdigest, exakte Ausschlussregeln für fehlerhafte Belege, Ankererkennung und die Höhenarithmetik. Die minimal empfohlene Implementierung aktiviert ausschließlich die V-Familie und ein Kalenderprofil. Die Reserve ist eine eigene Konsensfunktion an U. Keines der Bytebeispiele bedeutet, dass es heute schon eine auf Bitcoin durchgesetzte Q-Day-Adresse gibt.

| Aufgabe | V | Zusätzlich bei M |
|---|---|---|
| Extraktion pro neuem Block | kanonische Push- und Längenprüfung, ordinales Einreihen | zweiter fester Typ und Anzahl aus Länge |
| Je C zur Ankerprüfung | O(1)-Zugriff bei Offsettabelle, a und t prüfen | Blatt, höchstens sechs Baumebenen und ein Abschluss-Hash für W, positionsgebundener Prüfwert |
| Je Wallet vor Öffnung | alle sichtbaren Paare der drei Blöcke prüfen | zusätzlich alle sichtbaren Plätze zu ihren jeweiligen W prüfen |
| Unmittelbarer Bedarf des Dienstes | ein Datensatz, keine weitere Mitwirkung nach Aufnahme | Pfad aushändigen und Prüfwert einsammeln, bevor gesendet wird |
| Nicht erforderlich | txindex der gesamten Kette, Dienstanfrage, neue Headerdaten, Signaturvertrauen zum Anbieter | keine Historie aller früheren Gruppen und keine .ots-Laufzeitumgebung |

**Begrenzter Speicher.** Maximal sechs Blöcke für die vorige abgeschlossene und die gerade gefüllte Periode. Beim V(1)-Spezialfall liegen höchstens 4.908.816 B reiner Paardaten an, siehe Abschnitt 8 der SHRINCS-Akte. Bei V und M zusammen lassen sich die tatsächlich serialisierten passenden TxOuts in höchstens 6.000.000 B halten. Ein Beispiel für einen kompakten Index sind maximal 68.178 Vierbyte-Offsets über beide Perioden, also 272.712 B dazu, zusammen höchstens etwa 5,98 MiB vor Verwaltungs- und Arbeitsspeicher. Diese getrennten Maxima sind absichtlich großzügig. Für drei Blöcke liegt die Obergrenze der V-Paare bei floor(3.000.000/72) = 41.666. Für einen gemischten Bestand gilt wegen der mindestens 32 B je sichtbarem Platz höchstens 93.750. Deshalb adressiert der u16-Ort den Output und der kleine Zusatzindex den Platz. Eine Konsensschleife über alle Marker je C ist nicht vorgesehen. Die Wallet kann ihren Scan beim Einlesen fortschreiben, muss aber den Abschluss aller drei Blöcke erkennen.

**Synchronisation.** Ein Node mit vollständiger Blockvalidierung reproduziert die Reihenfolge auch Jahre später. Frühere OP_RETURN-Daten stehen nicht im aktuellen UTXO-Set. Pruning erfordert einen persistenten Puffer oder genügend jüngste validierte Blöcke. Der isolierte Start von einem UTXO-Snapshot benötigt ergänzende verifizierte Historie. Mempool und Cache müssen die nächste zulässige Höhe berücksichtigen und beim Periodenwechsel neu entscheiden. Ein einmal positives Skriptresultat darf die explizite historische und zeitliche Prüfung nicht ersetzen.

**Zensur und Wiederholung.** Wer keine passende Bestätigung oder keinen vollständigen Beleg hat, öffnet nicht. Wer x nach dem Schluss freigibt, kann an derselben Zahlung festhalten, solange ihr Fenster offen ist. C bindet die Gebühren über den Zahlungsinhalt. Eine neue Zahlung mit geänderten Outputs oder Beträgen ist nur mit eigener Autorisierung möglich. Für eine neue Periode muss die Wallet den nächsten passenden Wert und den neuen Vorfahrenhash verwenden. Eine veröffentlichte und dauerhaft liegen gebliebene C verliert die Gültigkeit. Ein Blockfund des Trägers nach Fristende verlängert sie nicht. Unbeschränkte Zensur kann jede Bitcoin-Ausgabe verhindern. Die unabhängige Reserve beseitigt das Risiko des endlichen Kalenders und die Abhängigkeit von einem kooperierenden Zeitdienst, keine universelle Aufnahmegarantie.

**Datenschutz.** V zeigt Gruppierung, individuelle Hashwerte und ggf. identische Wiederholungen. M zeigt Zahl und Marker der Teilnehmer. Ein Anbieter kann Einreichungen auf Netzwerkebene verbinden. Eine spätere C macht ihren Anker auffindbar. Die Verwendung eines externen Dienstes rechtfertigt keine Annahme der Anonymität. Dem Anbieter dürfen vor Schluss weder der Zeitwert noch Vorstufen, aus denen dieser rekonstruierbar ist, mitgegeben werden.

## 7. Prüfnachweise, Status und Übernahme

Im Projektordner mit Python ab 3.9 und aktiven Assertions. Alle Daten sind synthetisch oder öffentlich. Es ist kein Dienstaufruf und keine Transaktion erforderlich.

~~~sh
python3 -B output/qday_timestamping_20261215.py output/ietf-draft-08-D5-vector1.ots
python3 -B output/qday_traeger_20261215.py
~~~

- [Größen- und OTS-Programm](../10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_timestamping_20261215.py) mit [Protokoll](../10-Benchmarks/Results/Timestamping-Results-2026-12-15.txt). Es importiert die Kodierung aus [dem Q-Day-Grundmodell](../10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_shrincs_20261215.py). SHA-256 des Prüfprogramms ist `a2023ee7ac856fb45f1784fc1d77a54553e61a11a72323b5076dcf0aaf5e4248`. Der Pfadtest erlaubt genau den veröffentlichten [Binärvektor](../10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/ietf-draft-08-D5-vector1.ots) aus dem [IETF-Entwurf, Ausgabe 08, D.5, Vektor 1](https://www.ietf.org/archive/id/draft-fassbender-scitt-time-anchor-08.txt). Die Base64-Darstellung des öffentlichen Prüfmusters wurde zu unveränderten Binärbytes dekodiert. Kontrollhash siehe Abschnitt 2. Der Test zählt die Operationen, kontrolliert die Hashwerte, rekonstruiert den Teilpfad und prüft Änderungen von Richtung und letztem Argument. Es ist kein universeller OTS-Parser.
- [Kodierungs- und Baumprüfung](../10-Benchmarks/Models-2026-12-13-to-2026-12-15/output/qday_traeger_20261215.py) mit [erstem Protokoll](../10-Benchmarks/Results/Carrier-Results-2026-12-15.txt) und [Ergänzung für 1.280 Schritte](../10-Benchmarks/Results/Short-Path-1280-2026-12-15.txt). SHA-256 des erweiterten Programms ist `6523e13f42c71e1db1f3a5f3898a4fe24cf9c550e33e23d4be7f64aadb8a9a5e`. Die erste Protokolldatei entstand vor dem Zusatzversuch. Die aktuelle Fassung ruft beide Varianten auf. Sie verwendet TEST und TESM als reine Testkennungen, kodiert TxOuts, prüft 2.080 V- und 2.079 M-Plätze, kanonische Längen, Richtungen, Positions- und Belegänderungen, exakte Kopien und gemischte Konflikte. Das Modell übergibt synthetische Blockreihenfolgen, keine vollständigen Bitcoin-Blockdateien. Es testet die Trägerregel getrennt von der U- und Signaturprüfung.
- Die [echte BIP-340- und SLH-Signaturprobe](../10-Benchmarks/Results/Reserve-Results-2026-12-15.txt) sowie deren genaue Grenzen stehen in Abschnitt 9 der [SHRINCS-Akte](../11-Related-Work/SHRINCS-Comparison-2026-12-15.md). Im Grundprofil wurde die Reihenfolge der beiden Ausgänge vertauscht und eine gültige neue klassische Signatur über die geänderte Zahlung berechnet. Die unveränderte historische Berechtigung genügte dann nicht. Die Reserve war nach Ablauf ohne Zugriff auf den periodischen Testseed noch benutzbar. Die Tests enthalten keine reale Geldbewegung und keine Implementierung der SHRINCS-Signatur.

**Ergebnis nach Belegstufe.** Die vB-Werte, die sechs gegen drei Bestätigungsblöcke, die Anzahl der Plätze und die kurzen Baumformen folgen aus den angegebenen Regeln und wurden nachgerechnet. Der OTS-Vektor ist eine konkrete Fallstudie. Die Koordination über die sichtbaren Prüfwerte ist eine bedingte Konstruktion. Die Gesamtbindung bei vielen Nutzern und adaptiver Freigabe, die konkrete Quantensicherheit, die Leistungsgrenzen von Bitcoin Core und die rechtzeitige Belieferung durch einen realen Betreiber sind offen. Eine ungeprüfte Übernahme einer beliebigen 32-B-OTS-Wurzel oder kleinerer SHRINCS-Hashwerte ist damit nicht begründet.

**Nächste Forschungsschritte in Reihenfolge**

1. Genau ein reguläres Profil mit V(1…64) und unabhängiger Reserve in einer zweiten Implementierung nachbauen. Den Übergang zwischen Anmelde- und Ausgabeblöcken, Pruning, Snapshot-Start und Gebührenänderung mit vollständigen Blockdaten prüfen. Den gemeinsamen Scan aller Geräte separat testen. Eine Konkurrenz auf zwei verschiedenen U mit gleichem Programm gehört zu den Pflichtfällen des Modells.
2. Zeit zur vollständigen Blockprüfung für Profil 01 und 07 messen, einschließlich Signaturen, größter Gruppen, minimaler Outputgröße und ungültiger Einlieferungen. Die Zahl der Hashschritte ist nur ein Kostenindikator. Erst danach über eine Übernahme von 07 entscheiden.
3. Für eine Dienstintegration das minimale V-Protokoll veröffentlichungsreif beschreiben. Erforderlich sind Annahme von (a,t), eine exakte Zielperiode, eine Bestätigung ohne Vertrauenswirkung und rascher Zugriff auf Blockdaten. Die Möglichkeit einer vor Veröffentlichung gelieferten OTS-Teilroute und ihre tatsächliche Laufzeit getrennt empirisch prüfen. Kein existierender Dienst wurde beauftragt oder auf Leistung getestet.
4. Eine gemeinsame kryptografische Analyse für Reserveschlüssel, adaptive Veröffentlichung aufeinanderfolgender x, die sichtbaren t-Werte, Gruppenbildung, viele Programme und die Hashbreiten erstellen. Den zweiten Trägertyp M erst bei ausreichend nachgewiesenem Nutzen und tragbarer Interaktion in eine Spezifikation aufnehmen.

**Übernahmeentscheidung am 15.12.2026.** Öffentlich sichtbare V-Einträge auf einer ohnehin stattfindenden Transaktion haben Vorrang. V(1) und V(n) lassen sich mit einem Decoder abbilden. Die Eigen-A nutzt exakt dieselbe Regel. Die Nummer 01 bleibt die Forschungsreferenz. 07 ist die aussichtsreichste hier geprüfte Variante für kleinere frühe C bei begrenzter Kettenarbeit. Ein vollständiger Wechsel der Architektur oder des Reserveverfahrens ist durch die Ergebnisse nicht gerechtfertigt.

