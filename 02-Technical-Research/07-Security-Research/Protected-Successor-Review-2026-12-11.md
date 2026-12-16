# 10 · Wann der geschützte Nachfolger trägt und wann er scheitert

## Sicherheit im Erfolgsfall

Für den [direkten Übergang](../../03-Development-History/09-Discarded-Approaches/Protected-Successor-2026-12-11.md) gelte eine einzigartige ehrliche Einrichtung mit verborgenem Kettenende und korrekten, vollständig durchgesetzten Regeln. Eve kann jederzeit gewöhnliche Signaturen erzeugen. Die Wallet hat vor der ersten Preisgabe von sᵢ genau den gewünschten Aktiv-Coin mit dem vorgesehenen Betrag, P, tᵢ und qᵢ auf ihrem Zweig überprüft. Es gibt keine geleakte spätere Öffnung. Dieser Coin bleibt Teil des bestätigten Verlaufs auf allen relevanten Zweigen. Die folgenden kryptografischen Annahmen gelten für die gesamte beobachtete Menge von Kettenwerten, Locks und Registrierungen.

* Der Hash-Lock hat keine für Eve erreichbare zweite Öffnung. Aus sᵢ ist kein noch verborgenes tᵢ₊₁ bestimmbar. Insbesondere reichen weder der gewöhnliche private Schlüssel noch vorbekannte Kettenwerte für das nächste Urbild aus.
* Vor Offenlegung ist sᵢ aus tᵢ, den übrigen öffentlichen Werten und gewählten Nachrichten praktisch nicht bestimmbar. Nach Offenlegung kann Eve zu einem bereits festgelegten korrekten qᵢ keinen anderen Zahlungseffekt finden, der dieselbe Prüfung besteht. Das ist eine Bindungsannahme **bei bekannt gewordenem MAC-Schlüssel**. Normale MAC-Unfälschbarkeit vor Veröffentlichung allein beweist sie nicht.

**Fallunterscheidung.** Der alte Coin kann bei erhaltenem Übergang kein zweites Mal ausgegeben werden. Für den neuen Coin gibt es zwei Möglichkeiten. Ein C muss unter derselben Öffnung denselben gebundenen Effekt erzeugen. Ein weiteres A setzt ein noch unbekanntes Urbild oder einen Bindungsbruch voraus. Damit kann Eve den erhaltenen richtigen Aktiv-Coin auch nach beliebig langer Verzögerung von C weder umlenken noch selbstständig ersetzen. Vor Offenlegung scheitert ein unmittelbares C am Geheimnis. Schon im Ausgangszustand kann der Besitzer nur der gefälschten Signatur ohne t₁ kein A veranlassen. Eine bloße Kopie eines freigegebenen A darf dieselbe geschützte Ausgabe bewirken.

**Eigenständiger Zeitbeitrag.** Unmittelbar nach Offenlegung kann Eve q′ für ihren eigenen Effekt bilden. Wäre der Vorgänger noch frei, könnte sie mit tᵢ und gültiger Signatur genau diesen konkurrierenden Nachfolger erzeugen. Seine vorherige bestätigte Ausgabe schließt das aus. Der Sicherheitsbeitrag kommt von der Unvereinbarkeit zweier Ausgaben desselben alten Coins auf einem stabilen Zweig. Eine bestimmte Zahl von Sekunden ist entbehrlich.

## Adversariale Folgen

