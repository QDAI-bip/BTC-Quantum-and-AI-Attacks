# Wiederaufnahmestand · Zeitlich abgesicherte Bitcoin-Autorisierung

## 0 · Auftrag übernommen

**Stand 11. Dezember 2026.** Eigenständige Untersuchung im Verzeichnis Zeitliche_Autorisierung. Die Dokumente in Phase_2 bleiben als hybrides Post-Quantum-Vergleichsmodell erhalten. Dessen zweiter Signaturverifier ist keine zulässige Lösung für den aktuellen Auftrag.

**Fortsetzungsregel.** Den jüngsten nummerierten Eintrag und die dort verlinkten Detaildokumente lesen. Abgeschlossene Schritte nur bei neuer Evidenz erneut öffnen. Die Einträge unterscheiden belegte Eigenschaften, bedingte theoretische Argumente und offene Hypothesen.

**Gesichert aus dem Vorlauf.** Ein öffentlicher Anker, eine gewöhnliche fälschbare Signatur und ein allein vorzuzeigendes Urbild authentifizieren nach Offenlegung keine frei geänderte Zahlung. Der bekannte Vergleich mit einer fixierten Registrierungshöhe setzt einen stabilen Kettenpräfix voraus. [Phase 1](../../02-Technical-Research/01-Cryptographic-Foundations/Anchor-Survey-2026-12-11.md), [Phase 2, Zeitvergleich](../03-AC-Model/Prior-Authorization-2026-12-11.md).

**Auftrag und offene Frage.** U freiwillig geschützt, klassische Signatur auf jedem Pfad, kein zusätzlicher Signaturalgorithmus, unabhängige Berechtigung und eigenständiger Zeitbeitrag. C allein vor A+C prüfen. Zahlungen nach Finanzierung frei wählen, Vollnode ohne externe Quelle. Noch keine neue Konstruktion bewertet. Maßstab ist die Gültigkeit einer Ausgabe mit einem von Alice nie freigegebenen Zahlungseffekt.

**Nächster Schritt.** Bestand sichern, die 34 Kataloganker zuordnen und für C allein untersuchen, wann der erste für die Zahlungswahl unterscheidbare Konsenszustand entsteht.

## 1 · Grenze von C allein eingegrenzt

**Gesichert.** 81 Bestandsdateien sind vor Änderungen inhaltlich erfasst. Der alte Katalog führt A01–A34. Die bisherigen drei Phase-2-Dateien bleiben Vergleichsstand.

**Theoretisches Ergebnis.** Unter demselben Elternpräfix P führt eine übertragbare Öffnung s bei öffentlich berechenbarem V(P,U,s,m′) zu keiner exklusiven späteren Zahlungswahl. Zeitbezug ohne vorbestehende unterscheidbare Information genügt nicht. Das Argument hat einen begrenzten Geltungsbereich.

**Verworfen bzw. offen.** Bloße Header-Challenge, reine Reifeprüfung und private Minerzustellung tragen das Ziel nicht. Privater sequenzieller Rechenvorsprung braucht zusätzliche Geschwindigkeits- und Einschlussannahmen. Keine belastbare Obergrenze für die reale Zeit eines Blockfensters. [Einzelheiten](../09-Discarded-Approaches/Limits-of-C-2026-12-11.md).

**Nächster Schritt.** Prüfen, ob ein einziger vor Reveal bestätigter Kandidat bei beliebigem Zahlungszeitpunkt Vorrang bekommen kann. Öffentliches Erstregister, UTXO-Einmalverbrauch und nachträglich authentifizierte Ersteintragung getrennt bewerten.

## 2 · Dynamische Einschreibung und frühe Fremdsperrung

**Stand und Formel.** Zwei neue Vergleichsregeln sind ausformuliert. (1) t=H_id(s), U bindet P und t verdeckt. Nur Records im allerersten bestätigten Block mit t sind zugelassen. (2) A führt (U,D,MAC_s(U,D)) mit. Nach Offenlegung von s kann auch ein früherer Record für eine unbekannte andere Zahlung als echt oder unecht klassifiziert werden. [Ein-Anker-Vergleich](../../02-Technical-Research/04-Authorization-and-Timing/Single-Anchor-2026-12-11.md).

**Theoretisch.** Ein verborgenes t ermöglicht einen frei gewählten Start ohne vorgeplante Fenster. Kopieren identischer Inhalte autorisiert denselben Effekt. **Gegenbeispiel.** Ein öffentlicher Fehlrecord nach Bekanntwerden von t kann vor dem legitimen A bestätigt werden und den ersten Block unbrauchbar machen. Ein reservierter Begleit-Outpoint hat eine verwandte Sperrfläche. Ein Altersnachweis allein erlaubt späteres Nachreifen.

**Offen.** Priorität nur unter authentischen Records verspricht Abhilfe, setzt aber Verfügbarkeit und Vollständigkeit des gesamten relevanten Kandidatenbestands voraus. Ein einzelner Merkle-Pfad genügt nicht. Vorbereitete Treffer, Doppelregistrierung und Reorg nach Reveal sind getrennt zu prüfen.

**Nächster Schritt.** Formales Prädikat mit eindeutiger Reihenfolge, Herausgaberegel und überprüfbarer Quellenlage formulieren. Eng verwandte Prioritätsverfahren suchen und eine konsensfähig begrenzte Alternative zum unbeschränkten historischen Scan untersuchen.

## 3 · Prädikat, bedingtes Sicherheitsargument und Vollständigkeitskosten

**Ergebnis.** Für u und d ist ein Record (u,d,HMAC_s(Domäne||G||u||d)) nach Reveal vollständig selbst prüfbar. Gewinner ist der früheste authentische Record auf dem Elternzweig. Bei stabilem Präfix bis zu diesem Record kann kein späterer Eintrag ihn überholen. Die gewöhnliche Bitcoin-Signatur über d bleibt notwendig. Frühere Zufallsrecords binden bereits ihren eigenen Digest. [Formeln, Beispiel und Angriffsprüfung](../../02-Technical-Research/04-Authorization-and-Timing/First-Authorization-2026-12-11.md).

