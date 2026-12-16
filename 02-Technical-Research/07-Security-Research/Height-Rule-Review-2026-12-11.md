# 12 · Sicherheitsargument und Gegenbeispiele zur Höhenregel

## Was genau bewiesen wird

Betrachtet wird das [Paar U und V](../04-Authorization-and-Timing/Confirmation-Height-2026-12-11.md). Eine Zahlung ist über den dort definierten wirtschaftlichen Effekt identifiziert. Der Angreifer kennt sämtliche gewöhnlichen Spend-Schlüssel, kann eigene Registrierungen und Blöcke im Rahmen der Kettenannahme beitragen und sieht auch unbestätigte oder abgebrochene Öffnungen. Er erhält Rechenarbeit nach Offenlegung. Das Sicherheitsziel umfasst keine Vertraulichkeit, keine Bestätigungsgarantie, keinen Schutz einer ungesicherten Gebührenquelle und keine Sicherheit der erhaltenen Coins beim Empfänger.

**Zeitpunkte.** τ ist das erste mögliche Bekanntwerden des MAC-Schlüssels K oder hinreichender Daten zu seiner Berechnung. Die ehrliche Wallet hat zu diesem Zeitpunkt einen vollständig geprüften Beleg V in Höhe h, einen bis einschließlich h als stabil vorausgesetzten Präfix und genau einen Öffnungsvektor d(h) zur Veröffentlichung. Reserven, die sich darüber hinaus öffnen lassen, bleiben privat. Die Wallet hat vor τ nur Belege für erlaubte Effekte erstellt. Schon weitergegebene, aber von Alice zurückgezogene A-Entwürfe sind dabei kritisch. Die Sicherheit gilt für die Menge der tatsächlich vorher autorisierten Effekte. Eine Garantie für exakt Bob setzt voraus, dass nur der Bob-Effekt passend vorbereitet wurde.

**Kryptografische Voraussetzungen.**

1. W und K sind vor τ trotz öffentlichem R, offenem P, gewöhnlichem Schlüssel, eigenen Vorarbeiten und beobachteten Q nicht wirksam ermittelbar. Die erste korrekte Öffnung kann Eve vorher nicht erzeugen. Das setzt ein frisches, hochentropisches, nur von Alice erzeugtes Geheimnis für diese eine Coin-Instanz voraus.
2. Der Lock bindet eindeutig P und W. Ketten unter verschiedenen Domänen und Indizes sind sicher getrennt. Aus einer Öffnung für d lässt sich auch bei Kenntnis aller Anfänge und aller zugehörigen MACs kein gültiger Vektor mit einer größeren Komponente erzeugen. Das umfasst alternative Pfade zu denselben Anfängen und vorab erarbeitete Treffer. Es ist eine konkrete gerichtete Einwegannahme, keine Folgerung allein aus dem Namen SHA-256.
3. Die kanonische Effektabbildung bindet die gewollten Zahlungsfelder. Nach Offenlegung von K findet Eve zu keinem vor τ fixierten relevanten Programm Q eine erfolgreiche Öffnung auf einen ungebilligten Effekt. Das umfasst selbst gewählte Zielwerte, fremde echte Programme, vorab versuchte Schlüssel, Kollisionen und die nachträgliche Suche über viele Zahlungstexte. Die Paarprüfung erzwingt echte vorherige Coins und ihre korrekten Höhen. Es gibt keine öffentliche Umdeutung eines V als anderen frei ausgebbaren Programmtyp.

**Satz unter diesen Voraussetzungen.** Jeder auf einem Zweig mit dem geschützten Präfix akzeptierte Spend von U hat einen gebilligten Effekt.

* Vor τ fehlt Eve bereits eine korrekte Öffnung von U. Ein vorher abgesendetes vollständiges C verschiebt nach Definition τ nach vorn.
* Ab τ sei V′ der von der konkurrierenden Transaktion wirklich verbrauchte Beleg. Für h′=height(V′)>h verlangt die eindeutige Stellenzerlegung eine Komponente e_j>d_j. Die zweite Voraussetzung schließt die zugehörige Öffnung aus.
* Für h′≤h stand Inhalt und Wert von V′ vor τ im über alle relevanten Zweige gemeinsamen Präfix fest. Das gilt auch bei h′=h für sämtliche Transaktionen desselben Blocks. Die dritte Voraussetzung schließt die erfolgreiche Öffnung einer früher feststehenden Verpflichtung auf einen anderen Effekt aus.

Beide Höhenfälle sind vollständig. Auch beliebig langes Zurückhalten von C verschiebt die Grenze h nicht. **Die Ordnungs- und Höhenimplikationen sind bewiesen.** Die Sicherheitsannahmen über Ketten, MAC-Bindung, Präfix und Wallet lassen sich daraus nicht ableiten. Das Verfahren ist ein theoretischer Kandidat.