| Verlauf | Ergebnis und Bedingung |
| --- | --- |
| Eve sendet beliebige frühere OP_RETURN-Daten, kopierte Locks oder frei erzeugte Nachfolger mit eigenem Input. | Sie verändern die von Alices Funding-Outpoint ausgehende Kette nicht. Die Wallet verfolgt die tatsächlich ausgegebenen Outpoints. |
| Eve kennt tᵢ aus dem Mempool, setzt einen eigenen P, einen eigenen frei wählbaren Kettenanker, ein zweites Ziel oder eine höhere Gebühr ein. | Die explizite Vorgängerbindung, genau ein erzwungener Folgeoutput und der feste Wert schließen diese Ausgaben aus. Die gewöhnliche Signatur allein würde sie zulassen. |
| Eve setzt mit kopiertem tᵢ ein beliebiges q′ zuerst durch. | Der Übergang ist zulässig und kann die Gebühr verbrauchen. Alice darf bei einer Abweichung kein C für diesen Coin veröffentlichen. Sie kann eine weitere geschützte Einschreibung versuchen, soweit Urbilder und Wert verfügbar sind. |
| Eve unterdrückt A, bis Alice denselben Versuch für einen anderen Empfänger erneut anbietet. | Beide Angebote für diesen Vorgänger bleiben im Umlauf. Vor jeder Öffnung muss Alice den konkreten bestätigten Coin kontrollieren. Weder der Mempool noch die zuletzt signierte Variante legen ihn fest. |
| Eve kopiert C oder erzwingt neue gewöhnliche Signaturen. | Derselbe Effekt bleibt möglich. Abweichende Outputs und Beträge verletzen die historische Bindung. Unter einem unveränderten Aktiv-Coin kann Eve ohne neues Urbild keinen anderen Zustand erzeugen. |
| Ein Reorg entfernt nur C. | Bei erhaltenem Aktiv-Coin ist die Wiederholung desselben Effekts möglich. Nach Unterschreiten der Mindesttiefe ist erneut zu warten. |
| Ein Reorg entfernt nach Offenlegung das zugehörige A. | Der Vorgänger kann wieder verfügbar sein. Eve setzt ihr eigenes q′ ein, lässt den Nachfolger reifen und öffnet ihn. Eine erneute Wartefrist nach dem Leak repariert das nicht. |

## Das Rückwärtsleck bei Wiederholung

In der linearen Kette gilt H(tᵢ₊₁)=sᵢ. **Schon die Veröffentlichung des nächsten A ist ein Reveal für den bisherigen Zustand.** Das hat drei Folgen.

1. War qᵢ eine genuine frühere Freigabe an Bob, kann Eve beim Versuch eines Wechsels zu Carol bereits vor Bestätigung des Wechsels Bob auszahlen. Auch ein nie veröffentlichtes ursprüngliches C ist unter dem unterstellten Schlüsselbruch rekonstruierbar, sofern Eve die dafür nötigen Zahlungsdaten kennt. Im Gegenbeispiel kennt sie diese. Eine Erneuerung ist kein garantierter Widerruf.
2. Hat Eve qᵢ vorab willkürlich gewählt, kennt Alice im Allgemeinen die dazu versuchten Nachrichten nicht. Mit Bekanntgabe von tᵢ₊₁ kennt Eve sᵢ und kann gegen **ihren selbst gewählten alten Tag** nach beliebigen Auszahlungen suchen. Für die Wiederholung wird daher zusätzlich die Härte eines vor der Schlüsselöffentlichkeit gewählten Zielwerts bei nachträglich wählbarer Nachricht benötigt. Ein einfacher Verweis auf Unfälschbarkeit eines MAC ist auch hier unzureichend. Die feste Digest/Tag-Paarung des ursprünglichen Vorrangmodells hatte diesen Nachteil in dieser Form nicht.
3. Ein Reorg, der das alte A nach dem Erscheinen von tᵢ₊₁ entfernt, macht den alten Vorgänger mit bekanntem sᵢ angreifbar. Das gilt auch bei abgebrochenem oder nie bestätigtem Erneuerungsversuch. Die Wallet muss die Stabilitätsprüfung vor jede solche Nachricht setzen.

## Gegenmaßnahme bei erforderlichem Wechsel vor Reveal

Aus einem einzigen unabhängigen Masterwert lassen sich über domänengetrennte PRF-Aufrufe pro Coin und Versuch getrennte Auszahlungswerte aᵢ ableiten. Aus einem weiteren getrennt abgeleiteten verdeckten Endknoten und diesen Werten berechnet Alice rückwärts

    b_i = H_pay(a_i)
    z_i = H_node(b_i || z_{i+1})
    Start = H_start(G || P || z_1)
    Aktiv_i = H_active(G || P || b_i || z_{i+1} || q_i)
    q_i = HMAC(a_i, Domäne || G || P || b_i || z_{i+1} || E_i)

