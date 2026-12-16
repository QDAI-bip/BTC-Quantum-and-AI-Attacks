# 8 · Wie viel Historie braucht ein prunender Node?

## Stand der Idee

Das Grundschema des früheren Berichts hat einen sehr nahen Vorläufer. Boris Nagaev beschrieb am 20. Juli 2025 die Auswahl nach dem frühesten gültigen MAC über eine TXID, einschließlich der Schwierigkeiten bei Speicherung und Gebührenänderung. Dort dient der noch verdeckte Public Key als MAC-Schlüssel. Hier wird der gewöhnliche Schlüssel als vollständig kompromittiert angenommen. Deshalb braucht dieses Verfahren einen unabhängig verborgenen Wert. Der allgemeine Vorrangsatz, die folgende Aufwandsgrenze und die Alternativen untersuchen genau diese Variante. [Bitcoin-Dev, Beitrag von Boris Nagaev im Thread „Against Allowing Quantum Recovery of Bitcoin“](https://groups.google.com/g/bitcoindev/c/uUK6py0Yjq0).

## Enge untere Schranke für das ursprüngliche Modell

Nehmen wir n frühere, verschiedene Kandidaten für u und einen vom Spender bezeichneten echten Treffer an Position n+1. Das Modell liefert dem Prüfer vor der Öffnung keinen verlässlichen Hinweis, welche anderen Kandidaten echt sind. Nach der Öffnung erhält er diese Antwort nur durch jeweils eine Anfrage an das abstrakte Prädikat v_s. Die Fragen dürfen adaptiv sein.

**Satz im Abfragemodell.** Für fehlerfreie Anerkennung des bezeichneten ersten Treffers sind im schlechtesten Fall n frühere Klassifikationen nötig.

**Beweis.** Betrachte den Lauf mit ausschließlich negativen Antworten vor Position n+1. Überspringt der Prüfer Position j, hat der Lauf dieselben beobachteten Antworten in einem zweiten Fall mit einem echten abweichenden Digest an j. Die richtige Auswahl ist dort anders. Auch für eine zufällige Stichprobe von höchstens q verschiedenen Positionen existiert bei einem einzelnen versteckten Treffer eine Position mit Entdeckungswahrscheinlichkeit höchstens q/n. Dies folgt durch Summieren der Prüfungswahrscheinlichkeiten über alle n Positionen im rein negativen Lauf. Ein Angreifer kann seine eigene späte Anmeldung nach Öffnung gültig machen. Ein akzeptierender Node darf deshalb den einzelnen ausgelassenen früheren positiven Treffer nicht für entbehrlich halten.

**Reichweite.** Das ist eine Worst-Case-Aussage für die vorgegebene Schnittstelle. Weder ein allgemeiner Speicherbeweis für SHA-256 noch ein Ausschluss von Vorverarbeitung, speziellen authentisierten Datenstrukturen oder beweisgestützter Auswertung folgt daraus. Bei realen MACs hängen Antworten, Schlüssel und Recordbytes zusammen. Wer diese Struktur ausnutzt, muss zeigen, wie der Node *vor* der Öffnung korrekt zusammenfasst oder *danach* das Ergebnis verifiziert.

## Was ein prunender Node konkret tun könnte

**Vollständige Liste.** Bei Connect Records in Blockreihenfolge ausgeben, nur für im Elternzustand lebende geschützte Coins berücksichtigen, pro u anhängen. Vor dem Ausgeben den Elternzustand lesen. Beim Verbrauch die Liste einschließlich Wiederherstellungsdaten für den Disconnect behandeln. Bei kurzem Reorg genau die Wirkung der betroffenen Blöcke rückgängig machen. Tiefere Reorgs können wie ein Neuaufbau Daten erfordern. Pruning der Blockkörper hält diese Zusatzdaten nicht automatisch vor. Ein optionaler TX-Index genügt nicht.

**Kleine Bindung mit vollständigem Zeugen.** Eine konstruktive, aber begrenzte Alternative speichert pro aktuell lebendem geschütztem Coin nur den authentisierten Verlauf. Für jeden Kandidaten in kanonischer Reihenfolge ist p_i seine Position und r_i seine vollständige kanonische Nutzlast.

    b_0 = H_init(G || u || Fundingkontext)
    b_i = H_step(b_{i-1} || encode(p_i,r_i))

Der Node berechnet b_i selbst beim Connect. C liefert sämtliche Schritte ab b_0 bis zum behaupteten ersten Treffer a und alle weiteren Schritte bis zum gespeicherten Ende. Er verifiziert den Endwert und sucht den ersten Treffer in den offengelegten Schritten. Eindeutige Längen und getrennte Tags verhindern Umdeutungen. Ohne Bindungsbruch kann der Spender keinen früheren Kandidaten auslassen. Der Node braucht keinen alten Blockkörper. Diese einfache Kette zwingt sogar zur Wiedergabe des späteren Suffixes. Nach Offenlegung kann Eve es verlängern und einen vorbereiteten Zeugen entwerten. Ein geordneter Baum mit gebundener Blattzahl erlaubt eine zusammengefasste rechte Restseite und einen beweisbaren vollständigen linken Präfix. Die Echtheit der einzelnen linken Blätter bleibt zu prüfen. Die Wallet braucht die Daten, auch wenn sie bei der Registrierung offline war.

Damit ist **kleiner permanenter Zusatzspeicher allein erreichbar**. Bereits bei festem Blockgewicht kann eine beliebig lange Folge fremder früherer Einträge einen vollständigen Spend-Beleg unmöglich machen. Auch eine Liste im Node mit frei skalierender Arbeit schafft keine sichere feste Validierungsgrenze. Ein künftig nachgewiesener kompakter Rechenbeweis hätte eigene Annahmen und Kosten für die Belegerstellung.

## Welche Aussage sich stattdessen prüfen lässt

Für eine unerlaubte Umlenkung müsste Eve nach Offenlegung einen anderen Zahlungseffekt in die vom Node zugelassene Historie einbringen können. Eine eindeutige Rangfolge aller jemals abgegebenen Kandidaten ist dafür nur eine mögliche Gegenmaßnahme. Es reicht auch, wenn zum Zeitpunkt der ersten Offenlegung **die Menge der mit dem offengelegten Wissen noch nutzbaren früheren Zahlungsverpflichtungen bereits feststeht** und nur gebilligte Effekte öffnet. Spätere Änderungen müssen weiteres, aus der Öffnung nicht berechenbares Wissen voraussetzen oder durch einen bereits geschlossenen Bereich ausgeschlossen sein. Das motiviert die Prüfung eines engeren Gegenstands, des an genau diesen Coin gebundenen, bereits vollzogenen Zustandsübergangs.

Ein unspent Output trägt in Bitcoin Core bereits Betrag, Script und Höhe. Ein unter Konsensregeln erzwungener Nachfolger kann deshalb über seine eigene Entstehung Auskunft geben, solange er zum Spend vorliegt. Ob eine gefälschte Erstbelegung den Nachfolger unbrauchbar machen kann, ist die gesonderte Sicherheitsfrage. [Bitcoin Core v32.1, Coin](https://github.com/bitcoin/bitcoin/blob/v32.1/src/coins.h#L35-L54), [BIP 141, Blockgewicht und Witness-Programme](https://bips.dev/141/).
