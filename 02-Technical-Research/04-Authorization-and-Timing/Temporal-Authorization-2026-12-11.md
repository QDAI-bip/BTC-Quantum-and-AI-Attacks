# Zeitlich abgesicherte Zahlungsautorisierung nach Schlüsselbruch

**Ergebnis vom 11. Dezember 2026.** Das Sicherheitsziel ist mit einer früher bestätigten Registrierung A und einem späteren Spend C **unter einer ausdrücklich benannten Präfix- und Geheimhaltungsannahme theoretisch erreichbar**. Alice kann den Empfänger auch lange nach Erstellung des geschützten UTXO erstmals wählen. Jeder Spend braucht weiterhin eine gewöhnliche gültige Bitcoin-Signatur. Der zusätzliche Mechanismus besteht aus einem symmetrischen Hash-Authentikator und einer objektiven Auswahl in der bestätigten Bitcoin-Historie. Der bisherige Ein-Transaktions-Entwurf mit SLH-DSA ist im [unveränderten Phase-2-Bericht](../../03-Development-History/03-AC-Model/AC-Model-Overview-2026-12-11.md) als hybrides PQ-Vergleichsmodell dokumentiert und wird in diesem Zweig zurückgestellt.

## Die einfachste tragfähige Idee

Der Output bindet einen von Alices Spend-Schlüssel unabhängigen Geheimwert über einen Hash. Sobald Alice ihre Zahlung gewählt hat, veröffentlicht sie in A den Outpoint, den Digest der geplanten Zahlung und einen dazu mit ihrem Geheimnis berechneten MAC. A wird bestätigt. Alice prüft die früheste authentische Freigabe auf ihrem Zweig und legt erst nach hinreichender Tiefe das Geheimnis in C offen. Ein Node gibt ausschließlich die Zahlung frei, zu der **die erste mit diesem Geheimnis authentifizierbare Registrierung** gehört.

Der zusätzliche Schutz lässt sich an einem Gedankenexperiment erkennen. Eve hat nach dem Reveal genug Wissen, um eine gültige gewöhnliche Signatur und einen perfekten Hash-Authentikator für eine Zahlung an sich selbst zu erzeugen. Ihre Registrierung kann trotzdem nur eine spätere Stelle der Kette bekommen. Solange der vor dem Reveal geprüfte Präfix mit A erhalten bleibt, bleibt Bob der zulässige Empfänger. Ein Datum, ein alter Blockhash oder die reine Mindesttiefe eines beliebigen Records würde das nicht leisten.

**Die praktische Hürde liegt in der Erstwahl.** Ein prunender Node muss auch frühere, möglicherweise konkurrierende Records vollständig berücksichtigen. Vor dem Reveal kann er einen fremden Fehleintrag anhand seines Tags allein nicht aussortieren. Eine vollständige, beim Connect gepflegte Kandidatenliste ist deterministisch und braucht keine externe Quelle, kann aber über die Lebensdauer eines UTXO unbegrenzt wachsen. Für diese Variante ist kein allgemein ressourcenbegrenzter, fremdsperrensicherer Core-Pfad nachgewiesen. Konsensintegration, Quantifizierung des Präfixrisikos und kryptografische Mehrzielanalyse sind offen.

## Welche Annahme man aufgeben kann

| Gewünschte Eigenschaft | Einfachster geprüfter Fall | Entscheidender Preis |
| --- | --- | --- |
| C allein mit übertragbarem Reveal und frei erst später gewählter Zahlung | Gleicher Vorzustand für zwei spätere Entscheidungen. Ein alter öffentlicher Anker liefert keine unterscheidbare frühere Freigabe. | Im untersuchten Modell unzureichend. Für physisch begrenzte Vorarbeit fehlen belastbare Zeitannahmen. |
| A+C, eigener Stichtag bei Ausgabe schon bekannt | Eine geheimnisgebundene Festlegung in einem vorgegebenen Intervall, Reveal nach Schließung. | Ein positiver Inklusionsbeleg reicht. Alice muss ihre Wahl bis zum Stichtag treffen. |
| A+C, erste Wahl zu beliebiger Zeit und begrenzte Historienprüfung | Erster Block mit vorher verborgenem Registrierungsbezeichner schließt das Register. | Fremde Vorwegnahme nach Mempool-Sichtbarkeit kann U dauerhaft sperren. |
| A+C, erste Wahl zu beliebiger Zeit ohne Sperre allein durch einen frühen Fehlrecord | Erster authentischer, nach Reveal vollständig klassifizierbarer Record gewinnt. | Historische Vollständigkeit, Aufwand für Fremdeinträge und Bindung an die erste echte Wahl. |
| A+C, mehrere begrenzte Wahlperioden, ohne Erstwahlsuche | Einwegkette mit getrennten Epochenöffnungen und positivem Inklusionsbeleg. | Begrenzter Horizont, Wallet-Regeln für Offenlegung und Belegverfügbarkeit. |
| Einmaliger Neben-Outpoint | Bitcoin selbst verhindert zwei bestätigte Registrar-Spends desselben Slots. | Vorab-Verbrauch kann fremde dauerhafte Sperrung ermöglichen, zusätzlicher UTXO. |

Damit ist weder ein allgemeiner Unmöglichkeitsnachweis für alle C-allein-Verfahren noch eine deploybare Lösung mit sämtlichen Wunschmerkmalen gewonnen. Für Sicherheit gegen Umleitung ist eine weitere Hilfstransaktion B aus den Ergebnissen nicht abzuleiten. Unter unbeschränkten Reorgs nach vollständiger Offenlegung versagt die Sicherheitsbegründung der untersuchten zeitlichen Verfahren.

## Forschungsunterlagen

1. [C allein und die Grenze der zeitlichen Asymmetrie](../../03-Development-History/09-Discarded-Approaches/Limits-of-C-2026-12-11.md)
2. [Vergleich der Ein-Anker-Konstruktionen](Single-Anchor-2026-12-11.md)
3. [Alice und Bob, Konsensprädikat, adversariale Prüfung und Core-Folgen](First-Authorization-2026-12-11.md)
4. [Endliche Modellprüfung und reproduzierbare Ergebnisse](Ordering-Model-2026-12-11.md)
5. [Alle 34 Bitcoin-Anker unter dem geänderten Forschungsziel](../03-UTXO-Commitments/Anchor-Matrix-2026-12-11.md)
6. [Kontrollvergleich bei begrenztem Wahlhorizont](../../03-Development-History/09-Discarded-Approaches/Limited-Horizon-2026-12-11.md)

[Fortlaufender Wiederaufnahmestand](../../03-Development-History/11-Research-Journal/Temporal-Research-Log-2026-12-11.md)
