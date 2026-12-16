# 7 · Was die erste authentische Freigabe für beliebig lange Historien garantiert

Ausgangspunkt ist das [Prädikat aus Untersuchung 03](First-Authorization-2026-12-11.md). Die gewöhnliche BIP-340-Prüfung bleibt auf jedem Pfad obligatorisch. Im Sicherheitsargument kann Eve stets jede dafür erforderliche Signatur erzeugen. Das Ziel ist die Unmöglichkeit einer **von Alice nie freigegebenen Zahlung aus einem bestimmten U**. Die Zahlung an einen ungeschützten Empfänger anschließend mit dessen gebrochenem Schlüssel auszugeben ist eine andere Gefahr. Auch das Wechselgeld braucht eigenen Schutz.

## Exakte Aussage zur Reihenfolge

Fixiere die konkrete Instanz des geschützten Coins u, die Policy, das Netz G und eine zulässige Öffnung s. Für einen Blockzweig X sei L(X) die vollständig und kanonisch aus seinen Blöcken extrahierte Folge der Kandidaten für diesen Coin bis einschließlich X. Genauer gilt die Definition aus 03 mit X als Elternzweig des Spend-Blocks. Betrachte nur Fortsetzungen, auf denen dieselbe Coin-Instanz bis dahin unspent bleibt. Ein Fund im Spend-Block zählt nie. Ein Record enthält seinen eigenen Digest und seinen Tag. Das Prädikat v_s(r) prüft ausschließlich feststehende Record- und Kontextdaten mit s. Insbesondere hängen Echtheit und Reihenfolge weder von der aktuellen Höhe noch vom konkreten Spend ab.

    F_s([])      = ⊥
    F_s(r :: T)  = r, wenn v_s(r) gilt, sonst F_s(T)
    a ▷ b        = b, falls a = ⊥, sonst a

**Lemma.** Für alle endlichen Folgen X und Y gilt F_s(X || Y) = F_s(X) ▷ F_s(Y).

**Beweis.** Induktion über die Länge von X. Die leere Folge liefert rechts ⊥ ▷ F_s(Y) = F_s(Y). Ist der Kopf von X gültig, liefern beide Seiten genau diesen Kopf. Ist er ungültig, entfernen ihn beide Seiten und die Induktionsannahme gilt für den Rest. Damit ist der Satz für beliebige Blockzahlen, Recordzahlen, Intra-Block-Reihenfolgen und adaptiv nach Beobachtung von s gewählte Fortsetzungen bewiesen. Gleichwertig kann man jeden Block zunächst für sich auswerten. Der Operator ▷ ist assoziativ, weil in jeder Klammerung der erste von ⊥ verschiedene Operand gewinnt.

**Folge.** Besteht die bei erster Offenlegung geprüfte Liste aus X mit F_s(X)=r_B, dann kann keine Fortsetzung einen anderen Gewinner liefern. Wenn eine Altersbedingung k gilt, ist sie erst *nach* der Auswahl anzuwenden. Sie kann die Ausführung verzögern. Das dauerhafte Überholen verhindert bereits die Auswahl. Alte, später ungültig werdende oder verfallende Gewinner wären ein anderes Prädikat.

## Von der Ordnung zur Zahlungsautorisierung

Sei τ der erste Zeitpunkt, zu dem Eve die Öffnung erlangen kann, auch über eine Signieranfrage, ein Backup, ein verworfenes C oder einen später verworfenen Block. Sei D die von Alice zu diesem Zeitpunkt gebilligte Menge von Zahlungseffekten. Für die strikte Ausgangsvariante besteht sie aus genau einem Effekt. Es gelten folgende Voraussetzungen.

1. Vor τ kann Eve weder eine akzeptierte eigene Öffnung zum Lock noch Alices s vorlegen. Alice kontrolliert zum Funding die korrekte Einrichtung. Vor τ veröffentlichte Tags geben keine wirksame Fälschungsmöglichkeit für andere Nachrichten. Die letzte Annahme schützt vor allem die Verfügbarkeit einer ehrlichen Erstwahl.
2. Alice verifiziert vor τ selbst den ersten Treffer r_B, dessen Nachricht den beabsichtigten Effekt beschreibt, dessen Durchführbarkeit und die Tiefe ihres Zweigs. Bis zur Prüfung darf kein konkurrierender, von ihr freigegebener Record für einen unerwünschten Effekt im Umlauf sein. Ein echter, aber unbrauchbarer Treffer ist ein Grund zum Abbruch.
3. Auf jedem später betrachteten Zweig, auf dem u noch verfügbar ist, steht derselbe Gewinner fest. Eine hinreichende, von Bitcoin nur probabilistisch zu erwartende Voraussetzung ist ein gemeinsames Präfix bis einschließlich seines Blocks. Die Extraktion umfasst dieselben relevanten früheren Daten. U muss dieselbe Funding-Instanz und Policy bezeichnen.
4. Eine zweite Öffnung des Locks und die Interpretation desselben Digests als anderer, ungebilligter Effekt sind ausgeschlossen. Der Node verwendet die tatsächlichen Inputs, Prevouts und Outputs. Validierung und ggf. Zustandsbelege bilden das definierte Prädikat korrekt ab.