**Gesichert durch Ableitung.** Ein positiver Inklusionspfad beweist keine Erststellung. Kürzung auf die ersten N oder letzten N Records führt zu Sperrung bzw. Verdrängung. Der erste Markerblock lässt sich mit begrenzten Metadaten pro U verfolgen, bleibt anfällig für frühe Fremdsperrung.

**Theoretisch und offen.** MAC-Fälschung vor Reveal, Mehrzielbindung und tatsächliche Präfixstabilität sind Annahmen. Unbeschränkte, kostengünstige Suche und ein beherrschbares Validierungsbudget sind nicht zugleich gezeigt. Literaturabgleich bestätigt FawkesCoin-Prior-Art. Keine Neuheitsbehauptung. [Quellen im Detaildokument](../../02-Technical-Research/04-Authorization-and-Timing/First-Authorization-2026-12-11.md#einordnung).

**Nächster Schritt.** Die Prioritätsregeln in einem endlichen Ordnungsmodell gegen verspätete Records, feindliche Frühregistrierung und Reorg prüfen. Danach alle 34 Anker den verwendeten oder verworfenen Rollen ausdrücklich zuordnen und den Lauf abschließen.

## 4 · Endliche Gegenbeispiele und Ordnungsprüfung ausgeführt

**Modellbefund.** In 9.477 Historien mit vor Offenlegung bestätigtem Bob und erhaltenem Präfix blieb die authentische Erstwahl bei Bob. Die erste Markerblockregel sperrte in 1.944 Fällen. Ersetzter Gewinnerblock und vorzeitiges Geheimnisleck erlaubten im expliziten Gegenfall Eve. Reines Mindestalter ließ beide Digests zu. [Modellbefund und Reichweite](../../02-Technical-Research/04-Authorization-and-Timing/Ordering-Model-2026-12-11.md), [ausführbares Modell](../../02-Technical-Research/04-Authorization-and-Timing/Ordering-Simulation-2026-12-11.py).

**Reichweite.** Das Modell klassifiziert Tags abstrakt und prüft Ordnung, keine kryptografische Annahme. Der Test ist weder Sicherheitsreduktion noch Core- oder Netzwerktest.

**Nächster Schritt.** 34-Anker-Matrix und vergleichendes Urteil erstellen. Danach Dateiintegrität, Verweise und dokumentierte Befunde gegen den Auftrag prüfen.

## 5 · Alle 34 Anker erneut bewertet

**Ergebnis.** [Matrix A01–A34](../../02-Technical-Research/03-UTXO-Commitments/Anchor-Matrix-2026-12-11.md) ordnet jedem Phase-1-Anker seinen Beitrag zur zeitlichen Eigentümerautorisierung zu. Die Trennung von historischem Mitgliedschaftsbeleg und historischer Auswahl bleibt entscheidend. Wiederverwendbar sind der aktuelle UTXO, seine vorab gebundene Hashberechtigung, der vollständige Zahlungsdigest, ein eindeutig platzierter Record und die Ordnung im Elternzweig.

**Offen.** Das Vorliegen eines Zeitstempels ist weder ein Beleg früherer Exklusivität des Geheimnisses noch der Vollständigkeit vorangehender Kandidaten. Ein externer Dienst löst diese Konsensfrage nicht.

**Nächster Schritt.** Schlussurteil und Wiederaufnahmebedingungen festhalten, lokale Links, Modell und Bestandsintegrität überprüfen. Anschließend auf Freigabe warten.

## 6 · Kontrolle bei begrenzter Policy-Lebensdauer

**Ergänzter Vergleich.** Für endlich viele vorab gebundene Epochen erlaubt xⱼ₋₁=H(xⱼ) unterschiedliche zeitliche Öffnungen aus nur einer geheimen Quelle. Bei stabil geschlossenen früheren Intervallen und unbekannten späteren Urbildern genügt positiver Einschluss von A. Damit sind sowohl Fehlmarker-Sperrung als auch unbegrenzte Erstwahlsuche vermeidbar. Der Preis ist der letzte Termin für eine neue Freigabe. [Herleitung und Grenzen](../09-Discarded-Approaches/Limited-Horizon-2026-12-11.md).

**Evidenz.** Bedingtes Argument und bekannte Verfahrensfamilie. Kein Beweis der Einweg-/Mehrzielmargen für konkrete Parameter. Der ergänzte Prior-Art-Abgleich unterscheidet den im Record lesbaren Digest von einer erst durch spätere Drittöffnung erkennbaren Altfreigabe. [Bezug zu FawkesCoin](../../02-Technical-Research/04-Authorization-and-Timing/First-Authorization-2026-12-11.md#einordnung).

**Nächster Schritt.** Schlussurteil, Prüfung der Dateien und Abschlussvermerk.

## 7 · Wiederaufnahme und neuer Untersuchungsumfang

**Stand 11. Dezember 2026.** Der [vorherige Ergebnisbericht](../../02-Technical-Research/04-Authorization-and-Timing/Temporal-Authorization-2026-12-11.md), die dortigen Detailarbeiten 01–06, der Modellcode und die referenzierten Vergleiche liegen vor. Alle 81 vor der Zeituntersuchung erfassten Dateien stimmen in SHA-256 und Änderungszeit mit dem ursprünglichen Bestand überein. Das frühere Modell wird als Befund übernommen.

**Auftrag.** Erstwahl verallgemeinern, Aufwand für prunende Nodes und Fremdsperrung untersuchen, einfachere Varianten bei nur einer unabhängigen Geheimquelle suchen. Reorgs, Änderungen, Gebühren, Wiederherstellung und das langfristige Ziel unter 300 vBytes gemeinsam bewerten. Neue Befunde erhalten fortlaufend nummerierte Ergänzungen. Bestehende Berichte bleiben als Zeitstand erhalten.

**Nächster Schritt.** Die Ordnungsaussage für beliebige endliche Historien beweisen und die vom Beweis unabhängigen Sicherheitsannahmen präzisieren.

## 8 · Allgemeiner Vorrangsatz

**Bewiesen im definierten Ordnungsmodell.** F_s(X || Y)=F_s(X) ▷ F_s(Y), wobei ▷ den ersten vorhandenen Treffer nimmt. Induktion über X erfasst jede endliche Fortsetzung, auch eine nach Offenlegung adaptiv gebildete. Die 9.477 Fälle sind Spezialfälle. Ein Node muss sämtliche früheren Kandidaten für u unabhängig vom Digest des präsentierten C klassifizieren. Eine Einschränkung auf genau diesen Digest gäbe jeder Zahlung ihren eigenen ersten Platz.

**Bedingt.** Erhalt des ersten authentischen Digests genügt. Präfixstabilität durch dessen Block ist hinreichend. Ist im garantierten Präfix kein Treffer enthalten, kann ein informierter Angreifer bei frei wählbarem Suffix seinen Digest an die erste freie Position setzen. Frühe falsche Treffer können vor Reveal bereits die Verfügbarkeit zerstören. Keine quantitative Kryptografie- oder Finalitätsgarantie. [Beweis und Fehlerzerlegung](../../02-Technical-Research/04-Authorization-and-Timing/Priority-Rule-2026-12-11.md).

**Nächster Schritt.** Prüfen, ob ein kompakter Zustand die vollständige historische Suche ersetzen kann und ob sich die negative Aussage „kein früherer Treffer“ aus dem Sicherheitsziel entfernen lässt.

## 9 · Prüfaufwand und anderer Ansatzpunkt

**Bewiesen im Black-Box-Modell.** Bei n früheren ungeklärten Einträgen und ausschließlich einzeln zugänglicher Echtheit braucht eine exakte Prüfung schlimmstenfalls n Abfragen. Ein ausgelassener echter Treffer ändert den Gewinner. Eine gespeicherte Hashkette b_i=H_step(b_{i−1}||p_i||r_i) macht eine vollständige Wiedergabe prüfbar, verschiebt aber unbeschränkte Arbeit in C. Kein allgemeiner Speicherunmöglichkeitssatz. [Aufwand und Vorläufer](../../02-Technical-Research/06-Consensus-and-Validation/Historical-Validation-2026-12-11.md). Der Bitcoin-Dev-Beitrag von Boris Nagaev vom 20. Juli 2025 beschreibt bereits die erste gültige MAC-Registrierung mit anderem Schlüsselmodell.

**Hypothese.** Der vorhandene UTXO kann selbst in einen genau festgelegten geschützten Nachfolger übergehen. Für den späteren Spend stünden die authentisierten Daten direkt im Coin. Ein fälschbarer oder kopierbarer Übergang braucht eine sichere Antwort auf feindliche Erstbelegung.

**Nächster Schritt.** Einen solchen Übergang mit einer einzigen Hashkette entwerfen. Prüfen, ob ein aus der Spend-Öffnung unerreichbares weiteres Urbild einen falschen Eintrag ersetzen kann, ohne Eve nach der Offenlegung dieselbe Freiheit einzuräumen.

## 10 · Direkter Übergang des geschützten Coins

**Neuer Entwurf.** [Ein geschützter Nachfolger als Registrierung](../09-Discarded-Approaches/Protected-Successor-2026-12-11.md). A verbraucht U und darf nur einen geschützten Nachfolger mit demselben P, definiertem Betrag und Rᵢ=H_active(G,P,tᵢ,qᵢ) erzeugen. C rekonstruiert qᵢ=HMAC(sᵢ,Domäne||G||P||tᵢ||E) und tᵢ=H(sᵢ). Ein konkurrierendes A ist nach Bestätigung auf demselben Zweig ein Doppelspend. H²(tᵢ₊₁)=tᵢ ermöglicht gezielte Wiederholung. Eine Hashkette aus einer Quelle, mehrere Öffnungen. Eine normale Signatur ist für jeden Schritt nötig.

**Bedingt und offen.** Kein zusätzlicher Kandidatenspeicher. Ein kopierbares tᵢ ermöglicht die Vorwegnahme mit falschem qᵢ. Wiederholung braucht weiteres verborgenes Urbild, Daten des früheren qᵢ und Gebühren. Die neue Öffnung tᵢ₊₁ verrät sᵢ. Anders als bei der exakten Erstwahl ändert sich der UTXO bereits in A.

**Nächster Schritt.** Rückwärtsleck und Reorg bis zum Vorgänger adversarial prüfen, Grenze der Wiederholbarkeit und freie Gebührenwahl klären, nach einer Trennung der beiden Öffnungsrechte aus nur einer Quelle suchen.

## 11 · Rückwärtsleck und endliche Sperrung

**Gegenbeispiele.** H(tᵢ₊₁)=sᵢ. Das nächste A öffnet den früheren Zustand schon im Mempool. Eve kann eine frühere bekannte Zahlung noch während der Änderung ausführen. Bei einem fremden qᵢ ist nach Offenlegung eine nachträgliche Zielwertsuche zu berücksichtigen. N vorweggenommene Übergänge können den Vorrat erschöpfen. Vᵢ=V₀−i·f begrenzt zusätzlich die Zahl finanzierbarer Fehlversuche.

**Bedingte Abhilfe.** Mit bᵢ=H_pay(aᵢ), zᵢ=H_node(bᵢ||zᵢ₊₁) enthüllt die Öffnung des Folgeknotens kein früheres aᵢ. Eine Geheimquelle, getrennte Öffnungsrechte und mehr Daten. Kein garantierter Widerruf eines bereits offenen C. [Angriffsprüfung und Abhilfe](../../02-Technical-Research/07-Security-Research/Protected-Successor-Review-2026-12-11.md).

**Nächster Schritt.** Prüfen, ob ein unverbrauchter gewöhnlicher Beleg-Coin und frei nach Funding wählbare, nach oben beschränkte Einreichungshöhen sämtliche negativen Such- und Überschreibungsprobleme umgehen können. Anschließend den kleinsten belastbaren Vergleich einschließlich Größen, Core und Wiederherstellung festhalten.

## 12 · Die Bestätigungshöhe selbst als nachträgliche Grenze

**Neue Hypothese mit einfacher Ableitung.** Ein UTXO V aus A kann als positiver Beleg dienen. Der Node verlangt V als zweiten Input von C und liest seine tatsächliche Höhe h aus dem Coin. U bindet verdeckt P und den privaten Kettenanfang x₀. A enthält nur eine mit einem aus x₀ abgeleiteten Schlüssel versiegelte Zahlungsfestlegung. Erst **nach** Bestätigung von A wählt die Wallet x_h mit H^h(x_h)=x₀. Damit sind ältere Öffnungen, aber keine spätere Höhe ableitbar. Es gibt keinen vorher vereinbarten Einsendeschluss. V muss gegen getrennten Verbrauch geschützt sein. Die Kette über alle Höhen ist als Rechenverfahren zu teuer.

**Skalierungsidee.** Schreibe die echte Höhe als h=Σ dⱼ·Bʲ, öffne getrennte Hashketten an den Stellen dⱼ. Ableitbar sind nur komponentenweise kleinere Ziffern, also h′≤h. Eine gemeinsame Geheimquelle. Eine zweite Öffnung für denselben Lock könnte jedoch kombinierbare Ziffern freigeben. Verdeckte Anfänge und eine einmalige Öffnung sind prüfbedürftig.

**Nächster Schritt.** Exakte Validierungsregel und Sicherheitsargument für diese positive UTXO-Prüfung entwickeln, Mischangriff, frühere Fake-Belege, Reorg und Funding untersuchen. Die Idee ist noch kein bestätigtes Protokollergebnis.

## 13 · Positiver Beleg aus zwei vorhandenen Coins

**Entwurf und mathematische Folgerung.** [Höhenregel und Beispiel](../../02-Technical-Research/04-Authorization-and-Timing/Confirmation-Height-2026-12-11.md). U bindet P und die verborgenen Kettenanfänge W. V trägt Q=HMAC(H_key(G,P,u,W),Domäne||E). C verbraucht beide zusammen. E bindet u, Werte und den ganzen Zahlungseffekt ohne zirkuläre Beleg-ID. Die normale Signatur bindet die realen Inputs. Höhenziffern entnimmt der Node nur Coin::nHeight von V. Aus eⱼ≤dⱼ folgt Σ(eⱼ−dⱼ)Bʲ≤0. Drei gerichtete Ketten aus einer Quelle mit B=2048 decken den betrachteten 31-Bit-Bereich mit maximal 4.605 Schritten ab.

**Annahmen und Grenzen.** Erst nach Bestätigung von V wird die Öffnung bestimmt. Kein Kalender und keine Suche über fremde Einträge. Neue Regeln für U und V, separater Gebühreninput für A, strikte lokale Geheimhaltung der Anfänge und ein authentisch geprüfter UTXO-Zustand erforderlich. Eine Spend-Öffnung gibt dauerhaft den MAC-Schlüssel frei. Kryptografische Beurteilung und Ausfallszenarien folgen.

**Nächster Schritt.** Mehrfachoffenlegung mit Ziffernübertrag, manipulierte Belege, Reorg nach Offenlegung und die Vorbereitungsannahme explizit prüfen. Danach die mathematische Aussage und die Größen an ausführbaren Beispielen kontrollieren.

## 14 · Sicherheitsfälle der Höhenregel

**Deterministisch.** Für h′>h muss mindestens eine Höhenstelle steigen. Bei h′≤h stand V′ im stabilen Präfix vor Offenlegung fest. Unter gerichteter Einwegannahme und Bindung alter Programme bei später bekanntem MAC-Schlüssel gibt es damit keinen fremden Effekt. Die Zielwertsuche unter realer HMAC-Schlüsseloffenlegung mit Vorarbeit ist nicht quantitativ bewiesen.

**Konkretes Gegenbeispiel.** Zwei Öffnungen für 19 und 20 in Basis 10 liefern gemeinsam eine Öffnung für 29. h_max=Σⱼ Bʲ maxₗ dⱼ⁽ˡ⁾. Für die Garantie muss der geschützte Bereich schon beim ersten Leak alle verwendbaren Höhen umfassen. Einmalige Öffnung, keine Wiederverwendung des Locks und dauerhafter Wallet-Status vor dem ersten Reveal. Ein Reorg durch A erlaubt sogar bei Wiederaufnahme von A im selben Ersatzblock einen zweiten Beleg für Eve. [Prüfung und Wiederherstellung](../../02-Technical-Research/07-Security-Research/Height-Rule-Review-2026-12-11.md).

**Nächster Schritt.** Das abstrakte Höhenlemma, den Mischfall und die Bindung in einem kleinen ausführbaren Hashmodell prüfen. Die Gewichte vollständig einschließlich A und beider Witnesses berechnen. Danach Varianten vergleichen und Forschungsstand abschließen.

## 15 · Ausgeführtes Höhen- und Gewichtsmodell

**Empirischer Befund.** [hoehenmodell.py](../../02-Technical-Research/04-Authorization-and-Timing/Height-Model-2026-12-11.py) prüfte 46.656 ableitbare Paare über drei Stellen zur Basis 8 ohne Anstieg. SHA-256/HMAC-Beispiele bestanden für ausgewählte Höhen, Empfänger-, Betrags- und Outpoint-Änderungen. Ersetzter gleich hoher Block ermöglichte einen anderen Beleg. Zwei Öffnungen für 950.271 und 950.272 ergaben tatsächlich eine für 952.319. Der Versuch prüft weder secp256k1 noch Bitcoin Core.

**Größenmodell.** Mit einem bzw. zwei 34-Byte-Ausgabescripts in C und A jeweils vollständig gerechnet ergibt die dreistellige Höhenregel 297 bzw. 340 vB. Der direkte Übergang liegt bei 264 bzw. 307 vB. Eine rechnerische Variante mit zusätzlicher Bindung im Coin käme auf 256 bzw. 299 vB, erfordert aber abweichenden Konsenszustand und behält die Störfallrisiken.

**Nächster Schritt.** Annahmen des Größenmodells einschließlich der optionalen Coin-Bindung erklären. Betrieb und Core-Änderungen, Endurteil und Integritätsprüfung abschließen.

## 16 · 2026-12-12 07:50:55 CET · Grundlagenauftrag und Bestandsabgleich

**Stand.** [Neuer Forschungsordner](../../02-Technical-Research/01-Cryptographic-Foundations/First-Principles-Findings-2026-12-12.md). Beide Leitprinzipien und die letzte Aufgabenfassung gelten vorrangig. Zeituntersuchung 01–12, Katalog A01–A34, [HRK-Abgleich](../../02-Technical-Research/11-Related-Work/Prior-Research-Comparison-2026-12-11.md), [I1–I8](../../02-Technical-Research/07-Security-Research/Security-Invariants-2026-12-10.md), [Solo-Rechnung](../08-Optimization/Phase5-Solo-Costs-2026-12-11.md) und [Core-Lesestellen](../../02-Technical-Research/12-References/Primary-Sources-2026-12-11.md) sind berücksichtigt. Kein gesondert bezeichnetes Gesprächsprotokoll vom 11.–12. Dezember im Verzeichnis oder Archivverzeichnis gefunden. Das vorliegende Gespräch enthält das Intervallmodell in zwei identischen Fassungen. Die Bestandskontrolle umfasst 96 Dateien außerhalb des fortlaufenden Protokolls und des neuen Ordners.

**Forschungsfrage.** Für jedes offengelegte Wissen muss der Bereich noch nutzbarer Einschreibungen bereits geschlossen und an den ursprünglichen Coin gebunden sein. Die alten Varianten haben unterschiedliche Kosten, insbesondere bei Mehrfachöffnung, Reorg und Finanzierung. Die vB-Zahlen aus Eintrag 15 beziehen sich auf A+C bei vorhandenem U.

**Nächster Schritt.** Eine gemeinsame Bedingung für beliebige Mengen von Offenlegungen formulieren und auf das Ein-Transaktions-Modell, den Intervallvorschlag und eine einfachere Alternative anwenden.

## 17 · 2026-12-12 07:53:15 CET · Übergreifendes Kriterium

**Bedingtes Ergebnis.** Last(Wτ)=max ⋃ I(b) über alle mit dem bisher kumulierten Wissen verwendbaren Berechtigungen. Die Schranke Last(Wτ)≤Fτ ist zusammen mit Bindung des früheren Belegs und der Kontrolle des ersten Lecks des jeweiligen Registrierungsschlüssels hinreichend. Bei später freischaltbaren Höhen und schon zuvor offenem MAC-Schlüssel reicht isolierte Prüfung des letzten Reveals nicht. [Herleitung und Geltungsbereich](../../02-Technical-Research/01-Cryptographic-Foundations/Fundamental-Principles-2026-12-12.md). Zeitversetzte Authentisierung in RFC 4082 und FawkesCoin liefert verwandte Grundlagen.

**Nächster Schritt.** Den nativen Bitcoin-Prüfpfad bis zu den konkreten Funktionen verfolgen. Prüfen, ob ein vorab gebundener Endpunkt mit nLockTime und ein echter Beleg-Input die Untergrenze des Fensters und die historische Suche ersetzen.

## 18 · 2026-12-12 07:55:13 CET · Bitcoin-Funktionen und Höhengrenze

**Quellbefund.** In Core v32.1 enthalten Coin::out und Coin::nHeight Wert, Script und Höhe. IsFinalTx verlangt bei nichtfinaler Sequenz und einem positiven Höhenwert H>C.nLockTime. Damit kann C.nLockTime=D+k den Endpunkt und die Mindesthöhe gleichzeitig kodieren. Für den Beleg bleibt neu h(V)≤D und die Bindung genau dieses D an die ursprüngliche Berechtigung. Die Wallet muss vor jeder Offenlegung selbst prüfen. [Alle 34 Rollen und versionierte Core-Verweise](../../02-Technical-Research/06-Consensus-and-Validation/Native-Mechanisms-2026-12-12.md).

**Nächster Schritt.** Fenster, einseitigen Endpunkt und weitere Kandidaten gegeneinander prüfen. Ein konkretes Referenzprofil für isolierte Tests festlegen.

## 19 · 2026-12-12 07:57:00 CET · Vergleich und festgelegtes Prüfprofil

**Auswahl.** Einseitige, überlappende Berechtigungen h_U<h(V)≤Dⱼ mit Dⱼ=h_U+j·w. Alice darf bei 108 schon das bis 119 geltende Recht nutzen. Die ursprüngliche Bindung erfolgt an ein geordnetes Baumblatt H_leaf(B,P,j,Sⱼ). Ein unspent V trägt Q=H_receipt(B,R,j,Sⱼ,E). C.nLockTime=Dⱼ+k bestimmt den Index implizit. Je Ausgabe ein temporäres Geheimnis. [Profile und Alternativen](../../02-Technical-Research/01-Cryptographic-Foundations/Candidate-Architectures-2026-12-12.md).

**Abwägung.** Separate Blattwerte vermeiden die Mehrfachoffenlegung gemeinsamer Höhenketten. Ein Baum erhöht die Witness-Kosten. Überlappung vergrößert die Zahl früherer Zielwerte. C allein bleibt im Modell übertragbarer Öffnungen ausgeschlossen. Ein anderer eigener Vorgang kann die Registrierung mittragen.

**Nächster Schritt.** Sicherheitsargument für kumulierte Öffnungen, Vorarbeit und Reorg präzisieren. Die native Paarprüfung einschließlich Fehl- und Wiederherstellungsfällen synthetisch untersuchen.

## 20 · 2026-12-12 07:59:00 CET · Sicherheitsurteil zum Endpunktmodell

**Bedingter Satz.** Ein akzeptiertes C bestimmt eindeutig j. Vor der ersten effektiven Offenlegung τⱼ ist die Öffnung verborgen. Danach sind sämtliche nutzbaren Belege für dieses Blatt im stabilen Präfix durch Dⱼ fixiert. Der Schluss gilt für viele voneinander abgeschirmte Blätter unter Verbergungs-, Zielwert- und Zweigannahmen. Ein Reorg allein durch 109 kann trotz Erhalt des ehrlichen A in 105 schaden. Mehrere echte Belege können mehrere konkurrierende Zahlungen ermöglichen. [Sicherheitsargument und Wiederherstellung](../../02-Technical-Research/07-Security-Research/Endpoint-Assumptions-2026-12-12.md).

**Offen.** Gebührenfinanzierung unter klassischem Schlüsselbruch, blockierter V-Wert, quantitativer Krypto- und Präfixschutz, letzte Frist sowie Backup-Konsistenz.

**Nächster Schritt.** Mit öffentlichen BIP-340-Testidentitäten die positiven und negativen Zahlungsfälle, Zweigwechsel und Größenrechnung am synthetischen Paar ausführen.

## 21 · 2026-12-12 08:00:28 CET · 27 synthetische Erwartungen geprüft

**Ausgeführt.** [Lokales Modell](../../02-Technical-Research/01-Cryptographic-Foundations/Temporal-Model-2026-12-12.py) mit vorhandenen öffentlichen BIP-340-Testidentitäten. Alle 27 Erwartungen erfüllt. Identische Zahlungsbytes mit V-Höhe 109 bestehen, mit Höhe 110 scheitern sie. Ein alternativer echter Beleg in 109 kann ebenfalls bestehen. Er steht sowohl für die Zweitwahl als auch für einen nach Offenlegung ausgetauschten Präfix. Das Modell trennt beide Entstehungsgeschichten nicht. Ein Mischpfad scheiterte. Signatur, Ziel, Wert, Rückgeld, u und Rollen wurden geprüft.

**Kostenbefund.** A mit 35-Byte-Script und einem klassischen Testinput kostet im Profil 112 vB. Bei m=2 kosten A+C 298 bzw. 341 vB, bei m=16 413 bzw. 456 vB. Keine Messung am Bitcoin-Netz. Die Kontrolle der 96 Bestandsdateien stimmt überein.

**Nächster Schritt.** Validierungspfade vor dem Script-Cache, Digest-Vorbereitung, Reorg-Revalidierung, IBD, Deployment und Wallet-Anforderungen detaillieren. Anschließend Implementierungsplan und Gesamturteil schreiben.

## 22 · 2026-12-12 08:02:23 CET · Technische Realisierbarkeit am Core-Tag v32.1

**Quellbefund.** CheckInputScripts bildet den Script-Cache aus WTXID und Flags. Höhenprüfung vor Rücksprung erforderlich. PrecomputedTransactionData::Init erkennt den Standard-Taproot-Pfad anhand OP_1 und Länge. Die Vorberechnung beider echten Prevouts muss beim neuen Typ gezielt erfolgen. MaybeUpdateMempoolForReorg und die Wallet-Logik für DiscourageFeeSniping brauchen Berücksichtigung. [Analyse mit konkreten Code-Links und Bruttokosten](../../02-Technical-Research/06-Consensus-and-Validation/Implementation-Feasibility-2026-12-12.md).

**Machbarkeit.** Eine unbenutzte native Witness-Version mit zwei Programmformen erlaubt voraussichtlich eine einschränkende Soft-Fork-Regel. UTXO-Schema und Blockformat reichen. Zusätzliche reale UTXOs, gestrandete Belege und CPU-Budget bleiben Kosten. Eine produktive Umsetzung ist offen.

**Nächster Schritt.** Den Integrationsplan mit Abnahmekriterien, das Urteil für den Projektinitiator und die zehn Ergebnisfragen ausarbeiten. Danach Verweise und Bestand prüfen.

## 23 · 2026-12-12 08:03:49 CET · Integrationsplan

**Stand.** [Implementierungsplan für Core](../../02-Technical-Research/06-Consensus-and-Validation/Prototype-Plan-2026-12-12.md) mit einem gemeinsamen zweigabhängigen Prädikat, Testvektoren, Ressourcenprüfung, Aktivierung, Regtest, IBD und Wiederherstellung. Im Test sollen gleiche Transaktionsbytes vor und nach Höhenverschiebung erneut ausgewertet werden. Der Freigabestatus im Wallet darf beim Disconnect nicht zurückgesetzt werden. Produktions- und Aktivierungsentscheidungen stehen aus.

**Nächster Schritt.** Gesamturteil für beide Zielgruppen, Quellen- und Verweisprüfung, Ergebniskontrolle und Abschlussprotokoll.

## 24 · 2026-12-12 08:05:49 CET · Abschluss der Grundlagenuntersuchung

**Urteil.** [Einstieg mit Alice und Bob und Antworten auf alle zehn Fragen](../../02-Technical-Research/01-Cryptographic-Foundations/First-Principles-Findings-2026-12-12.md). Ein früher bestätigter Beleg-Coin und ein nach oben begrenztes, an U gebundenes Recht genügen bedingt. Das gewählte Profil trennt zukünftige Rechte durch unabhängige Blätter. Es braucht einen vorbereitenden Zahlungseintrag, eine zweite Konsensbedingung und je Öffnung nur ein Geheimnis. Die vorhandene Coin-Höhe erspart den Nachweis der Erststellung. Keine Garantie gegen Ersatz der Historie durch den Endblock. Keine Garantie für einseitigen Widerruf, unbeschränkte Lebensdauer oder durchgehend geschützte Gebührenfinanzierung.

**Prüfstand.** Sieben geforderte Dokumente und ein isoliertes Testmodell liegen in First_Principles_Temporal_Authorization. Bestandsvergleich über Pfad, SHA-256 und Änderungszeit der 96 vor diesem Auftrag erfassten Dateien außerhalb des fortgeführten Protokolls identisch. Lokale Verweise geprüft. Die 27 Modellerwartungen sind synthetisch. Der Plan ist auf Bitcoin Core v32.1 bezogen. Ein praktischer Core-Versuch, endgültige Hashparameter und Aktivierung sind offen.

**Nächster Schritt.** Gesonderte Freigabe abwarten. Bei Freigabe für einen isolierten Prototyp zuerst Schritt 1 des [Implementierungsplans](../../02-Technical-Research/06-Consensus-and-Validation/Prototype-Plan-2026-12-12.md) ausführen und unabhängige vollständige Serialisierungs- und Digestvektoren herstellen. Der aktuelle Forschungsauftrag ist abgeschlossen.

## 25 · 2026-12-12 09:38:06 CET · Freigabe für den isolierten Prototyp

**Stand.** Auftrag aus Anhang und Nutzertext übernommen. Einträge 16–24, Architektur, Sicherheitsgrenzen und [Implementierungsplan](../../02-Technical-Research/06-Consensus-and-Validation/Prototype-Plan-2026-12-12.md) gelesen. Neuer Ordner Prototype (Laborstand, separat aufbewahrt). Vorheriger Bestand ohne fortlaufende Datei und Prototype umfasst 105 Dateien. Kombinierte Kontrolle über Pfad, SHA-256 und Änderungszeit ergibt 6805d7b9433be08930c8f9c2b150a2431171707c9ac10a6a527a5981fadeb955. Core-Quellarchiv 32.1 im separaten temporären Labor gegen den [veröffentlichten SHA-256-Wert](https://bitcoincore.org/bin/bitcoin-core-32.1/SHA256SUMS) geprüft. Laborpfad [lokales Testverzeichnis].

**Nächster Schritt.** Finanzierung als erste fachliche Entscheidung prüfen. Parallel die isolierte Quellkopie mit abgeschalteter Wallet für synthetische Regtest-Blöcke vorbereiten.

## 26 · 2026-12-12 09:52:42 CET · Finanzierung aus einem Geschwisteroutput

**Entscheidung.** U und P2WSH-Vorrat F im selben Funding. A verlangt einen separaten Hashlock und die gewöhnliche Signatur. F=V+Gebühr(A). Schutz bis zur ersten Freigabe und Grenzen bei kopierter Öffnung sind getrennt. Unbedingte Finanzierung über den gesamten Zyklus bleibt offen. [Finanzierungsmodell](../03-AC-Model/Funding-Model-2026-12-12.md).

**Nächster Schritt.** Core-Paarprüfung regtestgebunden implementieren und mit vollständig serialisierten Funding-, A- und C-Transaktionen prüfen.

## 27 · 2026-12-12 09:54:45 CET · Paarprüfung in Core kompiliert

**Ausgeführt.** Temporärer Core 32.1 mit AppleClang, Ninja und lokalem Boost aus dem in Core gepinnten Archiv. Header (Laborstand, separat aufbewahrt) und Patch (Laborstand, separat aufbewahrt) kompilieren und linken bitcoind. Die Regel ist auf ChainType::REGTEST begrenzt. Sie nutzt Core-Coin, TaggedHash, die vollständige BIP-341-Vorberechnung und XOnlyPubKey::VerifySchnorr. Reorg- und Mempoolpfade eingebunden. Der Build allein belegt noch keine Annahme eines C.

**Nächster Schritt.** Core-Framework als unabhängigen Serializer verwenden, vollständige Regtest-Blöcke einreichen, Reorg und physisches Pruning prüfen.

## 28 · 2026-12-12 13:12:46 CET · Stand des Minimalprototyps und Arbeitspakete zur Wiederaufnahme

**Standprüfung.** Gelesen wurden dieses Protokoll, der [Implementierungsplan](../../02-Technical-Research/06-Consensus-and-Validation/Prototype-Plan-2026-12-12.md), das [Finanzierungsmodell](../03-AC-Model/Funding-Model-2026-12-12.md), der C++-Prüfer (Laborstand, separat aufbewahrt) und der Core-Patch (Laborstand, separat aufbewahrt). Im Laborpfad aus Eintrag 25 sind das gelinkte Programm build/bin/bitcoind und die erfolgreiche Linkmeldung in patched.log vorhanden. Für diese Bestandsaufnahme wurden weder ein neuer Build noch ein Node oder ein Testlauf gestartet.

| Arbeitsstand | Beleg und Aussage |
| --- | --- |
| Abgeschlossen in der Grundlagenphase | Profil, bedingtes Sicherheitsargument, Core-Integrationsplan und 27 erwartungsgemäße Ergebnisse des Python-Modells sind in 16–24 dokumentiert. Die 27 Fälle stammen aus dem Modell mit synthetischen Coins. |
| Abgeschlossen im Prototypauftrag | Geprüfte Core-32.1-Quellen im isolierten Labor. Regtestgebundene C++-Prüfung für Hauptcoin U und Beleg V in Block-, Mempool- und Reorgpfade eingebunden. Build erfolgreich. |
| Als Entwurf dokumentiert | Gleiches Funding erzeugt U und den Gebührenvorrat F. A öffnet F und erzeugt V. Vor Veröffentlichung schützt der Hashlock den Vorrat zusätzlich. Nach Veröffentlichung ist eine konkurrierende Verwendung von F unter klassischem Schlüsselbruch möglich. Zuverlässige Finanzierung über den gesamten Zyklus bleibt offen. |
| Noch experimentell zu belegen | Vollständiger erfolgreicher Funding→A→C-Ablauf in Core, Ablehnung eines abweichenden Spends trotz gültiger Signatur, Wirkung der Höhenregel beim Zweigwechsel und Annahme mit tatsächlich geprunten Blockdaten. Auch Wallet-Restore und tatsächliche Bytes des F-Profils sind offen. |
| Dokumentationsstand | In Prototype liegen die drei oben verlinkten Dateien. Von den sieben beauftragten Markdown-Fachdokumenten liegt FUNDING_MODEL.md vor. Die sechs weiteren sind unten den Paketen zugeordnet. Dazu kommt der allgemeinverständliche Ergebnisbericht. |

**Arbeitspakete.** Die Einstufung bezeichnet den fachlichen Denkaufwand. Ein als mittel eingestufter IBD- oder Pruning-Test kann trotzdem länger laufen. Jedes Paket hat ein eigenes prüfbares Ergebnis.

| Paket | Voraussetzung und abgegrenztes Ergebnis | Denkaufwand |
| --- | --- | --- |
| 1 · Prüfprofil und Testvektor | Vorhandenen Patch verwenden. Regtest-Genesis in Wire-Reihenfolge einsetzen. Das frühere Python-Modell verwendet einen synthetischen Netzwerkhash. Für einen konkreten Pfad Funding, A und C mit allen Prevouts, Höhen, Effekt, Belegwert, Digest und Witness unabhängig serialisieren. Profil und Vektor in PROTOTYPE_SPEC.md festhalten. | **Mittel.** Zwei Implementierungen müssen dieselben Bytes und Rollen verarbeiten. |
| 2 · Erster vollständiger Regtest | Vektor aus 1 und vorhandenes Binary in frischem Regtest-Datenverzeichnis verwenden. Aufnahme von Funding und A, gemeinsamer Verbrauch von U und V in C sowie Ablehnung einer neu signierten Zahlungsänderung belegen. Grenzhöhen, Eingangsrollen, Signatur und Freigabezeit mit demselben Grundfall prüfen. Mempool- und Blockergebnisse getrennt in VALIDATION_RESULTS.md protokollieren. | **Mittel.** Fehler zwischen Transaktionsbau, Policy und Konsens eingrenzen. |
| 3 · Zweigwechsel | Auf den Transaktionsbytes aus 2 zwei kurze Zweige aufbauen. Dasselbe A einmal rechtzeitig und einmal verspätet aufnehmen. Nach Disconnect/Reconnect C, Coins, Mempool und ggf. Nachfahren erneut prüfen. Erhalt und Verlust des geschützten Präfixes mit getrennten Sollwerten erfassen. | **Hoch.** Identische Bytes können je nach Zweig eine andere gültige Entscheidung erfordern. |
| 4 · Pruning und Wiederaufbau des Nodes | Daten aus 2 wiederverwenden. Bei noch lebendem U und V die Entfernung des A-Blockkörpers nachweisen und anschließend denselben Spend wie auf einem Archivnode prüfen. IBD/Reindex aus verfügbaren Blockdaten gesondert vergleichen. Für Snapshot und assumevalid nur tatsächlich ausgeführte Pfade als geprüft kennzeichnen. | **Mittel.** Datenverfügbarkeit und gleiche Elternsicht sind die entscheidenden Kontrollen. |
| 5 · Wallet-Restore und Finanzierungsausfall | Mit dem Grundfall aus 1 den gesicherten Zahlungstext, v und persistenten Offenlegungsstatus wiederherstellen. Veraltetes Backup und verbrauchten F als separate Fehlfälle behandeln. Dokumentieren, wann U sicher bleibt, obwohl keine erneute Registrierung ausführbar ist. | **Hoch.** Wallet-Wissen über Lecks überlebt Reorgs und fehlt in einem reinen Seed- oder Chainstate-Restore. |
| 6 · Kosten und Eingriff | Aus 1–2 echte Basisbytes, Gesamtbytes, WU und gerundete vB für Funding, A mit P2WSH-Zeuge und C erfassen. Gebühren, V-Wert und zusätzliche UTXOs getrennt bilanzieren. Frühere 298/341-vB-Schätzung hatte einen anderen A-Input. Header und Diff für CONSENSUS_CHANGES.md und BITCOIN_CORE_IMPLEMENTATION.md auszählen. Regtest-Annahmen, reproduzierbaren Build, Signaturkosten und offene Aktivierungsfragen festhalten. Messungen nach RESOURCE_COSTS.md. | **Mittel.** Das Zählen ist einfach. Die Zurechnung von Funding und die Trennung von Laborcode und produktiv nötigen Regeln verlangen Sorgfalt. |
| 7 · Sicherheitsurteil und Übergabe | Befunde aus 2–6 in VALIDATION_RESULTS.md und OPEN_QUESTIONS.md zusammenführen. Allgemeinverständlichen Bericht mit getrennten Aussagen zu Hauptguthaben, Verfügbarkeit, Grenzen und 300-vB-Ziel erstellen. | **Gering bis mittel.** Ergebnisse einordnen und Evidenzgrenzen erhalten. |

**Reihenfolge.** Zuerst 1 und 2. Die Pakete 3, 4 und 5 können anschließend denselben Grundfall unabhängig wiederverwenden. Die Kostenaufnahme in 6 kann unmittelbar nach 2 beginnen. Der temporäre Laborpfad ist entbehrlich für die dauerhafte Dokumentation. Falls er bei Wiederaufnahme fehlt, müssen die gepinnten Quellen, Header und Patch den Teststand reproduzierbar machen.

**Nächster Schritt.** Bei Wiederaufnahme ausschließlich mit Paket 1 beginnen. Erster Meilenstein ist ein gespeicherter, unabhängig serialisierter Regtest-Vektor für Funding, A und C. Diese Standprüfung endet vor dessen Ausführung.