## Welche Stärke die alte Belegmenge erfordert

Ein beliebiges V′ kann einen reinen 32-Byte-Zielwert tragen. Der Angreifer darf nach Kenntnis von K nach einer passenden Nachricht suchen. Ein vorher fixiertes Paar aus Digest und Tag wäre einfacher zu analysieren. Im idealisierten Modell einer zufälligen 256-Bit-Abbildung mit M vorab feststehenden verschiedenen Zielwerten und q klassischen frischen Auswertungen auf ungebilligten Nachrichten beträgt die Vereinigungsabschätzung höchstens min(1,Mq/2²⁵⁶). Das beschreibt nur den idealisierten Suchanteil bei unabhängigem Verhalten der frischen Auswertungen. Es ist keine Schranke für beliebige reale HMAC-Schlüsseloffenlegung mit Vorarbeit oder Quantenabfragen. Ein öffentlich gespeicherter Digest zusätzlich zum Tag würde die Wahl nach Offenlegung einschränken und vergrößerte den Beleg. Die Frage bleibt offen. [RFC 2104, Konstruktion und übliche MAC-Rolle](https://www.rfc-editor.org/rfc/rfc2104).

**Wichtig für die Erstwahl.** Ein prunender Node muss hier keine frühere ungültige Eintragung ausschließen. Er benötigt nur die gerade vorgelegten unspent Inputs. Auch Milliarden früherer Falscheinträge können keinen exklusiven Registrierungsplatz besetzen. Sie vergrößern die Zielmenge und potenziell das allgemeine UTXO-Set. Ein unbrauchbares A kann einen wertbehafteten Beleg hinterlassen. Dieser Speicher- und Geldverlust bleibt real.

## Das stärkste Gegenbeispiel zur Mehrfachnutzung

Schreibe kleine Höhen zur Veranschaulichung dezimal, mit der niedrigen Ziffer zuerst. Eine erste Öffnung für 19 gibt (9,1) preis. Eine zweite Öffnung für 20 gibt (0,2) preis. Eve kann daraus (9,2) für **29** zusammensetzen. Sie kennt K bereits seit der ersten Öffnung. Falls 29 noch erreichbar ist, kann sie dort einen eigenen passenden Beleg bestätigen lassen und ihn nach Reife nutzen. Selbst ganz ohne Ziffernmischung reicht eine zweite vollständige Öffnung für eine nach τ entstandene Höhe, wenn Eve dort mit bekanntem K selbst einen Beleg anbringen konnte.

Im Allgemeinen seien d^(1),…,d^(r) die geleakten Vektoren für dieselben Anfänge. Mit richtiger Kettentrennung ist die abwärts abgeschlossene Menge der ableitbaren Vektoren durch ihre komponentenweisen Maxima beschrieben.

    m_j = max_l d_j^(l)
    h_max = Σ_j m_j B^j

Für den rechteckigen Wertebereich aus 11 ist h_max selbst darstellbar. Eine konservative Mehrfachregel würde verlangen, dass **schon bei τ** der stabile Präfix mindestens h_max umfasst und sämtliche vorher gebilligten Effekte weiterhin gestattet sind. Nachträgliches Warten bis h_max ist wirkungslos, da Eve inzwischen K kennt. Der einfache Entwurf erlaubt deshalb nur eine einzige Öffnung je Lock, auch bei Backups, Adresskopien, RBF, abgebrochenen Signieranfragen und Forks. Identisches Wiederveröffentlichen ist zulässig. Dieses Verhalten kann eine Wallet sichern. Der Konsens kann geheime Lecks oder Veröffentlichungen auf fremden Zweigen nicht erkennen.

## Angriffs- und Betriebsfälle

| Situation | Entscheidung |
| --- | --- |
| Eve stellt zuerst einen nutzlosen Beleg für U her. | U bleibt frei. Ein Beleg mit abweichendem Programm oder Wert besetzt keinen Platz. Es gibt keine Such- oder Wartepflicht für fremde Einträge. |
| Eve kopiert A, stellt einen identischen V mit eigenen Mitteln her oder platziert ihn früher. | Wo eine zulässige Öffnung möglich ist, ist derselbe gebilligte Zahlungseffekt nötig. Die Wallet sollte den selbst finanzierten konkreten V wählen, um ihn nicht zurückzulassen. Kopien sind kein zusätzlicher Grund für weitere Öffnungen. |
| Eve versucht V allein zu verbrauchen oder ihn mit einem eigenen U zu koppeln. | Die gemeinsame Regel verbietet Einzelverbrauch. Eine andere Paarung müsste Q mit anderem u und anderer Bindung öffnen. Für die Verfügbarkeit von V ist auch die Härte einer solchen alternativen Paaröffnung bei vom Angreifer gewähltem eigenen Schlüssel erforderlich. |
| Eve manipuliert Betrag, Ziel, Wechselgeld, Gebühren, Reihenfolge oder anderen gebundenen Kontext. | Der Node berechnet E aus der tatsächlichen Transaktion neu. Die gewöhnliche Signatur kann erzwungen oder ersetzt werden. Die frühere Zahlungsbindung muss trotzdem passen. |
| Eve kennt nur den klassischen Schlüssel und kann A vor Bestätigung durch eine andere Verwendung des separaten Gebühreninputs ersetzen. | Klassische Gebührenmittel können gestohlen oder blockiert werden. U bleibt geschützt. Ohne eigene verfügbare Finanzierung für A gibt es keinen garantierten Betrieb dieses Profils. |
| Der korrekte Beleg kommt erst Monate später in die Kette. | Die erstmalige Öffnung richtet sich nach der tatsächlichen Höhe. Vorher darf keine probeweise Öffnung an einen externen Teilnehmer gelangen. Es gibt keine Frist, die durch diese Verzögerung abläuft. |
| Die Registrierung steht, Alice ändert vor der Öffnung ihre Meinung. | Ein anderes A ist technisch möglich. Ein früheres gültiges A kann mit einer späteren Öffnung ebenfalls benutzbar werden. Es zählt kein letzter Wille. Nur vorher fortgeltend erlaubte Effekte oder ein einzelnes A erfüllen das strikte Profil. |
| Eve erzwingt nach Offenlegung einen anderen Beleg in demselben Block wie A. | Der bereits feststehende Block muss dafür ersetzt werden. Bei erhaltenem Präfix ist ein neuer Eintrag selbst in derselben Höhe unmöglich. |
| Gleiche Genesis, aufgespaltene Kette oder identische Einzahlungen. | Die Bindung an G und u verhindert übliches Replay über andere Netzkennungen oder andere Outpoints. Ein gemeinsamer Präfix mit identischem U und V ermöglicht dieselbe autorisierte Zahlung. Bei Abweichung vor V gilt die Präfixannahme möglicherweise nicht mehr. |

## Reorg und Wiederherstellung

**Vor der ersten Öffnung.** Verschiebt sich A, kann die Wallet den tatsächlichen neuen Beleg und ggf. eine andere Höhe wählen. Das funktioniert, weil Q keine Blockhöhe enthält. Sie muss alle früher abgegebenen Zahlungsautorisierungen berücksichtigen.

**Nach der ersten Öffnung.** Bleibt der Präfix durch h erhalten, kann der Node nach Rücknahme von C beide Coins wieder prüfen. Die Wallet kann exakt dieselbe Zahlung neu einreichen. Bei Verlust von V durch einen tieferen Reorg kann Eve mit bekanntem K einen eigenen Beleg in einen ersetzten Block auf h setzen und Alices Öffnung wiederverwenden. Selbst die Wiederaufnahme des ehrlichen A in demselben Ersatzblock schließt die Aufnahme des bösartigen Belegs daneben nicht aus. Ein Reorg zurück zu einem neuen V auf höherer Höhe ist kein Anlass, eine neue Öffnung zu veröffentlichen. Im Extremfall bleibt U ohne sicheren normalen Ausweg stehen.

**Nach Verlust der Wallet.** Die Ausgangswerte sind aus dem frischen Seed rekonstruierbar. Der Seed allein sagt nicht, welche Öffnung jemals außerhalb des aktiven Zweigs bekannt wurde. Erforderlich sind zudem der klassische Schlüssel, Outpoints, ursprünglicher Zahlungstext, konkrete Öffnungshöhe und ein gegen Zurücksetzen geschützter Offenlegungsstatus. Diesen Status vor Auslieferung des ersten sensitiven Witness dauerhaft setzen, auch bei mehreren Geräten. Bei unsicherem Zustand keine weitere Öffnung. Eine bloße Online-Abfrage des aktiven UTXO-Sets kann ein früheres Mempool-Leck nicht widerlegen.

**Strukturelle Grenze nach vollständiger Offenlegung.** Wenn Eigentümer und Eve für einen auf demselben Zweig frei wählbaren Änderungsweg dasselbe Wissen besitzen und beide gültig signieren können, kann Eve jeden nur hierauf gestützten Änderungsalgorithmus für ein eigenes Ziel ausführen. Freie einseitige Neubestimmung braucht deshalb weiteres verborgenes Wissen, vorab gebundene Alternativen oder eine zusätzliche historische Asymmetrie. Das gilt auch für eine als Recovery bezeichnete Abkürzung. Eine Gebühr innerhalb eines ausdrücklich gebilligten Bereichs ist als solche Alternative formulierbar. Ein neuer freier Empfänger fällt nicht darunter.