Die Domänen dieser Variante sind von der linearen Variante getrennt. Das erste A öffnet z₁ als (b₁,z₂). Das nächste A öffnet z₂ als (b₂,z₃) und legt zur Rekonstruktion des bisherigen Aktiv-Locks auch b₁ und q₁ vor. Allgemein muss der Node den alten Lock, den neuen Lock und die Werterhaltung zusammen prüfen. C legt aᵢ und zᵢ₊₁ vor, rekonstruiert bᵢ und die echte Zahlungsbindung. P und eine gültige gewöhnliche Signatur bleiben bei allen Übergängen Pflicht.

Das Öffnen des nächsten Knotens gibt unter PRF- und Hashannahmen **keinen** früheren aᵢ preis. Damit entfällt das Rückwärtsleck für noch geheime Auszahlungswerte. Ein bislang unveröffentlichtes C kann trotz bekanntem früherem Zahlungswunsch nicht allein durch den Änderungsversuch ausgelöst werden. Ein bereits öffentliches aᵢ eröffnet weiterhin ein Rennen mit C. Eine fremde Vorwegnahme mit falschem q bleibt möglich. Diese Variante hat genau eine unabhängige Geheimquelle, benötigt aber funktional getrenntes, weiter verborgenes Wissen und weitere Witness-Daten. Sie ist nur bei entsprechendem Änderungs- oder Wiederherstellungsbedarf gerechtfertigt.

## Grenze der Verfügbarkeit und der Gebühren

Für N vorbereitete Öffnungen und V₀ sat kann ein Angreifer, der jeden einzelnen veröffentlichten Übergang vorwegnehmen kann, spätestens nach N Fehlbelegungen die Reserve erschöpfen. Bei f>0 begrenzt zusätzlich Vᵢ=V₀−i·f die Zahl nutzbarer Schritte. Er kann jede von Alice geöffnete Stufe höchstens einmal im aktiven Zweig verbrauchen. Ohne neue Öffnung kann er keine selbsttätige Gebührenspirale auslösen. Eine Folge von endlich vielen Vorwegnahmen genügt trotzdem zur dauerhaften Sperre. Das ist stärker als die bloße Möglichkeit fortgesetzter Zensur. Die Wallet sollte Preisgabe und Gesamtbudget entsprechend begrenzen. Ein Besitzer mit verlorenem Endwert oder erschöpfter Reserve hat keinen geheimen Ausweg.

Ein fester autorisierter Übergangspreis verhindert ungewollte Gebührensteigerungen. Ein branchenweit festes f ist kein tauglicher langfristiger Gebührenmarkt. Ein bindendes Maximalbudget erlaubt einem Angreifer immer den höchsten freigegebenen Betrag. Eine wertgleiche Übertragung mit zusätzlichem eigenem Gebühreninput ist eine andere zulässige Kostenverteilung, benötigt aber weitere Mittel und neue Prüfregeln. Der Ein-Input-Vergleich unterstellt den festen Preis. Die Freigabe von t autorisiert diese Ausgabe auch bei einem falschen q. Wer jede solche Gebühr für einen erfolglosen Versuch ausschließt, muss dieses Profil verwerfen.

**Urteil.** Der Ansatz macht die Prüfung klein und schützt beim erhaltenen richtigen Übergang vor Umleitung. Fremde Frühmeldungen ohne das aktuell von Alice freigegebene Übergangsmaterial sind unschädlich. Den vollständigen Schutz der authentischen Erstwahl gegen beliebig viele ungültige Einträge erreicht er bei gezielter Vorwegnahme im Mempool nicht. Eine erfolgreiche Wahl in genau zwei Transaktionen ist bedingt. Die Festlegung eines Entnahmeziels in einem erzwungenen Nachfolger hat Verwandtschaft mit Vault-Entwürfen. Die hier benötigte Sicherung gegen einen vollständig gebrochenen klassischen Schlüssel ist eine zusätzliche Aufgabe. [BIP 345, Trigger und Recovery](https://bips.dev/345/).
