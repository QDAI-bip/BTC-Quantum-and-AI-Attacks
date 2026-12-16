# BIP Q-Day · Phase 2 — Zwei-Faktor-Autorisierung mit einer Ausgabetransaktion

Forschungsstand 11. Dezember 2026. Grundlage sind die [Bestandsaufnahme](../../02-Technical-Research/01-Cryptographic-Foundations/Anchor-Survey-2026-12-11.md) und die [Quellen zu Bitcoin Core v32.1](../../02-Technical-Research/12-References/Primary-Sources-2026-12-11.md#bitcoin-core-v321).

**Die minimale zusätzliche Konsensbedingung ist ein vom ausgegebenen UTXO gebundener Eigentümernachweis für die tatsächlich geprüfte Zahlung.** Der Nachweis muss auch dann für jede abweichende, nicht freigegebene Zahlung fehlen, wenn der Angreifer das vollständige Witness kennt und eine frische gewöhnliche Bitcoin-Signatur erzeugen kann. Eine einzige Ausgabetransaktion C kann diese Bedingung erfüllen. Der Output wird bei seiner regulären Finanzierung geschützt. Für seinen späteren Spend braucht es keine vorbereitende Hilfstransaktion.

Die konkrete Referenz bindet in einem neuen Witness-Programm ein Paar öffentlicher Schlüssel per SHA-256. Der Node verlangt eine gewöhnliche BIP-340-Signatur über den unveränderten BIP-341-Standarddigest **und** einen unabhängigen, hashbasierten Nachweis für denselben Spend. Als zustandslose Referenz dient eine fest ausgewählte Variante von SLH-DSA. Die klassische Signatur bleibt eine eigenständige Konsensbedingung. Die stateless Hash-Signatur trägt den Schutz, sobald die klassische Signatur beliebig erzeugbar ist. [BIP 340](https://bips.dev/340/), [BIP 341](https://bips.dev/341/#common-signature-message), [NIST FIPS 205, §§ 10–11](https://csrc.nist.gov/pubs/fips/205/final).

Ein Vergleich mit **genau einer zuvor bestätigten Transaktion A** zeigt, was die Zeitdimension leisten kann. Der Eigentümer schreibt ein geheimnisgebundenes Commitment auf die konkrete Zahlung vor einem festgelegten Stichtag ein. Nach Schließung und Sicherheitsabstand darf er das Geheimnis offenlegen. Ein belastbarer Kettenpräfix verhindert dann, dass der Angreifer eine neu erzeugte Freigabe mit einem früheren Datum versieht. Eine bloße Mindesttiefe von A lässt später erzeugte Freigaben nachreifen. Der geprüfte Stichtagsansatz beschränkt die frei verfügbare Zeit zur erstmaligen Autorisierung und ist von Reorg- und Inklusionsannahmen abhängig. C allein erreicht die geforderte Bindung mit weniger Konsenskontext.

## Ergebnis für die Entscheidung

| Reihenfolge | Konstruktion | Urteil |
| --- | --- | --- |
| 1 · C allein | Gewöhnliche Signatur und nachrichtenabhängiger, vom UTXO gebundener Nachweis | Tragfähig unter den angegebenen Annahmen. Frei wählbare Zahlung und kein vorgegebenes Autorisierungsfenster. |
| 2 · C mit einem A | Eine bestätigte, geheimnisgebundene Freigabe mit konsenserzwungenem Stichtag | Bedingt tragfähig. Der Sicherheitsgewinn stammt aus der belegten Reihenfolge. Die erste Autorisierung muss rechtzeitig eingeschrieben sein. |
| 3 · Mehr als ein A | Mehrere Hilfstransaktionen oder weitere Eigentümerfaktoren | Aus dem untersuchten Sicherheitsziel folgt dafür kein Bedarf. |

## Dokumente

- [C allein — Beispiel, formale Regel, Sicherheitsargument und Core-Änderungen](Spend-Only-2026-12-11.md)
- [C mit A — Stichtag, Reorg-Annahme und Vergleich der Angriffe](Prior-Authorization-2026-12-11.md)

Die Ausarbeitung ist eine Architektur- und Sicherheitsanalyse. Die Konsensregel ist auf Spezifikationsebene beschrieben und noch nicht in Bitcoin Core implementiert oder per Regtest und unabhängigem Kryptografie-Audit geprüft.
