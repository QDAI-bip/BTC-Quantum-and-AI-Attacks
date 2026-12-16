# Wann eine offengelegte Information ungefährlich wird

Grundlagenuntersuchung vom 12. Dezember 2026 · Bitcoin-Inherent Temporal Authorization

## Die Frage für Alice

Alice möchte Bob erst Jahre nach dem Empfang eines Coins auswählen. Heute legt sie fest, **wer bis wann einen Zahlungsauftrag hinterlegen darf**. Den Auftrag schreibt sie erst, wenn die Zahlung feststeht. Der Bitcoin-Block mit dem Auftrag belegt, dass sein Inhalt rechtzeitig vorlag. Alice wartet, bis der letzte für diese Berechtigung zulässige Block ausreichend tief in der von ihr geprüften Kette liegt. Dann zeigt sie den Prüfschlüssel. Nun kann jeder einen überzeugend aussehenden neuen Auftrag berechnen. Er bekäme aber eine zu späte Blockhöhe.

Die beiden benötigten Festlegungen stammen von unterschiedlichen Zeitpunkten. Der geschützte Coin bestimmt, welche Öffnung und welche späteste Höhe zusammengehören. Die später bestätigte Registrierung bindet die gewählte Zahlung. Könnte ein Spender nachträglich eine dieser Festlegungen austauschen, würde die gewöhnliche Signatur im vorgegebenen Angreifermodell den Austausch erlauben.

## Gemeinsames Modell

u ist der echte geschützte Outpoint im jeweils geprüften Elternzweig. Eine Zahlung m bezeichnet den vorab präzisierten wirtschaftlichen Effekt, einschließlich Empfänger, Betrag, Rückgeld und zulässiger Gebühren. Ein Angreifer kann für jedes C die obligatorische klassische Signatur erzeugen. Er sieht Mempool, verworfene Übertragungen und frühere Ketten. Alice kontrolliert die ehrliche Einrichtung und zunächst das zusätzliche private Material. Vollnodes validieren denselben Konsens ohne externe Uhr.

Für jeden Zeitpunkt τ, an dem zusätzliches Wissen zugänglich wird, seien Wτ das **gesamte** bis dahin zugänglich gewordene Wissen, Fτ die höchste bereits gegen Änderungen angenommene Präfixhöhe und Dτ die Menge zuvor tatsächlich gebilligter Effekte. Eine Teilberechtigung b hat eine vorab gebundene Menge I(b) zulässiger Einschreibungshöhen. Ableitbar bedeutet hier, dass eine Partei mit Wτ sowohl den Prüfnachweis als auch eine neue, auf eine selbst gewählte Nachricht passende Registrierung bilden kann. Lecks aus verschiedenen Sitzungen sind kombinierbar.

    Reach(Wτ) = Menge aller so nutzbaren b
    Last(Wτ)  = max { h | h ∈ I(b), b ∈ Reach(Wτ) }
    Last(∅)   = −∞

**Hinreichende Bedingung für die untersuchte Klasse.** Bei jeder Freigabe gilt Last(Wτ) ≤ Fτ. Jede gültige Öffnung ist an die ursprüngliche Policy gebunden. Für alle auf diese Weise erreichbaren bereits in der geschützten Historie festgelegten Belege lässt sich nur eine Nachricht aus Dτ öffnen. Der Node verlangt den tatsächlichen Zahlungseffekt. Eine spätere Offenlegung darf keinen Schlüssel erstmals für Höhen nutzbar machen, in denen der Angreifer schon *vorher* mit diesem Schlüssel frei Belege berechnen konnte. Dieser letzte Punkt betrifft Verfahren mit getrennten Schlüsseln für Eintragung und Öffnung.

**Herleitung.** Für eine ungebilligte Zahlung müsste der Angreifer einen zulässigen Eintrag entweder nach dem relevanten stabilen Präfix erzeugen oder innerhalb des Präfixes nachträglich passend machen. Im ersten Fall müsste er die Höhengrenze überschreiten oder die Policy austauschen. Im zweiten Fall müsste er den Präfix ersetzen, eine vorbereitete nicht gebilligte Festlegung eingebracht haben oder die Nachrichtenbindung brechen. Die formale Aufteilung nach dem *ersten möglichen Bekanntwerden jedes Registrierungsschlüssels* und ihre Annahmen stehen in der [Sicherheitsanalyse](../07-Security-Research/Endpoint-Assumptions-2026-12-12.md).

