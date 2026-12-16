# C allein und der Zeitpunkt der ersten Zahlungsbindung

## Modell

Alice erhält einen ehrlich eingerichteten geschützten Output U. Die Grundregel verlangt auf jedem Ausgabepfad eine gewöhnliche Bitcoin-Signatur. Eve kann jederzeit eine gültige solche Signatur für jede konkurrierende Zahlung erzeugen. Alice darf Ziel, Betrag und Wechselgeld nach Erzeugung von U wählen. Eve sieht insbesondere unbestätigte Witness-Daten, kann eigene Gebühren zahlen und eine Blockaufnahme verzögern. Für eine unbedingte Sicherheitsbehauptung gibt es keine garantierte Frist bis zur Aufnahme eines ehrlichen Spends. Die Kette setzt die betrachteten neuen Regeln auf dem geprüften Zweig durch. Sicherheit bedeutet, dass ein Node keinen Spend mit einem von Alice nie freigegebenen Zahlungseffekt akzeptiert. Bestätigung, Verfügbarkeit und Schutz gegen dauerhafte Sperrung sind getrennte Kriterien.

Ein *Zeitbeitrag* liegt vor, wenn ein Angreifer bei identischem offenem Material heute einen neuen Beleg herstellen könnte, dessen Gültigkeit daran scheitert, dass eine dafür nötige Information schon in einem früheren Kettenzustand hätte vorliegen müssen. Ein Hash eines alten Headers im signierten Text kann Zweig oder Epoche benennen. Er bezeugt allein keine Entscheidung Alices.

## Bedingtes Ausschlussargument

Fixiere denselben zulässigen Elternzweig P und zwei unterschiedliche, erst nach dem Funding wählbare Zahlungseffekte m und m′. Zwischen Wahl und erstem öffentlichen C enthalte P keinerlei von dieser Wahl abhängige Information. Sei s alles Wissen, das C offenlegt. Kann ein Besitzer von s mit den öffentlichen Daten von P das Akzeptanzprädikat für beide Effekte erfüllen, kann Eve nach Offenlegung dasselbe für m′ tun. Eine Bedingung wie H(s)=Y, ein für beide Seiten gleicher alter Blockhash oder eine bereits erreichte Mindesthöhe bricht diese Symmetrie nicht. Die erste Bestätigung unter zwei konsensgültigen Konflikten beantwortet keine Eigentümerfrage.

Das ist ein Ausschluss für **übertragbare Öffnungen und effizient umrechenbare Belege**, kein Unmöglichkeitssatz für sämtliche denkbaren kryptografischen Protokolle. Bleibt ein nicht offengelegter Teil einer Berechtigung nötig, kann ein an m gebundener Beweis selbst schützen. Soll Zeit zusätzlich unverzichtbar sein, muss ein eigener historischer oder zeitlicher Gültigkeitsunterschied gezeigt werden. Ein weiterer Signaturverifier ist als Projektergebnis ausgeschlossen.

## Bisher ungenutzte Asymmetrien

| Gedanke | Was Alice tatsächlich voraus hat | Grenze |
| --- | --- | --- |
| Geheime alte TXID, versteckter Script-Zweig, privater Merkle-Pfad | Früherer Zugriff auf Bytes oder Vorauswahl unter vielen Ankern. | Eine passende Öffnung kann als Geheimnis dienen. Ein nach Offenlegung frei auf m′ berechenbarer Nachweis bleibt übertragbar. Ein schon beim Funding festgelegter Zahlungskatalog bindet die spätere Auswahl. |
| Alter Header als Challenge, Höhe oder MTP als Freigabeschwelle | Alice konnte vor Eve rechnen, wenn das zugehörige Geheimnis privat war. | Nach Reveal sind Challenge und Geheimnis öffentlich. Der Header kann den Erstellungszeitpunkt eines nur lokal berechneten Hashs nicht bezeugen. |
| Privater Rechenvorsprung mit sequenzieller Arbeit | Alice könnte einen teuren Wert für s und m vor Veröffentlichung berechnen. | Sicherheitswirkung wäre eine Schranke für Eves Arbeit **und** die verbleibende Zeit. Blockhöhen geben keine obere Schranke für reale Zeit. Unbestätigte, verzögerte oder durch Reorg erneut verfügbare Zahlungen durchbrechen eine Annahme „nur wenige Minuten“. Eigenständige quantitative Hypothese, keine tragfähige Lösung im vorliegenden Modell. |
| Heimlich an einen Miner liefern oder erst mit dem Block veröffentlichen | Eve könnte C erstmals nach Einschluss sehen. | Die Gültigkeitsregel erlaubt weiterhin einen konkurrierenden Spend. Mempool-Sichtbarkeit, Miner-Vertraulichkeit und Reorgs gehören nicht zu einer solchen Konsensgarantie. |
| C selbst als erste Registrierung und sofortige endgültige Zahlung | Die Kette kann C auswählen. | Beim Prüfen desselben Blocks gibt es noch keinen früheren, unabhängigen Fakt über Alices gerade getroffene Wahl. Eine Anfechtungsfrist mit späterem Vollzug änderte die Spend-Semantik und die Verfügbarkeitsannahmen. |

Ein bestehendes Ereignis kann sehr wohl die Entscheidung belegen, wenn Alice nach der Zahlungswahl bereits eine davon abhängige Information darin hat bestätigen lassen. Die Trägertransaktion darf ein gewöhnlicher Vorgang sein. Funktional gibt es dann ein A. Damit ist der nächste Vergleich eine frühere Registrierung und ein späterer Spend.
