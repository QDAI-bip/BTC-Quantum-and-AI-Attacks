# 11 · Die tatsächliche Bestätigungshöhe als Grenze des offengelegten Wissens

## Warum A kein Datum mehr braucht

Die Vorarbeiten verwendeten die Blockchain als geordnetes Register oder als Uhr für im Voraus festgelegte Intervalle. Hier bestimmt Bitcoin durch die Aufnahme von A selbst, **welchen Teil ihres geheimen Wissens Alice später freigibt**. Eine Öffnung zur tatsächlichen Höhe h kann für frühere Höhen geeignet sein. Für jede spätere Höhe fehlt mindestens ein Urbild. Auch bei beliebig langer Verzögerung von C kann ein späterer Beleg diese Bedingung nur unter Bruch der angenommenen Hashgrenzen erfüllen.

Dies ist eine Alternative zur authentischen Erstwahl mit anderer Änderungssemantik. Sie vermeidet eine globale Aussage über alle früheren Kandidaten. A muss hierfür einen **noch unspent Beleg-Output V** erzeugen. C verbraucht den geschützten Haupt-Coin U und diesen Beleg gemeinsam. Der Node weiß für beide Coins aus der UTXO-Sicht, welche Beträge, Scripts und Bestätigungshöhen sie haben. Der Preis sind ein zusätzlicher Input in C, eine zweite geschützte Programmrolle für V und eine einmalige, sorgfältig gesicherte Offenlegung. [Bitcoin Core v32.1, Coin::out und Coin::nHeight](https://github.com/bitcoin/bitcoin/blob/v32.1/src/coins.h#L35-L54).

## Alice und Bob in der einfachsten Form

Für ein Gedankenexperiment genügen kleine absolute Blockhöhen. H ist ein getrennter SHA-256-Kettenschritt. Alice erzeugt aus einem einzigen hochentropischen, vom Bitcoin-Schlüssel unabhängigen Endwert x_N eine Kette x_{j−1}=H(x_j). Nur Alice kennt die Werte. Sie übergibt dem Zahler ausschließlich das fertige native Programm R für U. Es bindet ihren gewöhnlichen Public Key P und **verbirgt** x₀ unter einem weiteren Hash. Alice verwendet den Lock einmalig.

1. Bei Höhe 100 erhält sie U über 100.000.000 sat. Sie hat noch keinen Empfänger gewählt.
2. Später wählt sie 60.000.000 sat für Bob und 39.999.000 sat geschütztes Wechselgeld. Ein eigener weiterer Coin über 2.000 sat finanziert A. A zahlt 1.000 sat Gebühr und erzeugt V über 1.000 sat. C verwendet beide Coins und zahlt damit 2.000 sat Gebühr. Alices Nettogebühr über A und C beträgt 3.000 sat. Der Beleg finanziert einen Teil von C.
3. Alice berechnet einen Hash über den genauen Zahlungseffekt einschließlich u, der Beträge und aller Ausgaben. Sie berechnet mit einem aus x₀ abgeleiteten Schlüssel einen MAC darüber. Der MAC ist das 32-Byte-Programm von V. **A enthält weder die künftige Höhe noch einen öffentlich nutzbaren Freigabeschlüssel.** Die Vorberechnung erfordert die geplante Höhe nicht.
4. A wird im Block 137 bestätigt. Erst jetzt weiß Alice, dass sie x₁₃₇ braucht. Sie prüft den realen Beleg, ihren Zweig, die geplante Zahlung und die Sicherheitsmarge. Sie veröffentlicht C mit P, x₁₃₇ und gewöhnlicher Signatur.
5. Der Node liest Höhe 137 des ausgegebenen V, hasht x₁₃₇ genau 137-mal, prüft den Lock von U und den neu berechneten MAC von V. Er prüft zusätzlich die gewöhnliche Signatur über das echte C. Er braucht weder den alten Blockkörper noch einen Nachweis, welche anderen Registrierungen es gab.
6. Eve lernt jetzt x₀ und kann einen korrekten MAC für sich selbst erzeugen. Wird ihr Beleg im Block 145 bestätigt, müsste sie x₁₄₅ vorlegen. Dazu fehlen ihr acht Urbildschritte. Für einen schon in Block 130 aufgenommenen Beleg könnte sie x₁₃₀ berechnen. Dort hätte aber **vor der Öffnung** eine passende Verpflichtung auf ihre Zahlung stehen müssen. Ein beliebiger Platzhalter genügt unter den unten präzisierten Annahmen nicht.

Die Ein-Ketten-Version zeigt das Prinzip. Eine lange Kette ab Genesis wäre als Standardprofil für die Blockvalidierung zu teuer. Eine begrenzte Darstellung derselben für Sicherheit nötigen Ungleichung folgt weiter unten.

## Prädikat ohne Zirkelschluss

Es gelten eindeutige feste Feldlängen, getrennte SHA-256-Tags für jede Rolle und Version, Bitcoin-Wire-Kodierung von Outpoints, Werten und Outputvektoren, der Genesis-Hash G als Netzwerkkennung und P als 32-Byte-x-only-Key. u bezeichnet den konkreten Funding-Outpoint. H_tag ist ein Tagged Hash. U und V sind zwei **eindeutig verschiedene** neue native Witness-Programmformen ohne schwächeren Spend-Pfad. Ihre Versionen werden hier nicht vergeben. m ist die Zahl der Ketten. Im Gedankenexperiment ist m=1.

    W = x[0,0] || … || x[m−1,0]
    R = H_lock(G || P || W)
    K = H_key(G || P || u || W)
    E = H_effect(G || u || value(U) || value(V) || version(C)
                 || locktime(C) || sequence[0] || sequence[1]
                 || serialize_all_outputs(C))
    Q = HMAC-SHA256(K, Domäne || E)

    U.scriptPubKey = Programm_U(R)
    V.scriptPubKey = Programm_V(Q)
    C.vin          = [u, v]                      genau in dieser Reihenfolge
    Witness(U)     = [P, Öffnung[0], …, Öffnung[m−1], sig64]
    Witness(V)     = []                          nur im gemeinsam geprüften Paar

Die beiden Eingänge müssen unterschiedliche, tatsächlich existierende Coins des Elternzweigs sein. Native scriptSigs sind leer. Anhänge und zusätzliche Witness-Elemente sind ausgeschlossen. Standardregeln einschließlich Finalität und Coinbase-Reife gelten weiterhin. Die Festlegung von E bindet sämtliche Outputs mit Anzahl, Beträgen, Scriptlängen, Scripts und Reihenfolge als kanonischen Vektor. Sie bindet den geschützten Outpoint u und beide Eingangswerte. Sie lässt gezielt den Outpoint v und das Script von V aus. Diese wären sonst von Q selbst abhängig. Die genaue Identität eines durch einen gleichwertigen Beleg ersetzten V ist daher kein autorisiertes Zahlungsmerkmal. Ein anderer Beleg muss dieselbe Prüfung einschließlich Betrag, MAC und tatsächlicher Höhe bestehen. Die gewöhnliche Signatur bindet **beide tatsächlichen Outpoints und Scripts**.

### Was jeder Node durchsetzen müsste

1. Ein Input vom Typ U oder V erzwingt die **gesamte** Paarprüfung. Weder ein isolierter V-Spend noch ein beliebiger fremder U-Input mit ungeprüftem Beleg ist gültig. Die gemeinsame Prüfung von P und sig64 ist auch für das Ausgeben von V zwingend. Für V gibt es keinen Pfad allein mittels neu signierter Transaktion. Neue Konsenssemantik ist erforderlich.
2. Aus der aktuellen Coins-Sicht beziehe h_U, h=h_V und beide Prevouts. Verlange h_U < h ≤ Höhe(Elternblock) und Höhe(Elternblock)−h ≥ k, ohne Unterlauf. Für das logische Prinzip genügt die frühere Inklusion. k ist eine wählbare zusätzliche Sicherheitsmarge mit einer vor der Veröffentlichung notwendigen Wallet-Regel. Ein gleichzeitiges Erzeugen und Ausgeben im selben Block ist ausgeschlossen.
3. Berechne die kanonischen Indizes d_j(h) ausschließlich aus h. Wende auf die erhaltene Öffnung je Kette genau d_j Schritte in der korrekten Domäne an. Verwende die Ergebnisse als W. Prüfe R aus dem echten U, dann K, E und Q gegen das echte V. Die Wallet darf W bis zur ersten Offenlegung auch keinem Rechnungsersteller, Descriptor-Dienst oder Cosigner mitteilen.
4. Prüfe BIP340.Verify(P, D₀(C), sig64) mit BIP-341-DEFAULT-Nachrichtenschema für Input 0, ext_flag 0, ohne Annex, über den vollständigen realen Kontext. Eve darf diese Prüfung immer bestehen können. Sie ist für jede Ausgabe notwendig. Bei einem neuen Witness-Typ wäre die Anwendung dieser Nachricht ausdrücklich zu definieren. [BIP 340](https://bips.dev/340/), [BIP 341](https://bips.dev/341/), [HMAC](https://www.rfc-editor.org/rfc/rfc2104).

## Begrenzte Arbeit für den ganzen heutigen Höhenbereich

Ein Beispiel verwendet drei Stellen in Basis B=2048. Ein einziger frischer 32-Byte-Seed erzeugt über getrennte HMAC-Ableitungen die Endwerte dreier Ketten. Für das betrachtete Höhenformat 0 bis 2³¹−1 sind die maximalen Indizes L₀=2047, L₁=2047, L₂=511. Kettenindex, Schrittnummer und Version sind getrennt und eindeutig kodiert.

    x[j,L_j] = PRF(Seed, Domäne || G || j)
    x[j,i−1] = H_step(G || j || i || x[j,i])
    d_j(h)   = floor(h / B^j) mod B
    h        = d₀ + B·d₁ + B²·d₂
    Öffnung  = (x[0,d₀], x[1,d₁], x[2,d₂])

Zur Prüfung läuft i jeweils von d_j hinunter bis 1. Ein Index 0 gibt den entsprechenden Kettenanfang direkt frei. Vorher ist die Verkettung W ausschließlich unter dem Lock gebunden. Festes m, kanonische Ziffern, eindeutige Domänen, weite vorzeichenfreie Zwischenwerte und Zurückweisung nicht darstellbarer Höhen sind erforderlich. Der konkrete Zahlenraum folgt dem 31-Bit-Feld des betrachteten Core-Coin. Das ist keine Garantie für künftige Formate. Die größte Zahl der Kettenschritte in diesem Profil ist 4.605 pro Spend, zuzüglich Lock-, MAC-, Effekt- und Signaturprüfung. Auch ein ungültiger Spend kann Aufwand erzwingen. Diese Grenze ist noch kein zulässiges Blockbudget. [Core v32.1, Höhenfeld](https://github.com/bitcoin/bitcoin/blob/v32.1/src/coins.h#L42-L54).

**Beispiel mit Übertrag.** Bei h=950.123 sind die Ziffern von niedrig nach hoch (1.899, 463, 0). Ein späterer Beleg auf 950.272 hat (0, 464, 0). Eve kann die erste Kette bis 0 zurückrechnen. Die neue zweite Stelle 464 verlangt ein unbekanntes Urbild der Stelle 463. Die niedrigere erste Stelle kompensiert das fehlende Urbild nicht.

**Allgemeine Ableitung.** Unter der Annahme gerichteter Einwegketten mit eindeutiger Bindung von W ist aus einer einzelnen Öffnung d nur ein Vektor e mit e_j ≤ d_j für alle j erzeugbar. Wegen B^j > 0 gilt dann

    h′ − h = Σ_j (e_j − d_j) B^j ≤ 0.

Jede echt spätere Höhe muss mindestens eine Stelle erhöhen, selbst bei beliebigem Übertrag. Manche früheren Höhen sind ebenfalls nicht erreichbar. Für das Ziel genügt die einseitige Inklusion. Die drei Ketten brauchen eine unabhängige Quelle und drei verdeckte abgeleitete Werte. Die Ein-Ketten-Form braucht genau einen Kettenwert im Witness. Es gibt keine vorausgewählten Zahlungsperioden. Die Positionsdarstellung jeder möglichen Höhe ist eine feste Regel, die konkrete Höhe bestimmt der einschließende Block.

**Einordnung.** Die gerichtete Offenlegung verwandter Schlüssel kennt man aus TESLA und zeitgestützter Hash-Authentisierung. Die Verwendung von Ziffern und Hashketten erinnert an Winternitz. Hier werden keine Ziffern der Zahlungsnachricht mit einer Prüfsumme signiert. Jeder kann mit derselben Öffnung für beliebige Zahlungen neue MACs berechnen. Die Zahlung gilt nur in Verbindung mit der nicht nachträglich wählbaren Höhe des tatsächlich verbrauchten Belegs. Funktional wird zeitgestützt authentifiziert. Die Öffnung belegt eine gerichtete Berechtigung für Höhen und ist für sich keine öffentlich fälschungssichere Signatur der Zahlung. Eine allgemeine kryptografische Neuheit wird nicht beansprucht. [RFC 4082, TESLA](https://www.rfc-editor.org/rfc/rfc4082.html), [RFC 8391, WOTS+](https://www.rfc-editor.org/rfc/rfc8391.html#section-3.1), [FawkesCoin](https://jbonneau.com/doc/BM14-SPW-fawkescoin.pdf).

[Angriffsprüfung, Mehrfachoffenlegung und Grenzen](../07-Security-Research/Height-Rule-Review-2026-12-11.md)