**Grenze des Kriteriums.** Bei den unabhängigen Fensterwerten und der gerichteten Einzelkette fallen Registrier- und Öffnungswissen zusammen. Bei einer einzigen gemeinsamen MAC-Berechtigung mit mehreren später nachlieferbaren Höhenbeweisen ist die Prüfung allein beim letzten Reveal zu schwach. Bei einer exklusiven Zustandsänderung kann statt Last die Nichtexistenz eines erreichbaren konkurrierenden Nachfolgers gelten. Dieses Modell liefert hinreichende Bedingungen. Es ist kein allgemeiner Satz über alle Formen kryptografischer Autorisierung.

## Drei getrennte Zielgrößen

- **Autorisierungssicherheit.** Kein akzeptiertes C erzielt einen von Alice nie gebilligten Effekt. Erneute Auslieferung desselben Effekts ist zulässig. Eine Auszahlung an einen danach ungeschützten Output beginnt einen eigenen Risikobereich.
- **Fortgeltung.** Ein gebilligter Auftrag bleibt später ausführbar, solange seine Inputs verfügbar sind, die relevanten Blöcke erhalten bleiben und alle sonstigen Bedingungen erfüllt sind. Für zwei sich ausschließende Spends kann nur einer bestätigt werden. Ein Recht auf einseitigen Widerruf steht zusätzlich zur Debatte.
- **Verfügbarkeit.** Eigentümer können eine neue Zahlung finanzieren, innerhalb einer zulässigen Zeit bestätigen lassen, Belege rekonstruieren und Gebühren bezahlen. Bei unbeschränkter Zensur, verlorenen Geheimnissen, verbrauchten Inputs oder einem abgelaufenen letzten Termin ist dies nicht garantiert.

## Was aus den bisherigen Arbeiten bleibt

Die [34 Datenanker](../03-UTXO-Commitments/Anchor-Catalog-2026-12-11.md), die [zeitliche Zuordnung](../03-UTXO-Commitments/Anchor-Matrix-2026-12-11.md) und die [Invarianten I1 bis I8](../07-Security-Research/Security-Invariants-2026-12-10.md) liefern den Prüfkatalog. Aus HRK-OTS-W bleiben insbesondere vollständige Zahlungsbindung, sichere Herkunft, gleich starke Pfade, Wiederherstellung und ehrliche Kostenrechnung. Die dort gewählten zwei Slots und zwei Zeitzeugen gehören zum damaligen Profil. Eine zweite unabhängige Freigabe wäre etwa für Toleranz gegen den zusätzlichen Verlust *eines* temporären Schlüssels vor Fristablauf begründbar. Das aktuelle Modell unterstellt allein den Verlust der klassischen Schutzwirkung. [HRK-Abgleich](../11-Related-Work/Prior-Research-Comparison-2026-12-11.md) · [frühere Sicherheitsprüfung](../07-Security-Research/Phase4-Cryptography-2026-12-10.md) · [Solo-Kosten](../../03-Development-History/08-Optimization/Phase5-Solo-Costs-2026-12-11.md).

Das Konzept zeitversetzter symmetrischer Authentisierung ist bekannt. TESLA verwendet Zeitannahmen über die Senderuhr. FawkesCoin verwendet die Blockchain als Zeitzeugnis. Die hier untersuchte Bedingung verbindet die tatsächliche Höhe eines Bitcoin-Coins mit einer weiterhin zwingenden Bitcoin-Signatur. Eine Neuheit im patentrechtlichen oder wissenschaftlichen Sinn wird nicht behauptet. [RFC 4082](https://www.rfc-editor.org/rfc/rfc4082.html) · [Bonneau und Miller, FawkesCoin](https://jbonneau.com/doc/BM14-SPW-fawkescoin.pdf) · [Sundial, Arbeitsentwurf](https://github.com/yacinealloul/bips/blob/sundial/bip-sundial.md).