**Bedingter Sicherheitssatz.** Für jeden so akzeptierten Spend liegt der Effekt in D. Vor τ scheitert die Ausgabe an der unbekannten Öffnung. Ab τ erzwingt die Lockbindung dieselbe Öffnung. Das Lemma liefert auf jedem erhaltenen Präfix r_B. Der Akzeptanztest erzwingt d(C)=r_B.d. Wegen der Effektbindung liegt der tatsächliche Effekt in D. Das Argument umfasst auch einen nach τ vom Angreifer völlig neu erstellten MAC und beliebig lange Zensur von C. Es beweist weder Aufnahme noch Schutz vor dem Verlust des Coins durch eine unausführbare Wahl.

**Stärkere Trennung.** Ist die ehrliche Prüfung von r_B für den tatsächlichen Präfix bereits vorausgesetzt, muss man die Unfälschbarkeit aller alten Tags für die anschließende Ordnungsimplikation gar nicht mehr annehmen. Ein alter zufälliger Treffer auf einen fremden Digest würde vorher entdeckt. Er kann die Ausgabe blockieren. Für den praktischen Betrieb sind daher sowohl das Prüfen vor dem ersten Leak als auch Unvorhersagbarkeit vor der Einschreibung wichtig. Ein Node erkennt Konsistenz mit s und Position, keine Person und keinen Zeitpunkt des Wissenserwerbs.

Eine mögliche, konservative Fehlerzerlegung folgt aus der Vereinigungsabschätzung. Alle Wahrscheinlichkeiten beziehen sich auf *dasselbe* Experiment mit endlicher Angreiferarbeit und festgelegtem Beobachtungshorizont.

    Pr[Umleitung] ≤ Pr[vorzeitige Kenntnis oder alternative Öffnung]
                   + Pr[Fehler bei Wahl, Prüfung oder Freigabe]
                   + Pr[Verlust der geschützten Auswahl im akzeptierten Zweig]
                   + Pr[Bruch der Effektbindung oder fehlerhafte Validierung]

Die Ereignisse brauchen keine Unabhängigkeit. Das ist eine Inklusion schlechter Ereignisse, keine numerische Abschätzung von Bitcoin-Finalität, HMAC oder Quantenarbeit. Bei einer vollständig geprüften ersten Wahl ist eine bloße falsche Tag-Vermutung kein zusätzlicher nachträglicher Angriff. Verzichtet eine Wallet auf die vollständige Prüfung, muss ein unerkannter früher Treffer als eigener Fehler betrachtet werden.

## Wie viel Historie muss einen Reorg überstehen?

Für ein konkretes zulässiges d_B genügt sogar, dass auf jedem Zweig im Moment der Annahme **der erste echte Treffer denselben d_B trägt**. Eine identische Kopie von A in einem Ersatzblock kann also ausreichen. Für denselben s und einen festgelegten Empfänger ist die exakte Ordnungsbedingung auf allen Zweigen mit Treffer F_s(L).d=d_B. Ohne Treffer ist kein C gültig. Ein gemeinsames Präfix durch B ist eine für die Wallet prüfbare Annäherung mit zukünftigem Stabilitätsrisiko. Bei beliebig neu wählbaren Fortsetzungen eines gemeinsamen Präfixes mit F_s=⊥ kann Eve nach τ einen eigenen Treffer an die erste freie Position setzen und reifen lassen. Folglich ist in diesem Modell ein Präfix ohne schützenden Treffer für eine Garantie über **alle** Fortsetzungen unzureichend.

| Entfallene Voraussetzung | Gegenbeispiel |
| --- | --- |
| Der Node betrachtet nur die vom Spender benannte Aufnahme. | Eve beweist ihre spätere, für sich korrekte Registrierung. |
| Der Node sucht nur unter Records, die zum vorgelegten d passen. | Bob und Eve sind je für ihr eigenes C die erste passende Wahl. |
| Nach einer Frist verschwindet der erste Treffer. | Eve hält C zurück, bis ihre eigene Freigabe gewinnt. |
| Der Block mit A fällt nach τ weg und Eve kann die erste neue Registrierung wählen. | Die neue Prüfung ist lokal korrekt und kann Eve auswählen. |
| Ein nicht gebundener Gebühren- oder Wechselgeldparameter bleibt frei. | Die Auswahl bleibt gleich und der Zahlungseffekt kann dennoch wechseln. |

**Bezug zum Versuch.** Die [9.477 Modellhistorien](Ordering-Model-2026-12-11.md) sind Instanzen mit drei Präfixblöcken und zwei Folgeblöcken. Das Lemma ersetzt die endliche Fallzahl für die Ordnungsfrage. Die Versuchsanordnung schließt einen gültigen fremden Treffer vor der Offenlegung im Hauptlauf per Konstruktion aus. Die Zahl der Fälle misst daher weder das Kryptorisiko noch die Wahrscheinlichkeit eines Reorgs. Die präzise zeitliche Konsenseingabe umfasst bei der Reifeprüfung auch die aus dem Elternzweig berechnete Tiefe. Nachricht und Öffnung sind weitere objektiv prüfbare Daten.
